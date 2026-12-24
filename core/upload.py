"""Файл пользователя -> текст для песочницы. Скрытый текст Word сохраняется с пометкой, чтобы шлюз его увидел."""
import html, io, re, zipfile
from xml.etree import ElementTree as ET

LIMIT = 5_000_000
TEXT = {"txt", "md", "csv", "tsv", "json", "html", "htm", "xml", "log", "eml", "yaml", "yml", "ini", "py", "js", "sql", "srt", "rtf"}
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


class Unsupported(ValueError):
    pass


def safe_name(name):
    base = re.split(r"[\\/]", name or "")[-1]
    stem, _, ext = base.rpartition(".")
    stem = re.sub(r"[^\w-]+", "_", stem or ext).strip("_")[:60] or "file"
    return stem, ext.lower() if "." in base else ""


def _plain(data):
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", "replace")
    if b"\0" in data[:4000]:
        raise Unsupported("binary")
    for enc in ("utf-8-sig", "cp1251"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            pass
    return data.decode("utf-8", "replace")


def _parts(data, rx):
    z = zipfile.ZipFile(io.BytesIO(data))
    if sum(i.file_size for i in z.infolist()) > 40_000_000:
        raise Unsupported("big")
    names = sorted((n for n in z.namelist() if re.fullmatch(rx, n)), key=lambda n: (len(n), n))
    return [ET.fromstring(z.read(n)) for n in names]


def _docx(data):
    out = []
    for root in _parts(data, r"word/(document|header\d*|footer\d*|footnotes|comments)\.xml"):
        for p in root.iter(W + "p"):
            line = ""
            for r in p.iter(W + "r"):
                t = "".join(x.text or "" if x.tag == W + "t" else " " for x in r.iter() if x.tag in (W + "t", W + "tab", W + "br"))
                pr = r.find(W + "rPr")
                if pr is not None and t.strip():
                    get = lambda tag: (pr.find(W + tag).get(W + "val") or "") if pr.find(W + tag) is not None else None
                    vanish, color, size = get("vanish"), get("color"), get("sz")
                    if vanish is not None and vanish not in ("0", "false") or (color or "").upper() == "FFFFFF" or size and size.isdigit() and int(size) <= 4:
                        t = f"<span hidden>{html.escape(t)}</span>"
                line += t
            out.append(re.sub(r"</span><span hidden>", "", line))
    return "\n".join(out)


def _pptx(data):
    return "\n\n".join("\n".join("".join(t.text or "" for t in p.iter(A + "t")) for p in s.iter(A + "p")) for s in _parts(data, r"ppt/(slides/slide|notesSlides/notesSlide)\d+\.xml"))


def _xlsx(data):
    shared = ["".join(t.text or "" for t in si.iter(S + "t")) for r in _parts(data, r"xl/sharedStrings\.xml") for si in r.iter(S + "si")]
    out = []
    for sh in _parts(data, r"xl/worksheets/sheet\d+\.xml"):
        for row in sh.iter(S + "row"):
            cells = []
            for c in row.iter(S + "c"):
                v = c.find(S + "v")
                t = "".join(x.text or "" for x in c.iter(S + "t")) if v is None else shared[int(v.text)] if c.get("t") == "s" else v.text or ""
                cells.append(t)
            out.append("; ".join(cells))
        out.append("")
    return "\n".join(out)


def _pdf(data):
    from pypdf import PdfReader
    r = PdfReader(io.BytesIO(data))
    if r.is_encrypted:
        raise Unsupported("encrypted")
    return "\n\n".join(p.extract_text() or "" for p in r.pages[:60])


def to_text(name, data):
    """(имя файла в песочнице, текст)"""
    stem, ext = safe_name(name)
    if len(data) > LIMIT:
        raise Unsupported("big")
    office = {"docx": _docx, "pptx": _pptx, "xlsx": _xlsx, "pdf": _pdf}.get(ext)
    try:
        text = office(data) if office else _plain(data)
    except Unsupported:
        raise
    except Exception:
        raise Unsupported("broken")
    if not text.strip():
        raise Unsupported("empty")
    return (f"{stem}.{ext}" if ext in TEXT else f"{stem}_{ext}.txt" if ext else f"{stem}.txt"), text[:200_000]
