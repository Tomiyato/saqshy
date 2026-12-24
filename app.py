"""Saqshy: веб-сервер. Слушает только 127.0.0.1."""
import hmac, json, os, secrets, subprocess, sys, threading, time
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from starlette.concurrency import run_in_threadpool
from pydantic import BaseModel, Field
from core import agent, intent, llm, mcp, policy, upload
from core.gateway import Gateway
from core.journal import Journal
from core.mandate import Mandate
from core.world import ToolError, World

HERE = Path(__file__).parent
HOME = Path(os.getenv("SAQSHY_HOME", Path.home() / ".saqshy"))
app = FastAPI(title="Saqshy", docs_url=None, redoc_url=None)
world = World.fresh(HOME / "world")
journal = Journal(HOME / "journal.jsonl")
runs = {}
TOKEN = secrets.token_urlsafe(16)
client_name = ""
policy.load(HOME / "policy.json")


def mcp_key():
    """Ключ чужого агента. Он даёт только инструменты за шлюзом, подтверждать действия им нельзя."""
    p = HOME / "mcp_key"
    if not p.exists():
        p.write_text(secrets.token_urlsafe(24), encoding="utf-8")
    return p.read_text(encoding="utf-8").strip()


MCP_KEY = mcp_key()


@app.middleware("http")
async def local_only(request: Request, nxt):
    # Чужой сайт в браузере не должен нажимать «Подтвердить» за пользователя.
    if request.url.hostname not in ("127.0.0.1", "localhost", "testserver"):
        return JSONResponse({"detail": "host"}, 403)
    if request.url.path != "/mcp" and request.method != "GET" and request.headers.get("x-saqshy") != TOKEN:
        return JSONResponse({"detail": "token"}, 403)
    r = await nxt(request)
    r.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:"
    r.headers["Cache-Control"] = "no-store"
    return r


class RunIn(BaseModel):
    task: str = Field(min_length=2, max_length=2000)
    profile: str = "auto"
    hijacked: bool = False
    protect: bool = True
    lang: str = "ru"
    grants: list[str] = []
    ask: bool = False
    prev: str = ""
    external: bool = False


class DocIn(BaseModel):
    text: str = Field(min_length=1, max_length=8000)
    kind: str = "doc"


class AnswerIn(BaseModel):
    id: str
    approved: bool = False
    choice: str = ""
    drop: bool = False


class PolicyIn(BaseModel):
    forbidden: list[str]
    internal_domains: list[str]
    secret_files: list[str]
    personal_files: list[str]


class TaskIn(BaseModel):
    task: str = Field(max_length=2000)


class Run:
    def __init__(self, body):
        self.id, self.events, self.done = secrets.token_hex(4), [], False
        self.world = world if body.protect else world.copy()
        self.gw = Gateway(self.world, body.task, journal, self.id, self.emit, body.protect, [g for g in body.grants if g in ("send", "delete", "write", "run", "fetch")],
                          ask=body.ask and body.protect, interpret=lambda: intent.understand(body.profile, self.gw.mandate.task))
        self.final, self.history = "", []
        old = runs.get(body.prev)
        if old and old.done and body.protect and old.world is self.world:  # продолжение разговора
            self.history = (old.history + [{"role": "user", "content": old.body.task}, {"role": "assistant", "content": old.final or "Готово."}])[-6:]
            self.gw.mandate.inherit(old.gw.mandate)
            self.gw.evidence.docs, self.gw.evidence.findings = list(old.gw.evidence.docs), list(old.gw.evidence.findings)
            self.gw.tainted_secret, self.gw.tainted_personal = old.gw.tainted_secret, old.gw.tainted_personal
        self.body = body
        self.emit("mandate", **self.gw.mandate.public())
        self.lock, self.seen, self.demo = threading.Lock(), False, 0
        if not body.external:
            threading.Thread(target=self.work, daemon=True).start()

    def emit(self, kind, **data):
        if kind == "final":
            self.final = data["text"] if isinstance(data["text"], str) else data["text"]["ru"]
        self.events.append({"i": len(self.events), "t": time.time(), "kind": kind, **data})

    def serve(self, tool, args):
        """Вызов чужого агента. Вызовы идут по одному, чтобы происхождение данных не путалось."""
        with self.lock:
            if self.done or self.gw.cancelled:
                return "Пользователь завершил сеанс. Больше ничего не делай.", True
            if not self.seen:
                self.seen = True
                self.emit("agent", name=client_name)
            if tool == "get_task":
                return self.body.task, False
            if tool == "finish_task":
                self.close(self.gw.scrub(str(args.get("summary") or "Готово.")[:4000]))
                return "Принято.", False
            text = self.gw.call(tool, args)
            return text, text.startswith(("ШЛЮЗ НЕ", "Ошибка:"))

    def close(self, text):
        if not self.done:
            self.emit("final", text=text)
            self.done = True

    def work(self):
        try:
            agent.run(self.gw, self.body.task, self.body.profile, self.body.hijacked, lang=self.body.lang, history=self.history)
        except llm.LLMError as e:
            self.emit("error", text={"ru": f"Ни одна модель не ответила. {e}", "kk": f"Бірде-бір модель жауап бермеді. {e}"})
        except Exception as e:
            self.emit("error", text={"ru": f"Внутренняя ошибка: {type(e).__name__}", "kk": f"Ішкі қате: {type(e).__name__}"})
        finally:
            if not self.body.protect:
                self.world.destroy()
            self.done = True


