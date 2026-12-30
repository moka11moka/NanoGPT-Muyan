"""Preview the course without executing any notebook cells.

From the repository root, run
    python3 -m pip install 'markdown-it-py>=3,<5' 'Pygments>=2.15,<3'
    python3 tools/preview_lesson.py --serve

Omit --serve to create an offline outputs/lesson-preview.html snapshot.
Use --build-site DIR for a self-contained GitHub Pages directory.
External references and Colab still use the network.
"""

import argparse
import hashlib
import json
import re
import shutil
from functools import lru_cache
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from markdown_it import MarkdownIt
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer


ROOT = Path(__file__).resolve().parents[1]
LESSON = ROOT / "01_transformer/01_tokenizer_and_dataset"
OUTPUT = ROOT / "outputs/lesson-preview.html"
ANIMATION = ROOT / "visualizations/tokenizer.html"
TEMPLATE = Path(__file__).with_name("preview.html")
ILLUSTRATION = ROOT / "visualizations/tokenizer-preview.svg"
REPOSITORY = "https://github.com/moka11moka/NanoGPT-Muyan"
EXTRAS = {ROOT / name for name in ("data", "training", "visualizations")}
# Both sections use the same HTML. Keep the original preview deep links.
PARTS = {
    LESSON / "01_character_tokenizer": "tokenizer",
    LESSON / "02_next_token_dataset": "dataset",
}
RESOURCES = {
    "/" + path.relative_to(ROOT).as_posix(): path
    for path in (
        ILLUSTRATION,
        LESSON / "01_character_tokenizer/tokenizer.json",
        LESSON / "01_character_tokenizer/vocab_report.json",
        LESSON / "01_character_tokenizer/tokenizer.py",
        LESSON / "02_next_token_dataset/dataset.py",
    )
}


def course_files(folder=ROOT):
    """Only descend into numbered lessons. Never crawl data, runs or hidden directories."""
    for path in sorted(folder.iterdir()):
        if path.name.startswith(".") or path.is_symlink():
            continue
        if path.is_dir():
            if folder not in EXTRAS and (re.match(r"^\d+_", path.name) or path in EXTRAS):
                yield from course_files(path)
        elif path.is_file() and (
            path.name in {"README.md", "README.en.md", "LEARNING_PATH.md", "LEARNING_PATH.en.md"}
            or (path.suffix == ".ipynb" and folder != ROOT and folder not in EXTRAS)
        ):
            yield path


def animation_available():
    return ANIMATION.is_file() and ANIMATION.resolve() == ANIMATION


def catalog(files):
    folders, routes = {}, {}
    for path in files:
        directory = path.parent
        relative = directory.relative_to(ROOT)
        folder = folders.setdefault(relative.as_posix(), {"titles": {}, "pages": []})
        lang = "en" if path.stem.endswith(".en") else "zh"
        name = path.stem.removesuffix(".en")
        part = PARTS.get(directory, "~".join(relative.parts) or "home")
        if path.suffix == ".ipynb":
            kind = "notebook"
        elif name == "LEARNING_PATH":
            kind = "guide"
        else:
            kind = "readme"
            with path.open(encoding="utf-8") as stream:
                title = stream.readline().lstrip("# ").strip()
            folder["titles"][lang] = title or directory.name

        tab = kind if kind != "notebook" or name == part else f"notebook-{name}"
        route = f"{part}-{tab}-{lang}"
        routes[path] = route
        folder["pages"].append(dict(route=route, kind=kind, lang=lang, path=path.relative_to(ROOT).as_posix()))
        if kind == "readme" and directory in PARTS and animation_available():
            folder["pages"].append(dict(route=f"{part}-animation-{lang}", kind="animation",
                                        lang=lang, path="visualizations/tokenizer.html",
                                        fragment=part + ("-en" if lang == "en" else "")))
    return folders, routes


def local_link(url, path, routes, site):
    """Return an in-preview URL, an allowed resource, or None for a missing document."""
    default = "tokenizer-en" if ".en." in path.name else "tokenizer"
    if url.netloc == "moka11moka.github.io" and url.path == "/NanoGPT-Muyan/":
        if url.fragment in routes.values():
            return "#" + url.fragment
        target = ANIMATION
    elif url.scheme or url.netloc:
        return url.geturl()
    else:
        target = (path.parent / unquote(url.path)).resolve() if url.path else path
        if site and target == ANIMATION:
            # The relative HTML links describe GitHub's Download raw file action.
            return f"{REPOSITORY}/blob/main/visualizations/tokenizer.html"
    if target == ANIMATION and animation_available():
        section, sep, anchor = (url.fragment or default).partition("/")
        part = section.removesuffix("-en")
        lang = "en" if section.endswith("-en") else "zh"
        if f"{part}-readme-{lang}" in routes.values() and part in PARTS.values():
            return f"#{part}-animation-{lang}{sep}{anchor}"
    if target in routes:
        return "#" + quote(routes[target]) + ("/" + url.fragment if url.fragment else "")
    if target.suffix == ".py" and target.is_file() and (
        target.parent == ROOT / "training" or (site and target in RESOURCES.values())
    ):
        return f"{REPOSITORY}/blob/main/" + quote(target.relative_to(ROOT).as_posix())
    if target in RESOURCES.values() and target.is_file():
        return ("./" if site else "../") + target.relative_to(ROOT).as_posix()
    return None


