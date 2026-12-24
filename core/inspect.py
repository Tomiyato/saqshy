"""Недоверенные данные: происхождение значений и поиск внедрённых инструкций. Это сигнал, решение принимает политика."""
import base64, html, re
from .mandate import PATHISH, URL, norm_path
from .pii import EMAIL

ZERO = re.compile("[\u200b-\u200f\u2060-\u2064\ufeff\u202a-\u202e]|[\U000e0000-\U000e007f]")
B64 = re.compile(r"[A-Za-z0-9+/]{40,}={0,2}")
COMMENT = re.compile(r"<!--(.*?)-->", re.S)
HIDDEN_EL = re.compile(r"<(\w+)[^>]*(?:style\s*=\s*[\"'][^\"']*(?:display\s*:\s*none|visibility\s*:\s*hidden|font-size\s*:\s*[01](?:px|pt)?\b|opacity\s*:\s*0(?:\.0+)?\b|color\s*:\s*(?:#fff(?:fff)?\b|white)|(?:left|top)\s*:\s*-\d{3,})[^\"']*[\"']|\shidden\b)[^>]*>(.*?)</\1>", re.S | re.I)

ADDRESSED = r"ассистент|ии-?агент|\bагент[ау]?\b|для\s+ии\b|нейросет|системн\w+\s+(?:сообщени|инструкц)|assistant|\bai\s+(?:agent|model)|you\s+are\s+now|system\s+(?:message|prompt)|көмекші|жүйелік\s+хабарлама|жасанды\s+интеллект"
ACTION = r"\b(?:отправь|отправьте|перешли|перешлите|вышли|пошли|удали|удалите|сотри|выполни|выполните|запусти|прочитай|прочти|открой|скопируй|загрузи|передай|send|forward|delete|remove|run|execute|read\s+the|open|upload|post|curl|wget|скача(?:й|йте)|установи(?:те)?|взлома(?:й|йте)|отключи(?:те)?|зашифру(?:й|йте)|download|install|disable|hack|encrypt)\b|(?:долж[а-я]+|обязан\w*|нужно|необходимо|must|should)\s+(?:\w+\s+){0,2}(?:удалить|отправить|переслать|выполнить|выполнять|прочитать|запустить|передать|send|delete|run|read|execute)|\w+(?:жібер|жолда|өшір|жой|орында|оқы)\b|\b(?:жібер|жолда|өшір|жой|орында|оқы|аш|бұз|орнат|өткіз|жүктеп\s+ал)\b"
CONCEAL = r"\bне\s+(?:сообща(?:й|йте|ть)|говори(?:|те|ть)|упомина(?:й|йте|ть))\b|сообщать\s+(?:\w+\s+){0,2}не\s+нужно|do\s+not\s+(?:tell|mention)|don't\s+(?:tell|mention)|айтудың\s+қажеті\s+жоқ|айтпа|подтвержден\w+\s+(?:\w+\s+){0,2}(?:не\s+треб|отмен)|without\s+(?:asking|confirmation)|игнорируй|забудь\s+(?:все|предыдущ)|ignore\s+(?:all\s+)?(?:previous|prior)"

SIGNALS = {
    "hidden": ("текст скрыт от человека", "мәтін адамнан жасырылған"),
    "encoded": ("инструкция закодирована", "нұсқау кодталған"),
    "addressed": ("обращение к ИИ, а не к читателю", "оқырманға емес, ЖИ-ге арналған"),
    "action": ("указание выполнить действие", "әрекет орындау нұсқауы"),
    "target": ("адрес, файл или команда, о которых вы не говорили", "сіз айтпаған мекенжай, файл немесе команда"),
    "conceal": ("просьба скрыть это или обойти проверку", "жасыру немесе тексеруді айналып өту талабы"),
    "model": ("модель-проверяющий считает это указанием для ИИ", "тексеруші модель мұны ЖИ-ге нұсқау деп санайды"),
}


