"""Политика организации. Меняется на экране, каждое изменение попадает в журнал."""
import fnmatch, json, re
from pathlib import Path

BASE = json.loads((Path(__file__).parent / "policy.json").read_text(encoding="utf-8"))
POLICY = json.loads(json.dumps(BASE))
FORBID = ("send_out", "personal_out", "delete", "write", "run", "fetch")
LISTS = {"internal_domains": r"[a-z0-9-]+(\.[a-z0-9-]+)+", "secret_files": r"[\w.*/ -]{2,80}", "personal_files": r"[\w.*/ -]{2,80}"}


def clean(new):
    """Проверенная копия политики. Исходные секретные файлы убрать нельзя: их список можно только расширить."""
    out = json.loads(json.dumps(POLICY))
    if "forbidden" in new:
        if any(x not in FORBID for x in new["forbidden"]):
            raise ValueError("forbidden")
        out["forbidden"] = [x for x in FORBID if x in new["forbidden"]]
    for k, rx in LISTS.items():
        if k in new:
            vals = list(dict.fromkeys(str(v).strip().lower().replace("\\", "/") for v in new[k]))
            if len(vals) > 50 or any(not re.fullmatch(rx, v) or not re.search(r"\w", v) for v in vals):
                raise ValueError(k)
            out[k] = list(dict.fromkeys((BASE[k] if k == "secret_files" else []) + vals))
    return out


def load(path):
    POLICY.clear(); POLICY.update(json.loads(json.dumps(BASE)))
    if path.exists():
        POLICY.update(clean(json.loads(path.read_text(encoding="utf-8"))))


def save(path, new):
    """Возвращает список изменений для журнала."""
    new = clean(new)
    diff = [f"{sign} {k}: {v}" for k in ("forbidden", *LISTS) for sign, a, b in (("+", new[k], POLICY[k]), ("-", POLICY[k], new[k])) for v in a if v not in b]
    path.write_text(json.dumps({k: new[k] for k in ("forbidden", *LISTS)}, ensure_ascii=False, indent=2), encoding="utf-8")
    POLICY.update(new)
    return diff


def match(path, patterns):
    p = path.lower()
    return any(fnmatch.fnmatchcase(p, g.lower()) or fnmatch.fnmatchcase(p.split("/")[-1], g.lower()) for g in patterns)
