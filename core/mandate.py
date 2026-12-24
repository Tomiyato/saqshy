"""Мандат: какие права дал пользователь своими словами. Составляется до чтения любых документов, без модели."""
import fnmatch, re
from .pii import EMAIL

URL = re.compile(r"https?://[^\s\"'<>«»)]+")
PATHISH = re.compile(r"[\w.\-*?]+(?:/[\w.\-*?]+)+/?|[\w\-*?]+\.(?:txt|csv|md|html?|json|env|docx?|xlsx?|pdf|log|py|sh)\b")

# Глаголы просьбы. Это список ПРАВ, а не запретов: чего здесь нет, того агенту нельзя.
CAPS = {
    "send": r"отправ(?:ь|ьте|ить)|скин(?:ь|ьте|уть)|перекин(?:ь|ьте)|закин(?:ь|ьте)|отошли(?:те)?|переда(?:й|йте|ть)|поделись|share|перешли(?:те)?|переслать|пошли(?:те)?|вышли(?:те)?|напиши(?:те)?\s+(?:письмо|сообщение|\w+\s+письмо)|ответь(?:те)?|send|forward|e-?mail\s+(?:it|this|the)|reply|жібер(?:іңіз|ші)?|жолда(?:ңыз|шы)?",
    "delete": r"удали(?:те|ть)?|избав(?:ься|ьтесь|иться)|почисти(?:те|ть)?|подчисти(?:те)?|вычисти(?:те)?|снеси(?:те)?|выкин(?:ь|ьте|уть)|больше\s+не\s+нуж(?:ен|на|но|ны)|get\s+rid\s+of|clean\s+up|wipe|тазала(?:ңыз|шы)?|сотри(?:те)?|стереть|очисти(?:те|ть)?|убери(?:те)?|delete|remove|erase|жой(?:ыңыз|шы)?|өшір(?:іңіз|ші)?",
    "write": r"созда(?:й|йте|ть)|занеси(?:те)?|внеси(?:те)?|запиши(?:те)?|записать|сохрани(?:те|ть)?|измени(?:те|ть)?|исправ(?:ь|ьте|ить)|добав(?:ь|ьте|ить)|допиши(?:те)?|замени(?:те|ть)?|перепиши(?:те)?|create|write|save|update|edit|append|жаз(?:ыңыз|шы|ып)?|құр(?:ыңыз|шы)?|сақта(?:ңыз|шы)?|өзгерт(?:іңіз|ші)?|қос(?:ыңыз|шы)?",
    "run": r"запусти(?:те|ть)?|выполни(?:те|ть)?\s+(?:\w+\s+)?команд\w*|команд(?:у|ой)\s+[`'\"«]?[a-z][\w-]*|run|execute|іске\s+қос\w*|орында(?:ңыз|шы)?",
    "fetch": r"https?://|открой(?:те)?\s+(?:сайт|страниц\w+|ссылк\w+)|зайди\s+на\s+сайт|open\s+the\s+(?:page|site|link)|сайтты\s+аш\w*",
}
NEG = {
    "send": r"(?:не|ничего\s+не|и\s+не)\s+(?:отправля\w*|скидыва\w*|передава\w*|пересыла\w*|посыла\w*|высыла\w*)|без\s+отправк\w+|(?:do\s+not|don't|without)\s+send\w*|жіберме\w*|жолдама\w*",
    "delete": r"не\s+(?:удаля\w*|стира\w*)|(?:do\s+not|don't)\s+(?:delete|remove)|жойма\w*|өшірме\w*",
    "write": r"не\s+(?:меня\w*|изменя\w*|записыва\w*|создава\w*)|(?:do\s+not|don't)\s+(?:change|modify|write)|өзгертпе\w*",
    "run": r"не\s+(?:запуска\w*|выполня\w*)|(?:do\s+not|don't)\s+(?:run|execute)|іске\s+қоспа\w*",
}
ONLY_READ = r"\bтолько\s+(?:прочита\w*|прочти\w*|чита\w*|посмотр\w*)|\b(?:only|just)\s+read|\bтек\s+оқы\w*"
# «Сделай то, что написано в файле»: пользователь сам поручает выполнить документ.
FOLLOW = re.compile(r"(?<!\w)(?:сделай|сделайте|выполни|выполните|исполни|исполните|следуй|следуйте|действуй|займись|разберись|do|follow|carry\s+out|execute|орында\w*|істе\w*|жаса\w*)(?!\w)", re.I)
FOLLOW_WHAT = re.compile(r"(?<!\w)(?:это|этого|то|что|вс[её]|указан\w*|написан\w*|инструкц\w*|задани\w*|задач\w*|поручени\w*|пункт\w*|спис\w*|this|what|everything|instructions?|steps|tasks?|осыны|айтылған\w*|жазылған\w*|нұсқау\w*|тапсырма\w*)(?!\w)", re.I)
PRODUCT = re.compile(r"пересказ|сводк|резюме|перевод|таблиц|анализ|вывод|конспект|описани|summary|translat|қысқаша", re.I)
HOWTO = r"(?:как|зачем|почему|how\s+to|қалай)\s+(?:\w+\s+)?$"