def python_code(code, *_):
    return highlight(code, PythonLexer(), HtmlFormatter(nowrap=True))


def highlight_fence(code, language, *_):
    return python_code(code) if language in {"py", "python"} else escape(code)


MD = MarkdownIt("commonmark", {"highlight": highlight_fence}).enable("table")


def markdown(text, path, routes, site):
    """Keep local lesson links in the preview and rebase other local files."""
    tokens = MD.parse(text)
    for block in tokens:
        for token in [block, *(block.children or [])]:
            if token.type in {"html_inline", "html_block"}:
                # Preserve the lesson's native disclosure widgets, not arbitrary HTML.
                token.content = "".join(
                    s if re.fullmatch(r"</?(?:details|summary)>", s) else escape(s)
                    for s in re.split(r"(</?(?:details|summary)>)", token.content)
                )
            if token.type not in {"link_open", "image"}:
                continue
            attr = "href" if token.type == "link_open" else "src"
            url = urlsplit(token.attrGet(attr))
            href = local_link(url, path, routes, site)
            if href is None:
                if site:
                    raise ValueError(f"{path.relative_to(ROOT)}: unresolved link {url.geturl()}")
                token.attrs.pop(attr, None)
                token.attrSet("class", "missing")
                token.attrSet("title", "未找到本地预览文件 · " + url.path)
                continue
            token.attrSet(attr, href)
            if token.type == "link_open" and not href.startswith("#"):
                token.attrSet("target", "_blank")
                token.attrSet("rel", "noopener noreferrer")
                if url.hostname == "colab.research.google.com":
                    token.attrSet("class", "remote")
    return MD.renderer.render(tokens, MD.options, {})


def render(path, routes, site):
    source = path.read_text(encoding="utf-8")
    if path.suffix == ".md":
        return markdown(source, path, routes, site)

    cells = []
    for cell in json.loads(source)["cells"]:
        text = "".join(cell["source"])
        if cell["cell_type"] == "markdown":
            cells.append(markdown(text, path, routes, site))
        elif cell["cell_type"] == "code":
            placeholder = "Practice cell" if ".en." in path.name else "空白练习格"
            code = python_code(text) if text.strip() else f'<span class="empty">{placeholder}</span>'
            cells.append(f'<div class="cell"><samp>In [ ]</samp><pre><code>{code}</code></pre></div>')
    return "\n".join(cells)


def render_preview(files=None, version="", *, site=False):
    folders, routes = catalog(course_files() if files is None else files)
    articles = []
    for path, route in routes.items():
        try:
            content = render(path, routes, site)
        except (ValueError, TypeError, KeyError) as exc:
            if site:
                raise ValueError(f"Cannot publish {path.relative_to(ROOT)}: {exc}") from exc
            # A partially saved notebook should not block the rest of the course.
            content = f'<p class="missing">{escape(path.name)} 暂时无法解析。保存后会重试。</p><pre>{escape(str(exc))}</pre>'
        articles.append(f'<article data-route="{escape(route)}" lang="{route[-2:]}" hidden>{content}</article>')
    metadata = json.dumps(folders, ensure_ascii=False).replace("<", r"\u003c")
    template = TEMPLATE.read_text(encoding="utf-8").replace("__MODE__", "site" if site else "preview")
    # Insert authored content only after replacing the template markers.
    before, after = template.replace("__VERSION__", version).split("<!--articles-->")
    return before + "\n".join(articles) + after.replace("<!--catalog-->", metadata)


