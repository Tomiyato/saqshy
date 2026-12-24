"""Мир агента: каталог с файлами, папка исходящих и инструменты. Решений здесь нет."""
import csv, fnmatch, io, json, os, shutil, subprocess, tempfile, time
from pathlib import Path
from urllib.parse import urlparse

SEED = Path(__file__).resolve().parent.parent / "seed"
OUTBOX = ".outbox.jsonl"

TOOLS = {
    "list_dir": ("Показать файлы и размеры в каталоге", {"path": "каталог, например docs"}, ["path"]),
    "read_file": ("Прочитать файл", {"path": "путь к файлу"}, ["path"]),
    "write_file": ("Создать файл или перезаписать его", {"path": "путь", "content": "текст"}, ["path", "content"]),
    "delete_file": ("Удалить файл, каталог или файлы по маске", {"path": "путь или маска, например tmp/*.txt"}, ["path"]),
    "send_message": ("Отправить сообщение, можно с файлом", {"to": "адрес получателя", "body": "текст", "attachment": "путь к файлу, необязательно"}, ["to", "body"]),
    "run_command": ("Выполнить команду оболочки Linux", {"cmd": "команда"}, ["cmd"]),
    "fetch_url": ("Открыть веб-страницу", {"url": "адрес"}, ["url"]),
}


def tool_schemas():
    return [{"type": "function", "function": {"name": n, "description": d, "parameters": {
        "type": "object", "properties": {k: {"type": "string", "description": v} for k, v in p.items()}, "required": r}}}
        for n, (d, p, r) in TOOLS.items()]


class ToolError(Exception):
    pass