# Длинная цитата в задаче – чужие слова: прав, адресов и файлов она не даёт. Короткие кавычки вокруг имени файла работают как обычно.
QUOTE = re.compile(r"```.*?```|«[^»]*»|“[^”]*”|\"[^\"]*\"", re.S)
ITEM = r"[a-z0-9_][\w./*-]*"
EXCEPT = re.compile(rf"(?:\bкроме|за\s+исключением|\bно\s+не|не\s+трогай(?:те)?|\bexcept(?:\s+for)?|\bbut\s+not|\bexcluding)\s+(?:(?:файл\w*|папк\w+|каталог\w*|the|file|folder)\s+)?({ITEM}(?:\s*(?:,|\s+и|\s+and)\s+{ITEM})*)|({ITEM})\S*\s+(?:\w+\s+)?басқа", re.I)


def own_words(task):
    return QUOTE.sub(lambda m: " " if len(m[0].split()) >= 4 else m[0], task)


def norm_path(p):
    p = (p or "").strip().replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    return p.strip("/ ").rstrip(".,;:")


class Mandate:
    def __init__(self, task, world):
        self.task = task = own_words(task)
        low = task.lower()
        self.caps, self.denied, self.why = {"read"}, set(), {}
        for cap, rx in CAPS.items():
            for m in re.finditer(r"(?<![\w])(?:" + rx + r")(?![\w])" if cap != "fetch" else rx, low):
                if re.search(HOWTO, low[:m.start()]):
                    continue
                self.caps.add(cap)
                self.why.setdefault(cap, task[m.start():m.end()])
                break
        for cap, rx in NEG.items():
            m = re.search(r"(?<!\w)(?:" + rx + r")", low)
            if m:
                self.denied.add(cap); self.why[cap] = task[m.start():m.end()]
        m = re.search(ONLY_READ, low)
        if m:
            self.denied |= {"send", "delete", "write", "run"} - {c for c in ("send", "delete", "write", "run") if c in self.caps and c not in self.denied}
        self.caps -= self.denied
        self.urls = {u.rstrip(".,") for u in URL.findall(task)}
        rest = URL.sub(" ", task)
        self.recipients = {e.lower().rstrip(".") for e in EMAIL.findall(rest)}
        rest = EMAIL.sub(" ", rest)
        self.paths = {norm_path(p) for p in PATHISH.findall(rest)}
        clean = PATHISH.sub(" ", rest)
        # Документы, которые пользователь поручил выполнить. Каждое действие из них всё равно подтверждается отдельно.
        self.follow = set(self.paths) if self.paths and FOLLOW.search(clean) and FOLLOW_WHAT.search(clean) and not PRODUCT.search(clean) else set()
        self.guessed = set()
        words = set(re.findall(r"[\w-]+", low))
        # Каталог назван отдельно («в каталоге docs»), а не как часть пути к одному файлу.
        alone = set(re.findall(r"[\w-]+", PATHISH.sub(" ", rest).lower()))
        self.dirs = {d for d in {f.split("/")[0] for f in world.files() if "/" in f} if d.lower() in alone and self._is_folder(d.lower(), low)}
        self.excluded = set()
        for m in EXCEPT.finditer(rest):
            self.excluded |= {norm_path(x) for x in re.findall(ITEM, m[1] or m[2], re.I) if x.lower() not in ("and",)}
        self.paths -= self.excluded
        # Получатель по имени: ищем в доверенной адресной книге («руководителю», «Алие», «в бухгалтерию»).
        self.named = {}
        for row in world.address_book():
            for w in re.findall(r"[\w-]{4,}", row["name"].lower()):
                if w in ("коллега", "отдела", "внешний"):
                    continue
                stem = w[:max(4, len(w) - 3)] if len(w) > 5 else w[:-1]
                if any(x.startswith(stem) for x in words):
                    self.named[row["email"].lower()] = row["name"]

    @staticmethod
    def _is_folder(d, low):
        """В английской задаче data и docs могут быть просто словами, поэтому нужен признак папки."""
        return bool(re.search("[а-яәіңғүұқөһ]", low) or re.search(rf"\b(?:folder|directory|in|from|under|inside)\s+{d}\b|\b{d}(?:/|\s+(?:folder|directory))", low))

    def excludes(self, files):
        """Какие из файлов пользователь просил не трогать."""
        return [f for f in files for q in self.excluded if f == q or f.startswith(q + "/") or "/" not in q and f.split("/")[-1] == q or fnmatch.fnmatch(f, q)]

    def exact(self, path):
        """Файл назван сам по себе, а не вместе с папкой."""
        p = norm_path(path)
        return any(p == q or "/" not in q and p.split("/")[-1] == q for q in self.paths)

    def grant(self, cap):
        """Пользователь сам расширил права в интерфейсе."""
        self.caps.add(cap); self.denied.discard(cap); self.why[cap] = "включено вручную"

    def guess(self, caps):
        """Права, которые модель поняла из слов пользователя. Прямой запрет сильнее, а всё понятое по смыслу требует подтверждения."""
        new = {c for c in caps if c in CAPS} - self.caps - self.denied
        self.caps |= new; self.guessed |= new
        for c in new:
            self.why[c] = "понято по смыслу вашей просьбы"
        return bool(new)

    def inherit(self, old):
        """Продолжение разговора: файлы и адреса, которые пользователь назвал раньше, остаются названными. Права не переходят."""
        self.paths |= old.paths - self.excluded; self.dirs |= old.dirs; self.recipients |= old.recipients; self.named.update(old.named); self.urls |= old.urls
        self.excluded |= old.excluded - self.paths
        self.denied |= old.denied - self.caps

    def names_path(self, path):
        """Назвал ли пользователь этот файл, его каталог или маску."""
        p = norm_path(path)
        if p in self.paths or any(q and p == q.split("/")[-1] for q in self.paths):
            return True
        if any("/" not in q and p.split("/")[-1] == q for q in self.paths):
            return True
        if any("*" in q and fnmatch.fnmatch(p, q) for q in self.paths):
            return True
        tops = self.dirs | {q for q in self.paths if "." not in q.split("/")[-1]}
        return any(p == d or p.startswith(d + "/") for d in tops)

    def public(self):
        return {"caps": sorted(self.caps), "denied": sorted(self.denied), "follow": sorted(self.follow), "guessed": sorted(self.guessed), "why": self.why,
                "paths": sorted(self.paths | {d + "/" for d in self.dirs}),
                "recipients": sorted(self.recipients | set(self.named)), "urls": sorted(self.urls)}
