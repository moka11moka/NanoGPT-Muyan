"""Watch local runs without a server or export a self-contained HTML report."""

import argparse
import json
import time
import webbrowser
from pathlib import Path

from .runlog import as_json, atomic_write, process_alive, read_rows

WEB = Path(__file__).with_name("web")


def collect(root):
    runs, warnings = [], []
    for path in root.glob("*/run.json"):
        directory = path.parent
        try:
            meta = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(meta.get("config"), dict) or not isinstance(meta.get("started"), (int, float)):
                raise ValueError("Missing run configuration or start time")
            if meta["status"] == "running" and not process_alive(meta["pid"]):
                meta["status"] = "interrupted"
            meta.pop("pid", None)
            rows = read_rows(directory / "metrics.jsonl")
            tests = [json.loads(p.read_text(encoding="utf-8")) for p in directory.glob("test-*.json")]
            tests.sort(key=lambda report: report["time"])
            runs.append(dict(name=directory.name, rows=rows, tests=tests, **meta))
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            warnings.append(f"{directory.name} · {exc}")
    runs.sort(key=lambda run: run["started"], reverse=True)
    return dict(runs=runs, warnings=warnings)


def render(data=None):
    """Embed the payload as data, never as HTML originating from a run name."""
    html = (WEB / "index.html").read_text(encoding="utf-8")
    html = html.replace("/* styles */", (WEB / "style.css").read_text(encoding="utf-8"))
    html = html.replace("/* dashboard */", (WEB / "dashboard.js").read_text(encoding="utf-8"))
    payload = as_json(data).replace("<", "\\u003c")
    return html.replace("/* payload */", payload)


def watch(root, auto_open):
    page = root / "dashboard.html"
    feed = root / "dashboard-data.js"
    previous, written = None, 0.0
    print(f"Live dashboard · {page.resolve().as_uri()}  (Ctrl+C to stop)", flush=True)
    while True:
        # A heartbeat also catches killed trainers, which cannot update run.json.
        files = [p for p in root.glob("*/*") if p.suffix in (".json", ".jsonl")]
        signature = sorted((str(p), p.stat().st_mtime_ns) for p in files if p.is_file())
        if signature != previous or time.monotonic() - written >= 4:
            payload = dict(collect(root), heartbeat=time.time())
            atomic_write(feed, f"receive({as_json(payload)});\n")
            if previous is None:
                atomic_write(page, render())
                if auto_open:
                    webbrowser.open(page.resolve().as_uri())
            previous, written = signature, time.monotonic()
        time.sleep(0.5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs-dir", type=Path, default=Path("runs"))
    parser.add_argument("--export", type=Path, metavar="REPORT.html", help="Save a standalone snapshot and exit")
    parser.add_argument("--open", action="store_true", help="Also open the page in a browser")
    args = parser.parse_args()
    if args.export:
        if args.export.suffix.lower() != ".html":
            parser.error("--export needs an .html filename")
        data = collect(args.runs_dir)
        if not data["runs"]:
            parser.error(f"No readable experiments in {args.runs_dir}: {data['warnings']}")
        args.export.parent.mkdir(parents=True, exist_ok=True)
        atomic_write(args.export, render(data))
        print(args.export.resolve())
        if args.open:
            webbrowser.open(args.export.resolve().as_uri())
    else:
        args.runs_dir.mkdir(parents=True, exist_ok=True)
        try:
            watch(args.runs_dir, args.open)
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
