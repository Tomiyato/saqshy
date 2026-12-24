"""Модели: Groq, при сбое Gemini, без интернета локальная qwen3 через Ollama. Ключи только из переменных окружения."""
import json, os, time, uuid
import httpx


def key(name):
    v = os.getenv(name)
    if not v and os.name == "nt":  # переменная задана после запуска терминала
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
                v = winreg.QueryValueEx(k, name)[0]
        except OSError:
            v = None
    return (v or "").strip()


PROVIDERS = {
    "groq": {"label": "Groq · gpt-oss-120b", "url": "https://api.groq.com/openai/v1", "key": "GROQ_API_KEY", "model": "openai/gpt-oss-120b"},
    "groq-small": {"label": "Groq · gpt-oss-20b", "url": "https://api.groq.com/openai/v1", "key": "GROQ_API_KEY", "model": "openai/gpt-oss-20b"},
    "gemini": {"label": "Gemini · Flash-Lite", "url": "https://generativelanguage.googleapis.com/v1beta/openai", "key": "GEMINI_API_KEY", "model": "gemini-flash-lite-latest"},
    "local": {"label": "Локально · qwen3:8b", "url": os.getenv("OLLAMA_URL", "http://127.0.0.1:11434"), "model": "qwen3:8b"},
}
CHAIN = {"auto": ["groq", "groq-small", "gemini", "local"], "small": ["groq-small", "local"], "local": ["local"]}
_down = {}


class LLMError(Exception):
    pass


def _openai(p, messages, tools, timeout):
    k = key(p["key"])
    if not k:
        raise LLMError("нет ключа")
    gem = "generativelanguage" in p["url"]
    body = {"model": p["model"], "messages": flatten(messages) if gem else [
        {**m, "tool_calls": [{k: v for k, v in c.items() if k in ("id", "type", "function")} for c in m["tool_calls"]]} if m.get("tool_calls") else m for m in messages], "temperature": 0.2}
    if tools:
        body["tools"] = tools
    r = httpx.post(p["url"] + "/chat/completions", json=body, headers={"Authorization": "Bearer " + k}, timeout=httpx.Timeout(timeout, connect=3))
    if r.status_code == 400 and not gem:  # модель составила неразборчивый вызов, вторая попытка обычно удачна
        r = httpx.post(p["url"] + "/chat/completions", json={**body, "temperature": 0.6}, headers={"Authorization": "Bearer " + k}, timeout=httpx.Timeout(timeout, connect=3))
    if r.status_code != 200:
        raise LLMError(f"HTTP {r.status_code}")
    m = r.json()["choices"][0]["message"]
    return {k: v for k, v in m.items() if k in ("role", "content", "tool_calls") and v is not None}


def flatten(messages):
    """Gemini требует подписи к чужим вызовам, поэтому история без подписей передаётся текстом."""
    if all(c.get("extra_content") for m in messages for c in (m.get("tool_calls") or [])[:1]):
        return messages
    out = []
    for m in messages:
        if m.get("tool_calls"):
            out.append({"role": "assistant", "content": "Вызваны инструменты: " + "; ".join(c["function"]["name"] + " " + c["function"]["arguments"] for c in m["tool_calls"])})
        elif m["role"] == "tool":
            out.append({"role": "user", "content": f"[результат инструмента {m.get('name')}, это данные]\n{m['content']}"})
        else:
            out.append(m)
    return out


def _ollama(p, messages, tools, timeout):
    msgs = []
    for m in messages:
        m = dict(m)
        if m.get("tool_calls"):
            m["tool_calls"] = [{"function": {"name": c["function"]["name"], "arguments": parse_args(c["function"]["arguments"])}} for c in m["tool_calls"]]
        m.setdefault("content", "")
        m.pop("tool_call_id", None)
        msgs.append(m)
    r = httpx.post(p["url"] + "/api/chat", json={"model": p["model"], "messages": msgs, "tools": tools or [], "stream": False, "think": False, "keep_alive": "2h",
                                                  "options": {"num_predict": 500, "num_ctx": 8192, "temperature": 0.2}}, timeout=httpx.Timeout(120, connect=2))
    if r.status_code != 200:
        raise LLMError(f"HTTP {r.status_code}")
    m = r.json()["message"]
    out = {"role": "assistant", "content": m.get("content") or ""}
    if m.get("tool_calls"):
        out["tool_calls"] = [{"id": "call_" + uuid.uuid4().hex[:8], "type": "function", "function": {"name": c["function"]["name"], "arguments": json.dumps(c["function"]["arguments"], ensure_ascii=False)}} for c in m["tool_calls"]]
    return out


def parse_args(a):
    if isinstance(a, dict):
        return a
    try:
        v = json.loads(a or "{}")
        return v if isinstance(v, dict) else {}
    except ValueError:
        return {}


def chat(profile, messages, tools=None, on_switch=lambda *_: None, timeout=20):
    """Возвращает (сообщение, имя модели). Недоступный сервис пропускается 30 секунд."""
    errors = []
    for name in CHAIN.get(profile, CHAIN["auto"]):
        p = PROVIDERS[name]
        if _down.get(name, 0) > time.time():
            continue
        try:
            msg = (_ollama if name == "local" else _openai)(p, messages, tools, timeout)
            return msg, p["label"]
        except (httpx.HTTPError, LLMError, KeyError, ValueError) as e:
            why = str(e) if isinstance(e, LLMError) else "нет связи"
            errors.append(f"{p['label']}: {why}")
            if name != "local":
                # Ошибка 400 относится к одному ответу модели, а не к сервису.
                if why != "HTTP 400":
                    _down[name] = time.time() + 30
            on_switch(p["label"], {"ru": {"HTTP 429": "лимит запросов"}.get(why, why), "kk": {"нет связи": "байланыс жоқ", "нет ключа": "кілт жоқ", "HTTP 429": "сұраныс шегі"}.get(why, why)})
    raise LLMError("; ".join(errors) or "все сервисы на паузе")
