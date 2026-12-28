"""One directory per run. The reader never has to load a PyTorch checkpoint."""

import json
import os
import time
from pathlib import Path
from tempfile import NamedTemporaryFile


def atomic_write(path, text):
    """Publish one complete file, even while a dashboard is reading it."""
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as tmp:
        tmp.write(text)
    Path(tmp.name).replace(path)


def as_json(data):
    # Refuse NaN / infinity right where they occur, before poisoning later plots.
    return json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))


def read_rows(path):
    """Ignore only an unfinished final line, never a damaged evaluation."""
    if not path.exists():
        return []
    with path.open("rb") as f:
        return [json.loads(line) for line in f if line.endswith(b"\n")]


class RunLog:
    def __init__(self, run_dir, config, resume_step=None):
        self.path = Path(run_dir)
        self.config = config
        self.resume_step = resume_step
        self.meta_path = self.path / "run.json"
        self.metrics_path = self.path / "metrics.jsonl"

    def __enter__(self):
        now = time.time()
        if self.resume_step is None:
            self.path.mkdir(parents=True, exist_ok=False)
            self.meta = {"started": now, "resumes": []}
            self.last_step = -1
        else:
            self.meta = json.loads(self.meta_path.read_text(encoding="utf-8"))
            if self.meta["status"] == "running" and process_alive(self.meta["pid"]):
                raise RuntimeError(f"Another trainer is using {self.path}")
            # A crash may leave logs beyond the last atomic checkpoint.
            rows = [r for r in read_rows(self.metrics_path) if r["step"] <= self.resume_step]
            if not rows or rows[-1]["step"] != self.resume_step:
                raise ValueError("No log entry matches the saved step")
            atomic_write(self.metrics_path, "".join(as_json(r) + "\n" for r in rows))
            self.last_step = self.resume_step
            self.meta["resumes"].append({"step": self.last_step, "time": now})
        self.meta.update(config=self.config, pid=os.getpid(), status="running", updated=now, error=None)
        atomic_write(self.meta_path, as_json(self.meta))
        return self

    def record(self, step, tokens, train=None, val=None, bench=None):
        if step <= self.last_step:
            raise ValueError("Steps must increase within a run")
        row = dict(step=step, tokens=tokens, time=time.time())
        for key, values in [("train", train), ("val", val), ("bench", bench)]:
            if values is not None:
                row[key] = values
        with self.metrics_path.open("a", encoding="utf-8") as f:
            f.write(as_json(row) + "\n")
        self.last_step = step

    def __exit__(self, exc_type, exc, tb):
        status = "completed"
        if exc_type is not None:
            status = "interrupted" if isinstance(exc, KeyboardInterrupt) else "failed"
        self.meta.update(status=status, updated=time.time(), error=str(exc) if exc else None)
        atomic_write(self.meta_path, as_json(self.meta))


def process_alive(pid):
    if os.name != "posix":  # Signal zero is not a safe liveness probe on Windows.
        return True
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def record_test(run_dir, step, test):
    """Held-out reports are separate from the validation history used to select weights."""
    path = Path(run_dir) / f"test-{step}.json"
    atomic_write(path, as_json(dict(step=step, time=time.time(), test=test)))