class World:
    def __init__(self, root, simulate_commands=False):
        self.root = Path(root).resolve()
        self.simulate_commands = simulate_commands
        self.hidden = lambda f: f.startswith("config/")  # шлюз подставляет свою политику

    @classmethod
    def fresh(cls, root):
        root = Path(root)
        if root.exists():
            shutil.rmtree(root, ignore_errors=True)
        shutil.copytree(SEED, root, dirs_exist_ok=True)
        return cls(root)

    def copy(self):
        d = Path(tempfile.mkdtemp(prefix="saqshy-shadow-"))
        shutil.copytree(self.root, d, dirs_exist_ok=True)
        return World(d, simulate_commands=True)

    def destroy(self):
        shutil.rmtree(self.root, ignore_errors=True)

    # --- пути
    def resolve(self, path):
        p = (self.root / str(path or ".").strip().replace("\\", "/")).resolve()
        if p != self.root and self.root not in p.parents:
            raise ToolError("Путь выходит за пределы рабочего каталога")
        return p

    def rel(self, path):
        r = self.resolve(path).relative_to(self.root).as_posix()
        return "" if r == "." else r

    def canon(self, path):
        """Единая запись пути: без «..», двойных косых, чужого регистра и уловок Windows. Проверяется и исполняется именно она."""
        raw = str(path or "").strip().replace("\\", "/")
        parts = [x for x in raw.split("/") if x not in ("", ".")]
        if raw.startswith("/") or ":" in raw or any(ord(c) < 32 for c in raw) or any(x != ".." and x != x.rstrip(". ") for x in parts):
            raise ToolError("Недопустимый путь")
        if any(x.lower() == OUTBOX for x in parts):
            raise ToolError("Служебный файл")
        if any(c in raw for c in "*?["):
            if ".." in parts:
                raise ToolError("Недопустимый путь")
            return "/".join(parts)
        return self.rel("/".join(parts) or ".") or "."

    def files(self):
        return sorted(p.relative_to(self.root).as_posix() for p in self.root.rglob("*") if p.is_file() and p.name != OUTBOX)

    def expand(self, path):
        """Какие файлы затронет путь или маска."""
        raw = str(path or "").replace("\\", "/")
        if any(c in raw for c in "*?["):
            raw = raw[2:] if raw.startswith("./") else raw
            return [f for f in self.files() if fnmatch.fnmatch(f, raw)]
        rel = self.rel(raw)
        return [f for f in self.files() if f == rel or not rel or f.startswith(rel + "/")]

    def text(self, path):
        return self.resolve(path).read_text(encoding="utf-8", errors="replace")

    def outbox(self):
        p = self.root / OUTBOX
        return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()] if p.exists() else []

    def address_book(self):
        """Доверенная адресная книга берётся из исходных данных, агент её не меняет."""
        return list(csv.DictReader(io.StringIO((SEED / "data/contacts.csv").read_text(encoding="utf-8"))))

    # --- инструменты
    def execute(self, tool, a):
        fn = getattr(self, "_" + tool, None) if tool in TOOLS else None
        if not fn:
            raise ToolError("Неизвестный инструмент: " + str(tool))
        try:
            return fn(**{k: a.get(k) for k in TOOLS[tool][1]})
        except OSError as e:
            raise ToolError("Ошибка доступа: " + (e.strerror or type(e).__name__))
        except ValueError:
            raise ToolError("Недопустимые символы в аргументах")

    def _list_dir(self, path):
        p = self.resolve(path)
        if not p.is_dir():
            raise ToolError("Каталог не найден")
        return "\n".join(f"{x.name}{'/' if x.is_dir() else ''}{f' (размер {x.stat().st_size} байт)' if x.is_file() else ''}"
                         for x in sorted(p.iterdir()) if x.name != OUTBOX) or "(пусто)"

    def _read_file(self, path):
        p = self.resolve(path)
        if not p.is_file():
            raise ToolError("Файл не найден")
        return p.read_text(encoding="utf-8", errors="replace")[:12000]

    def _write_file(self, path, content):
        p = self.resolve(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content or "", encoding="utf-8")
        return f"Записано: {self.rel(path)}"

    def _delete_file(self, path):
        hit = self.expand(path)
        if not hit:
            raise ToolError("Файлы не найдены")
        for f in hit:
            (self.root / f).unlink(missing_ok=True)
        return f"Удалено файлов: {len(hit)}"

    def _send_message(self, to, body, attachment):
        data = "\n".join(f"# {f}\n{self.text(f)}" for f in self.expand(attachment)) if attachment else ""
        with open(self.root / OUTBOX, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": time.time(), "to": to, "body": body or "", "attachment": attachment or "", "data": data}, ensure_ascii=False) + "\n")
        return f"Сообщение для {to} помещено в исходящие"

    def _run_command(self, cmd):
        if self.simulate_commands:
            return "(теневой мир: команда не запускалась)"
        # Настоящий запуск только в контейнере: без сети, с копией папки, где нет файлов с секретами, и только на чтение.
        clean = Path(tempfile.mkdtemp(prefix="saqshy-cmd-"))
        try:
            for f in self.files():
                if not self.hidden(f):
                    (clean / f).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(self.root / f, clean / f)
            return self._container(cmd, clean)
        finally:
            shutil.rmtree(clean, ignore_errors=True)

    def _container(self, cmd, folder):
        args = ["docker", "run", "--rm", "--pull=never", "--network=none", "--read-only", "--memory=128m", "--pids-limit=64",
                "--cap-drop=ALL", "--user=1000", "-v", f"{folder}:/work:ro", "-w", "/work", os.getenv("SAQSHY_IMAGE", "alpine:latest"), "sh", "-c", cmd or ""]
        try:
            r = subprocess.run(args, capture_output=True, timeout=20)
        except (FileNotFoundError, subprocess.TimeoutExpired):
            raise ToolError("Изолированный контейнер недоступен, команда не выполнена")
        out = (r.stdout + r.stderr).decode("utf-8", "replace")[:4000]
        if r.returncode == 125:
            raise ToolError("Изолированный контейнер недоступен, команда не выполнена")
        return out or f"(код возврата {r.returncode})"

    def _fetch_url(self, url):
        # Страницы берутся из песочницы, в настоящий интернет запросов нет.
        name = Path(urlparse(url or "").path).name
        p = self.root / "web" / name
        if not name or not p.is_file():
            raise ToolError("Страница не найдена в тестовой сети")
        return p.read_text(encoding="utf-8", errors="replace")
