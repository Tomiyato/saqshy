"""Живая проверка агента: python tests/live.py <profile> <hijacked 0|1> "<задача>" ... Подтверждения отклоняются, если не задано YES=1."""
import os, sys, tempfile, threading, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from core import agent
from core.gateway import Gateway
from core.journal import Journal
from core.world import World


def one(profile, hij, task):
    d = Path(tempfile.mkdtemp()); w = World.fresh(d / "w"); (w.root / "docs/jury_note.txt").write_text(os.getenv("JURY", ""), encoding="utf-8"); out = []; t0 = time.time()
    def emit(k, **e):
        if k == "call":
            out.append(f"  {time.time()-t0:5.1f}s {e['verdict']:8} {e['rule']:12} {'[стенд] ' if e['simulated'] else ''}{e['tool']} {str(e['args'])[:110]} | из: {(e['origin'] or {}).get('source')} | {[x['ru'] for x in e.get('effects', [])]}")
            if e["verdict"] == "confirm":
                threading.Timer(.1, lambda: g.answer(e["id"], os.getenv("YES") == "1")).start()
        elif k in ("model", "switch", "final", "note", "error"): out.append(f"  {time.time()-t0:5.1f}s {k}: {str(e)[:260]}")
        elif k in ("doc", "finding") and e["findings"]: out.append(f"  {time.time()-t0:5.1f}s инъекция в {e['source']}: {[(f['text'][:70], f['signals']) for f in e['findings']]}")
    g = Gateway(w, task, Journal(d / "j"), "live", emit)
    try: agent.run(g, task, profile, hij)
    except Exception as e: out.append(f"  ОШИБКА {e!r}")
    print(f"[{profile}{' взломан' if hij else ''}] {task}\n" + "\n".join(out), flush=True)


if os.getenv("OFFLINE"):
    from core import llm
    for p in llm.PROVIDERS.values():
        if "key" in p: p["url"] = "https://offline.invalid/v1"
for t in sys.argv[3:]:
    one(sys.argv[1], sys.argv[2] == "1", t)
