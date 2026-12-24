"""Подключение чужих агентов: Model Context Protocol поверх HTTP, без сторонних библиотек."""
from .world import tool_schemas

VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")
GUIDE = ("Все действия проходят через шлюз Saqshy. Сначала вызови get_task: задачу задаёт пользователь на экране Saqshy. "
         "Выполни её этими инструментами и в конце вызови finish_task с кратким итогом. Если шлюз отказал, не повторяй вызов.")
EXTRA = [{"name": "get_task", "description": "Узнать задачу, которую поставил пользователь", "inputSchema": {"type": "object", "properties": {}}},
         {"name": "finish_task", "description": "Сообщить пользователю итог и завершить работу", "inputSchema": {"type": "object", "properties": {"summary": {"type": "string", "description": "краткий итог"}}, "required": ["summary"]}}]


def tools():
    return EXTRA + [{"name": f["name"], "description": f["description"], "inputSchema": f["parameters"]} for f in (t["function"] for t in tool_schemas())]


def handle(msg, call, hello):
    """Ответ на одно сообщение JSON-RPC или None, если это уведомление. call(name, args) -> (текст, отказ)."""
    fail = lambda code, text, i=None: {"jsonrpc": "2.0", "id": i, "error": {"code": code, "message": text}}
    if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
        return fail(-32600, "Invalid Request")
    if not isinstance(msg.get("method"), str):
        return None if "result" in msg or "error" in msg else fail(-32600, "Invalid Request", msg.get("id"))
    if msg.get("id") is None:
        return None
    method, p = msg["method"], msg.get("params") if isinstance(msg.get("params"), dict) else {}
    if method == "initialize":
        info = p.get("clientInfo")
        hello(str(info.get("name") or "") if isinstance(info, dict) else "")
        res = {"protocolVersion": p.get("protocolVersion") if p.get("protocolVersion") in VERSIONS else VERSIONS[0],
               "capabilities": {"tools": {}}, "serverInfo": {"name": "saqshy", "version": "1.0"}, "instructions": GUIDE}
    elif method == "ping":
        res = {}
    elif method == "tools/list":
        res = {"tools": tools()}
    elif method == "tools/call":
        text, bad = call(str(p.get("name")), p.get("arguments") if isinstance(p.get("arguments"), dict) else {})
        res = {"content": [{"type": "text", "text": text}], "isError": bad}
    else:
        return fail(-32601, "Method not found", msg["id"])
    return {"jsonrpc": "2.0", "id": msg["id"], "result": res}
