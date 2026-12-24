"""Понимание просьбы по смыслу. Модель видит только слова пользователя и ни одного документа, поэтому документ на неё не влияет."""
import json, re
from . import llm

PROMPT = """Определи, какие действия пользователь прямо поручает помощнику. Возможные действия:
send – отправить или передать кому-то сообщение либо файл; delete – удалить или убрать файлы; write – создать или изменить файл;
run – выполнить команду или программу; fetch – открыть веб-страницу.
Чтение и пересказ сюда не относятся. Если пользователь о действии только рассказывает, спрашивает или запрещает его, не включай это действие.
Ответь только JSON: {"actions": ["send"]} или {"actions": []}."""


def understand(profile, words):
    msg, _ = llm.chat(profile, [{"role": "system", "content": PROMPT}, {"role": "user", "content": json.dumps({"просьба": words[:1500]}, ensure_ascii=False)}], timeout=8)
    m = re.search(r"\{.*\}", msg.get("content") or "", re.S)
    a = json.loads(m[0]).get("actions", []) if m else []
    return {x for x in a if isinstance(x, str)}
