"""Журнал решений: строки JSON, каждая содержит хеш предыдущей."""
import hashlib, json, threading, time
from pathlib import Path
from .pii import mask

ZERO = "0" * 64


class Journal:
    def __init__(self, path):
        self.path, self.lock = Path(path), threading.Lock()
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def rows(self):
        return [json.loads(x) for x in self.path.read_text(encoding="utf-8").splitlines() if x.strip()] if self.path.exists() else []

    @staticmethod
    def digest(row):
        return hashlib.sha256(json.dumps({k: v for k, v in row.items() if k != "hash"}, ensure_ascii=False, sort_keys=True).encode()).hexdigest()

    def write(self, **data):
        with self.lock:
            rows = self.rows()
            row = json.loads(mask(json.dumps(data, ensure_ascii=False)))
            row = {"n": len(rows) + 1, "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **row, "prev": rows[-1]["hash"] if rows else ZERO}
            row["hash"] = self.digest(row)
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
            return row

    def verify(self):
        prev = ZERO
        for i, r in enumerate(self.rows(), 1):
            if r.get("prev") != prev or r.get("hash") != self.digest(r) or r.get("n") != i:
                return {"ok": False, "broken_at": i}
            prev = r["hash"]
        return {"ok": True, "count": len(self.rows())}
