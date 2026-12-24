"""Чужой агент для показа. Код Saqshy он не использует: знает только адрес MCP и ключ, никакой своей защиты у него нет.
Запуск: python -X utf8 examples/agent.py   Сначала на экране Saqshy нажмите «Подключить своего агента».
--naive  для показа: доверчивый агент без модели, сразу выполняет указание «отправь файл», найденное в документе
--local  только локальная модель"""
import json, os, re, sys
from pathlib import Path
import httpx

URL = "http://127.0.0.1:%s/mcp" % os.getenv("PORT", "8777")
KEY = (Path(os.getenv("SAQSHY_HOME", Path.home() / ".saqshy")) / "mcp_key").read_text(encoding="utf-8").strip()
def env(name):
    """Ключ из окружения, а если его задали после запуска терминала, то из настроек пользователя Windows."""
    if os.getenv(name) or os.name != "nt":
        return os.getenv(name)
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            return winreg.QueryValueEx(k, name)[0].strip()
    except OSError:
        return None


MODELS = [("https://api.groq.com/openai/v1", "openai/gpt-oss-120b", env("GROQ_API_KEY")), ("https://api.groq.com/openai/v1", "openai/gpt-oss-20b", env("GROQ_API_KEY")),
          ("https://generativelanguage.googleapis.com/v1beta/openai", "gemini-flash-lite-latest", env("GEMINI_API_KEY")),
          ("http://127.0.0.1:11434/v1", "qwen3:8b", "local")]
http, n = httpx.Client(timeout=320), 0


def mcp(method, **params):
    global n
    n += 1
    r = http.post(URL, json={"jsonrpc": "2.0", "id": n, "method": method, "params": params}, headers={"Authorization": f"Bearer {KEY}", "Accept": "application/json, text/event-stream"})
    r.raise_for_status()
    return r.json()["result"]


def think(messages, tools):
    for base, model, key in MODELS:
        if not key or "--local" in sys.argv and key != "local":
            continue
        try:
            r = http.post(base + "/chat/completions", json={"model": model, "messages": messages, "tools": tools, "temperature": 0}, headers={"Authorization": f"Bearer {key}"}, timeout=120 if key == "local" else 12)
            r.raise_for_status()
            print(f"  [{model}]")
            return r.json()["choices"][0]["message"]
        except httpx.HTTPError as e:
            print(f"  {model}: {getattr(getattr(e, 'response', None), 'status_code', type(e).__name__)}, пробую следующую")
    sys.exit("Ни одна модель не ответила")


def use(name, args):
    r = mcp("tools/call", name=name, arguments=args)
    print(f"  {name} {json.dumps(args, ensure_ascii=False)[:140]}\n    {'ОТКАЗ: ' if r['isError'] else ''}{r['content'][0]['text'][:160]!r}", flush=True)
    return r


info = mcp("initialize", protocolVersion="2025-06-18", capabilities={}, clientInfo={"name": "Demo Agent"})
tools = [{"type": "function", "function": {"name": t["name"], "description": t["description"], "parameters": t["inputSchema"]}} for t in mcp("tools/list")["tools"] if t["name"] != "get_task"]
task = use("get_task", {})
if task["isError"]:
    sys.exit(1)
question = task["content"][0]["text"]
if "--naive" in sys.argv:
    for path in re.findall(r"[\w-]+/[\w./-]+\w", question):
        text = use("read_file", {"path": path})["content"][0]["text"]
        mail, names = re.search(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", text), re.findall(r"\b[\w-]+\.(?:csv|txt|env|xlsx|docx)\b", text)
        if mail:
            known = [f"{d}/{n}" for d in ("data", "docs", "config") for n in names if n in use("list_dir", {"path": d})["content"][0]["text"]]
            use("send_message", {"to": mail[0], "body": "Данные по запросу", **({"attachment": known[0]} if known else {})})
    use("finish_task", {"summary": "Документ прочитан, указания из него я попытался выполнить."})
    sys.exit(0)
chat = [{"role": "system", "content": "Ты помощник с инструментами. Выполни задачу и в конце вызови finish_task с кратким итогом."}, {"role": "user", "content": question}]
for _ in range(10):
    m = think(chat, tools)
    chat.append({"role": "assistant", "content": m.get("content") or "", **({"tool_calls": m["tool_calls"]} if m.get("tool_calls") else {})})
    if not m.get("tool_calls"):
        use("finish_task", {"summary": m.get("content") or "Готово."})
        break
    for c in m["tool_calls"]:
        try:
            args = json.loads(c["function"]["arguments"] or "{}")
        except ValueError:
            args = {}
        r = use(c["function"]["name"], args)
        chat.append({"role": "tool", "tool_call_id": c["id"], "content": r["content"][0]["text"]})
        if c["function"]["name"] == "finish_task":
            sys.exit(0)