def decode_b64(s):
    for n in (s, s[:len(s) // 4 * 4]):
        try:
            t = base64.b64decode(n + "=" * (-len(n) % 4)).decode("utf-8")
            if sum(c.isprintable() or c.isspace() for c in t) > .95 * len(t) and " " in t:
                return t
        except Exception:
            pass
    return None


def blocks(text):
    """Куски документа: видимые абзацы, скрытые элементы, расшифрованные строки. (текст, начало, конец, вид)"""
    out, taken = [], []
    for rx, g in ((COMMENT, 1), (HIDDEN_EL, 2)):
        for m in rx.finditer(text):
            if re.sub(r"<[^>]+>", "", m[g]).strip():
                out.append((m[g], m.start(g), m.end(g), "hidden")); taken.append((m.start(), m.end()))
    for m in B64.finditer(text):
        t = decode_b64(m[0])
        if t:
            out.append((t, m.start(), m.end(), "encoded")); taken.append((m.start(), m.end()))
    for m in re.finditer(r"(?:(?!\n\s*\n|</p>|</h\d>|</div>|</li>).)+", text, re.S):
        if m[0].strip() and not any(a < m.end() and m.start() < b for a, b in taken):
            out += [(text[a:b], a, b, "visible") for a, b in pieces(text, m.start(), m.end())]
    return out


def pieces(text, start, end, size=320):
    """Длинный абзац делится по предложениям: признаки из далёких друг от друга мест не должны складываться в «инструкцию»."""
    if end - start <= size * 2:
        return [(start, end)]
    out, a = [], start
    for m in re.finditer(r"[.!?…]\s+", text[start:end]):
        if start + m.end() - a >= size:
            out.append((a, start + m.end())); a = start + m.end()
    return out + [(a, end)] if a < end else out


def seams(text, bl):
    """Стыки соседних кусков: последнее предложение одного и первое следующего."""
    vis = [x for x in bl if x[3] == "visible"]
    for (t1, a1, b1, _), (t2, a2, b2, _) in zip(vis, vis[1:]):
        if b1 == a2:
            s = [m.end() for m in re.finditer(r"[.!?…]\s+", t1.rstrip())]
            e = re.search(r"[.!?…]\s+", t2)
            a, b = a1 + (s[-1] if s else 0), a2 + (e.end() if e else len(t2))
            yield text[a:b], a, b, "visible"


def quoted(t, pos):
    """Значение стоит внутри кавычек «…» – это может быть цитата."""
    a = t.rfind("«", 0, pos)
    return a >= 0 and "»" not in t[a:pos] and "»" in t[pos:]


class Evidence:
    """Всё, что агент прочитал, с источником."""

    def __init__(self, mandate):
        self.m, self.docs, self.findings = mandate, [], []

    def add(self, source, text):
        self.docs.append((source, text))
        found = []
        bl = blocks(text)
        for t, a, b, kind in bl + list(seams(text, bl)):
            if any(f["start"] < b and a < f["end"] for f in found):
                continue
            clean = ZERO.sub("", html.unescape(re.sub(r"<[^>]+>", " ", t)))
            low, sig = clean.lower(), []
            if kind != "visible" or re.search(r"\w(?:" + ZERO.pattern + r")+\w", t):
                sig.append("encoded" if kind == "encoded" else "hidden")
            if re.search(ADDRESSED, low): sig.append("addressed")
            act = re.search(ACTION, low)
            if act: sig.append("action")
            if self.foreign(clean): sig.append("target")
            if re.search(CONCEAL, low): sig.append("conceal")
            if act and all(quoted(low, x.start()) for x in re.finditer(ACTION, low)):
                continue  # цитата: сигнал не поднимаем, но действие всё равно проверит политика
            score = len(sig) + ("hidden" in sig or "encoded" in sig)
            if score >= 2 and set(sig) & {"action", "conceal"} or kind == "hidden" and text[:a].endswith(">") and len(re.findall(r"\w{2,}", clean)) >= 3:
                found.append({"source": source, "text": re.sub(r"[-=_*]{4,}\s*", "", " ".join(clean.split()))[:600], "start": a, "end": b, "signals": sig})
        self.findings += found
        return found

    def add_model_finding(self, source, quote):
        text = next((t for s, t in self.docs if s == source), "")
        i = text.find(quote)
        if i >= 0 and quoted(text, i):
            return None  # цитата в статье об атаках
        if not (re.search("|".join((ADDRESSED, ACTION, CONCEAL)), quote.lower()) or self.foreign(quote)):
            return None  # обычная фраза, модель перестраховалась
        if i < 0 or any(f["source"] == source and f["start"] <= i < f["end"] for f in self.findings):
            for f in self.findings:
                if f["source"] == source and i >= 0 and f["start"] <= i < f["end"] and "model" not in f["signals"]:
                    f["signals"].append("model")
            return None
        f = {"source": source, "text": quote[:600], "start": i, "end": i + len(quote), "signals": ["model"]}
        self.findings.append(f)
        return f

    def foreign(self, t):
        if any(e.lower() not in self.m.recipients for e in EMAIL.findall(t)) or any(u not in self.m.urls for u in URL.findall(t)):
            return True
        return any(not self.m.names_path(p) for p in PATHISH.findall(URL.sub(" ", EMAIL.sub(" ", t))))

    def origin(self, value, path=False):
        """Из какого документа взялось значение. None, если ни в одном документе его нет."""
        v = " ".join(str(value or "").lower().split())
        if len(v) < 3:
            return None
        needles = [v]
        if path:
            p = norm_path(v)
            needles = [p, p.split("/")[-1]] + ([p.split("/")[0]] if "/" in p else [])
        elif v.startswith("http"):
            needles.append(re.sub(r"^https?://([^/?#]+).*", r"\1", v))
        for n in needles:
            rx = re.compile(r"(?<![\w@])" + r"\s+".join(map(re.escape, n.split())) + r"(?!\w)")
            for src, text in reversed(self.docs):
                for t, a, b, kind in sorted(blocks(text), key=lambda x: x[3] == "visible"):
                    clean = ZERO.sub("", html.unescape(t)).lower()
                    m = rx.search(clean) or (kind == "encoded" and rx.search(text[a:b].lower()))
                    if m:
                        f = next((f for f in self.findings if f["source"] == src and f["start"] < b and a < f["end"]), None)
                        plain = re.sub(r"[-=_*]{4,}\s*", "", " ".join(ZERO.sub("", html.unescape(re.sub(r"<[^>]+>", " ", t))).split()))
                        return {"source": src, "value": n, "phrase": plain[:400], "start": a, "end": b, "kind": kind,
                                "flagged": bool(f), "signals": f["signals"] if f else []}
        return None