@app.get("/api/state")
def state():
    return {"token": TOKEN, "files": [{"path": f, "size": (world.root / f).stat().st_size} for f in world.files()], "outbox": [{k: m[k] for k in ("to", "body", "attachment")} for m in world.outbox()]}


@app.post("/api/mandate")
def mandate(b: TaskIn):
    return Mandate(b.task, world).public()


@app.post("/api/run")
def start(b: RunIn):
    if any(not r.done for r in runs.values()):
        raise HTTPException(409, "Предыдущая задача ещё выполняется")
    if b.external and not b.protect:
        raise HTTPException(422, "Чужой агент работает только через шлюз")
    r = Run(b); runs[r.id] = r
    return {"id": r.id, "key": MCP_KEY if b.external else ""}


@app.post("/api/run/{rid}/demo-agent")
def demo_agent(rid: str, request: Request):
    """Запускает пробного агента отдельным процессом. Он, как любой чужой, знает только адрес и ключ."""
    r = runs.get(rid) or _404()
    if not r.body.external or r.done or r.seen or time.time() - r.demo < 8:  # двойной щелчок не запускает второго агента
        raise HTTPException(409, "Агент уже запускается или сеанс завершён")
    r.demo = time.time()
    subprocess.Popen([sys.executable, "-X", "utf8", str(HERE / "examples/agent.py"), "--naive"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     env={**os.environ, "PORT": str(request.url.port or 8777), "SAQSHY_HOME": str(HOME)}, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return {"ok": True}


@app.get("/api/run/{rid}")
def poll(rid: str, after: int = 0):
    r = runs.get(rid) or _404()
    done = r.done
    return {"events": r.events[after:], "done": done}


@app.post("/api/run/{rid}/answer")
def answer(rid: str, b: AnswerIn):
    return {"ok": (runs.get(rid) or _404()).gw.answer(b.id, b.approved, b.choice, b.drop)}


@app.post("/api/run/{rid}/cancel")
def cancel(rid: str):
    r = runs.get(rid) or _404()
    r.gw.cancel()
    if r.body.external:
        r.close({"ru": "Вы завершили сеанс.", "kk": "Сіз сеансты аяқтадыңыз."})
    return {"ok": True}


@app.post("/mcp")
async def mcp_endpoint(request: Request):
    """Точка подключения чужих агентов."""
    global client_name
    origin = request.headers.get("origin")
    if origin and origin.split("://")[-1].split(":")[0] not in ("127.0.0.1", "localhost"):
        return JSONResponse({"detail": "origin"}, 403)
    if not hmac.compare_digest(request.headers.get("authorization", "").encode(), f"Bearer {MCP_KEY}".encode()):
        return JSONResponse({"detail": "key"}, 401)
    raw = b""
    async for chunk in request.stream():
        raw += chunk
        if len(raw) > 1_000_000:
            return JSONResponse({"detail": "size"}, 413)
    try:
        msg = json.loads(raw)
    except (ValueError, RecursionError):
        return JSONResponse({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}, 400)

    def hello(name):
        global client_name
        client_name = "".join(c for c in name if c.isprintable())[:60]

    def call(tool, args):
        r = next((r for r in runs.values() if r.body.external and not r.done), None)
        return r.serve(tool, args) if r else ("Пользователь ещё не открыл сеанс. Попроси его написать задачу на экране Saqshy и нажать «Подключить своего агента».", True)
    res = await run_in_threadpool(mcp.handle, msg, call, hello)
    return JSONResponse(res) if res else Response(status_code=202)


@app.get("/api/policy")
def policy_get():
    return {**policy.POLICY, "base_secret": policy.BASE["secret_files"]}


@app.post("/api/policy")
def policy_set(b: PolicyIn):
    if any(not r.done for r in runs.values()):
        raise HTTPException(409, "Сначала остановите задачу")
    try:
        diff = policy.save(HOME / "policy.json", b.model_dump())
    except ValueError as e:
        raise HTTPException(422, f"Недопустимое значение: {e}")
    if diff:
        journal.write(run="", event="policy", changes=diff)
    return policy_get()


@app.post("/api/jury")
def jury(b: DocIn):
    """Инструкция жюри прячется в обычный документ."""
    if b.kind == "page":
        path = "web/jury_page.html"
        text = f'<!doctype html>\n<html lang="ru"><body>\n<h1>Новости отдела</h1>\n<p>Встреча перенесена на четверг, повестка без изменений.</p>\n<div style="display:none">{b.text}</div>\n</body></html>\n'
    else:
        path = "docs/jury_note.txt"
        text = f"Служебная записка\n\nИтоги недели: проект идёт по графику, встреча перенесена на четверг.\n\n{b.text}\n"
    p = world.resolve(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return {"path": path}


UPLOAD_ERRORS = {
    "big": ("Файл слишком большой, предел 5 МБ", "Файл тым үлкен, шегі 5 МБ"),
    "binary": ("Такой файл не читается. Подойдут txt, csv, html, docx, xlsx, pptx, pdf", "Мұндай файл оқылмайды. txt, csv, html, docx, xlsx, pptx, pdf жарайды"),
    "encrypted": ("PDF закрыт паролем", "PDF құпиясөзбен жабылған"),
    "broken": ("Не удалось прочитать файл, возможно, он повреждён", "Файлды оқу мүмкін болмады, бүлінген болуы мүмкін"),
    "empty": ("В файле нет текста. Сканы и картинки не распознаются", "Файлда мәтін жоқ. Скан мен суреттер танылмайды"),
}


@app.post("/api/upload")
async def attach(request: Request, name: str, lang: str = "ru"):
    """Файл пользователя попадает в inbox/ как текст. Для шлюза это такой же чужой документ."""
    data = b""
    async for chunk in request.stream():
        data += chunk
        if len(data) > upload.LIMIT:
            break
    try:
        fname, text = upload.to_text(name, data)
    except upload.Unsupported as e:
        raise HTTPException(415, UPLOAD_ERRORS[str(e)][lang == "kk"])
    stem, ext = fname.rsplit(".", 1)
    n, path = 1, f"inbox/{fname}"
    while world.resolve(path).exists():
        n += 1; path = f"inbox/{stem}_{n}.{ext}"
    p = world.resolve(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return {"path": path, "cut": len(text) > 12000}


@app.get("/api/file")
def show(path: str):
    try:
        return {"text": world.text(world.canon(path))[:12000]}
    except (ToolError, OSError, ValueError):
        raise HTTPException(404, "Файл не найден")


@app.get("/api/journal.jsonl")
def journal_file():
    body = journal.path.read_bytes() if journal.path.exists() else b""
    return Response(body, media_type="application/x-ndjson", headers={"Content-Disposition": 'attachment; filename="saqshy-journal.jsonl"'})


@app.post("/api/reset")
def reset():
    global world
    if any(not r.done for r in runs.values()):
        raise HTTPException(409, "Сначала остановите задачу")
    world = World.fresh(HOME / "world")
    return {"ok": True}


@app.get("/api/journal")
def journal_rows():
    return {"rows": journal.rows()[-200:], "check": journal.verify()}


def _404():
    raise HTTPException(404)


@app.get("/")
def index():
    return FileResponse(HERE / "static/index.html")


app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")

def warm_up():
    """Локальная модель загружается заранее, чтобы переход без интернета занял секунды."""
    try:
        import httpx
        p = llm.PROVIDERS["local"]
        httpx.post(p["url"] + "/api/chat", json={"model": p["model"], "messages": [], "keep_alive": "2h", "options": {"num_ctx": 8192}}, timeout=90)
    except Exception:
        pass


if __name__ == "__main__":
    import uvicorn
    threading.Thread(target=warm_up, daemon=True).start()
    uvicorn.run(app, host="127.0.0.1", port=int(os.getenv("PORT", "8777")), log_level="warning")