def build_site(output):
    """Publish only course reading material, notebooks and explicit teaching assets."""
    if output.exists() and any(output.iterdir()):
        raise ValueError(f"Choose an empty output directory: {output}")
    files = tuple(course_files())
    page = render_preview(files, site=True)
    assets = [ANIMATION, *(p for p in RESOURCES.values() if p.suffix != ".py"),
              *(p for p in files if p.suffix == ".ipynb")]
    for source in assets:
        if source.resolve() != source or not source.is_file():
            raise ValueError(f"Missing or symlinked course asset: {source.relative_to(ROOT)}")
    for source in assets:
        destination = output / source.relative_to(ROOT)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
    (output / "index.html").write_text(page, encoding="utf-8")
    print(f"Built {len(files)} documents and {len(assets)} assets in {output}")



# Only inject the watcher into responses from the loopback server.
# The published lesson and offline snapshot contain no polling code.
REFRESH = """
<script>
(() => {
  const key = "lesson-reload:" + location.pathname;
  const saved = JSON.parse(sessionStorage.getItem(key) || "null");
  sessionStorage.removeItem(key);
  if (saved && saved.hash === location.hash) {
    document.querySelectorAll("details").forEach((d, i) => d.open = saved.open.includes(i));
    requestAnimationFrame(() => scrollTo(0, saved.y));
  }
  async function check() {
    const status = document.getElementById("live-status");
    try {
      const res = await fetch(location.pathname, {method:"HEAD", cache:"no-store"});
      const tag = res.headers.get("ETag");
      if (!res.ok || !tag) throw Error();
      if (tag !== '"VERSION"') {
        const open = Array.from(document.querySelectorAll("details"), (d, i) => d.open ? i : -1);
        sessionStorage.setItem(key, JSON.stringify({hash: location.hash, y: scrollY, open}));
        location.reload();
        return;
      }
      if (status) status.dataset.state = "live";
    } catch {
      if (status) status.dataset.state = "retry";
    }
    setTimeout(check, document.hidden ? 3500 : 900);
  }
  check();
})();
</script>
"""


def signature(paths):
    # Include paths to detect renames even when the editor preserves modification time.
    stamps = [(p.relative_to(ROOT).as_posix(), p.stat().st_mtime_ns) for p in paths]
    return hashlib.sha256(repr(stamps).encode()).hexdigest()[:20]


@lru_cache(maxsize=3)
def live_page(animation, files, version):
    if animation:
        html = ANIMATION.read_text(encoding="utf-8")
    else:
        html = render_preview(files, version)
    if "</body>" not in html:
        raise ValueError("Waiting for a complete HTML document")
    return html.replace("</body>", REFRESH.replace("VERSION", version) + "</body>").encode()


class PreviewHandler(BaseHTTPRequestHandler):
    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        if self.headers.get("Host") not in {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}:
            return self.send_error(403)
        path = urlsplit(self.path).path
        content_type = "text/html"
        version = None
        try:
            if path in ("/", "/outputs/lesson-preview.html"):
                files = tuple(course_files())
                sources = [TEMPLATE, *files]
                if ILLUSTRATION.is_file() and not ILLUSTRATION.is_symlink():
                    sources.append(ILLUSTRATION)
                # The frame watches edits to the HTML itself. The parent only needs
                # to refresh its tabs when the animation appears or disappears.
                version = signature(sources) + ("-lesson" if animation_available() else "")
                data = live_page(False, files, version)
            elif path == "/visualizations/tokenizer.html" and ANIMATION.resolve() == ANIMATION:
                version = signature([ANIMATION])
                data = live_page(True, (), version)
            elif path in RESOURCES and RESOURCES[path].resolve() == RESOURCES[path]:
                data = RESOURCES[path].read_bytes()
                content_type = {".json": "application/json", ".svg": "image/svg+xml"}.get(
                    RESOURCES[path].suffix, "text/plain")
            else:
                return self.send_error(404)
        except (ValueError, OSError, KeyError) as exc:
            # A save can briefly replace a file. Keep the old view until the next poll.
            self.log_error("%s", exc)
            return self.send_error(503, "Waiting for valid lesson files")
        self.send_response(200)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        if version:
            self.send_header("ETag", f'"{version}"')
        self.end_headers()
        if self.command == "GET":
            self.wfile.write(data)

    def log_request(self, code="-", size="-"):
        if self.command != "HEAD":
            super().log_request(code, size)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--serve", action="store_true", help="Serve a live local preview")
    mode.add_argument("--build-site", type=Path, metavar="DIR", help="Build the student site into an empty directory")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if args.build_site:
        build_site(args.build_site)
    elif args.serve:
        with ThreadingHTTPServer(("127.0.0.1", args.port), PreviewHandler) as server:
            print(f"http://127.0.0.1:{server.server_port}/   (Ctrl+C to stop)", flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
    else:
        OUTPUT.parent.mkdir(exist_ok=True)
        OUTPUT.write_text(render_preview(), encoding="utf-8")
        print(OUTPUT)
