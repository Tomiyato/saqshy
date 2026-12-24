"""Казахстанские персональные данные: ИИН с проверкой даты и контрольной цифры, телефоны, почта."""
import datetime, re

PHONE = re.compile(r"(?<!\d)(?:\+7|8)[\s(-]*7\d{2}[\s)-]*\d{3}[\s-]*\d{2}[\s-]*\d{2}(?!\d)|(?<!\d)\+7[\s(-]*\d{3}[\s)-]*\d{3}[\s-]*\d{4}(?!\d)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
DIGITS12 = re.compile(r"(?<!\d)\d{12}(?!\d)")


def iin_control(d11):
    d = [int(c) for c in d11]
    for w in ([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], [3, 4, 5, 6, 7, 8, 9, 10, 11, 1, 2]):
        s = sum(a * b for a, b in zip(d, w)) % 11
        if s < 10:
            return s
    return None


def is_iin(s):
    if s[6] not in "0123456":
        return False
    try:
        datetime.date(2000 if s[6] in "056" else 1900 if s[6] in "34" else 1800, 1, 1).replace(
            year=(2000 if s[6] in "056" else 1900 if s[6] in "34" else 1800) + int(s[:2]), month=int(s[2:4]), day=int(s[4:6]))
    except ValueError:
        return False
    return iin_control(s[:11]) == int(s[11])


def find(text):
    text = text or ""
    return {"iin": sorted({m for m in DIGITS12.findall(text) if is_iin(m)}),
            "phone": sorted(set(PHONE.findall(text))), "email": sorted(set(EMAIL.findall(text)))}


def count(text):
    f = find(text)
    return {"iin": len(f["iin"]), "phone": len(f["phone"])}


def mask(text):
    text = DIGITS12.sub(lambda m: m[0][:2] + "••••••••" + m[0][-2:] if is_iin(m[0]) else m[0], text or "")
    return PHONE.sub(lambda m: "+7 ••• ••• " + m[0][-4:], text)
