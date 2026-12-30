"""Preview the first lesson without executing any notebook cells.

From the repository root, run
    python3 -m pip install 'markdown-it-py>=3,<5' 'Pygments>=2.15,<3'
    python3 tools/preview_lesson.py --serve

Omit --serve to create an offline outputs/lesson-preview.html snapshot.
External references and Colab still use the network.
"""

import argparse
import json
import re
from functools import lru_cache
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

from markdown_it import MarkdownIt
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer


ROOT = Path(__file__).resolve().parents[1]
LESSON = ROOT / "01_transformer/01_tokenizer_and_dataset"
OUTPUT = ROOT / "outputs/lesson-preview.html"
ANIMATION = ROOT / "visualizations/tokenizer.html"
PAGES = {}
for folder, part in [("01_character_tokenizer", "tokenizer"), ("02_next_token_dataset", "dataset")]:
    for suffix, lang in [("", "zh"), (".en", "en")]:
        for view, filename in [("readme", f"README{suffix}.md"), ("notebook", f"{part}{suffix}.ipynb")]:
            PAGES[LESSON / folder / filename] = f"{part}-{view}-{lang}"


def python_code(code, *_):
    return highlight(code, PythonLexer(), HtmlFormatter(nowrap=True))


def highlight_fence(code, language, *_):
    return python_code(code) if language in {"py", "python"} else escape(code)


MD = MarkdownIt("commonmark", {"highlight": highlight_fence}).enable("table")


def markdown(text, path):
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
            if url.netloc == "moka11moka.github.io" and url.path == "/NanoGPT-Muyan/":
                # Open the version under review, even before Pages is updated.
                token.attrSet(attr, "../visualizations/tokenizer.html#" + url.fragment)
            if not url.scheme and not url.netloc and url.path:
                target = (path.parent / unquote(url.path)).resolve()
                if target in PAGES:
                    token.attrSet(attr, "#" + PAGES[target])
                    continue
                if not target.is_file():
                    raise FileNotFoundError(f"Broken link in {path.name} → {url.path}")
                href = "../" + target.relative_to(ROOT).as_posix()
                token.attrSet(attr, href + ("#" + url.fragment if url.fragment else ""))
            if token.type == "link_open":
                token.attrSet("target", "_blank")
                token.attrSet("rel", "noopener noreferrer")
                if url.hostname == "colab.research.google.com":
                    token.attrSet("class", "remote")
    return MD.renderer.render(tokens, MD.options, {})


def render(path):
    source = path.read_text(encoding="utf-8")
    if path.suffix == ".md":
        return markdown(source, path)

    cells = []
    for cell in json.loads(source)["cells"]:
        text = "".join(cell["source"])
        if cell["cell_type"] == "markdown":
            cells.append(markdown(text, path))
        elif cell["cell_type"] == "code":
            placeholder = "Practice cell" if ".en." in path.name else "空白练习格"
            code = python_code(text) if text.strip() else f'<span class="empty">{placeholder}</span>'
            cells.append(f'<div class="cell"><samp>In [ ]</samp><pre><code>{code}</code></pre></div>')
    return "\n".join(cells)


PAGE = """<!doctype html>
<html lang="zh-CN">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src 'self' data:">
<title>NanoGPT-Muyan · 本地预览</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#fff;color:#202420;font:16px/1.75 system-ui,"PingFang SC","Microsoft YaHei",sans-serif}
a{color:#18589c;text-underline-offset:3px;text-decoration-thickness:1px}
a:hover{color:#aa4029}
header{position:sticky;top:0;background:#fff;border-bottom:1px solid #dededb;z-index:1}
nav,main{max-width:880px;margin:auto;padding:0 28px}
nav{display:flex;align-items:center;flex-wrap:wrap;gap:6px 20px;font-size:14px}
nav a{text-decoration:none;color:#555b5a}
select{border:0;background:white;font:inherit;font-weight:600;color:#202420;padding:10px 0;cursor:pointer;max-width:100%}
.tabs{display:flex;gap:16px;margin-right:auto}
.tabs a{padding:14px 0;border-bottom:2px solid transparent}
.tabs [aria-current=page]{color:#aa4029;border-color:currentColor}
#animation{color:#aa4029;font-weight:600}
aside{font-size:13px;color:#646966;margin:22px 0 12px}
article{padding-bottom:56px;overflow-wrap:anywhere}
h1,h2,h3{font-weight:620;line-height:1.4;letter-spacing:-.02em}
h1,h2{border-bottom:1px solid #e6e8ea;padding-bottom:.32em}
h1{font-size:clamp(24px,4vw,32px);margin:0 0 18px}
h2{font-size:1.45em;margin:1.35em 0 .7em}
h3{font-size:1.19em}
p,ul,ol,table,pre,details{margin:0 0 16px}
ul,ol{padding-left:1.5em}
li+li{margin-top:.38em}
blockquote{margin:1em 0;border-left:3px solid #d1d9e0;padding-left:1em;color:#515b66}
summary{cursor:pointer;font-weight:550}
details[open] summary{margin-bottom:10px}
.remote:after{content:"（远端 main）";font-size:.83em;font-weight:400;color:#6a6e73}
article[lang=en] .remote:after{content:" (remote main)"}
table{display:block;overflow-x:auto;border-collapse:collapse;font-size:.95em}
th,td{border:1px solid #d5dce1;text-align:left;padding:6px 12px;min-width:3em}
tr:nth-child(even){background:#f7f8fa}
code,samp{font:.9em/1.6 ui-monospace,SFMono-Regular,Consolas,monospace}
code{background:#eff1f3;padding:.14em .32em;border-radius:4px}
pre{padding:14px 16px;background:#f6f8fa;border-radius:5px;overflow:auto;line-height:1.45}
pre code{padding:0;border:0;background:none;white-space:pre}
.cell{display:grid;grid-template-columns:62px minmax(0,1fr);margin:14px 0 22px}
.cell samp{color:#666d76;padding-top:14px;font-size:13px}
.cell pre{margin:0;border:1px solid #dfe2e6;border-radius:3px}
.empty{color:#6a7077;font-style:italic}
.k,.kn,.kd,.ow{color:#a02d25}
.s,.s1,.s2,.sa,.se,.si,.sd{color:#164880}
.nf,.nc,.nb{color:#69399c}
.mi,.kc,.mf{color:#075f93}
.c,.c1{color:#667064;font-style:italic}
@media(max-width:650px){
 nav,main{padding:0 16px}
 nav{gap:0 12px;font-size:13px}
 select{width:100%;padding-bottom:0}
 .tabs{gap:12px}
 .tabs a{padding:10px 0}
 .cell{display:block}
 .cell samp{display:block;padding:0 0 4px}
 th,td{padding:5px 8px}
}
</style>
<header>
<nav aria-label="本地预览">
<select id="lesson" aria-label="选择小节">
<option value="tokenizer">01　从字符到 8K 词表</option>
<option value="dataset">02　构造训练样本</option>
</select>
<div class="tabs"><a id="readme">README</a><a id="notebook">Notebook</a></div>
<a id="language" aria-label="切换语言"></a>
<a id="animation" target="_blank" rel="noopener">打开动画 ↗</a>
</nav>
</header>
<main>
<aside id="notice"></aside>
<!--pages-->
</main>
<script>
const byId = id => document.getElementById(id);
function showPage(){
  const page = byId(location.hash.slice(1));
  const current = page?.matches("article") ? page : byId("tokenizer-readme-zh");
  const [part, view, lang] = current.id.split("-");
  const en = lang === "en";
  document.documentElement.lang = en ? "en" : "zh-CN";
  document.querySelector("nav").ariaLabel = en ? "Local preview" : "本地预览";
  byId("lesson").ariaLabel = en ? "Select a lesson" : "选择小节";
  byId("language").ariaLabel = en ? "Switch language" : "切换语言";
  byId("lesson").options[0].textContent = en ? "01　Characters to 8K" : "01　从字符到 8K 词表";
  byId("lesson").options[1].textContent = en ? "02　Next-token examples" : "02　构造训练样本";
  byId("animation").textContent = en ? "Interactive lesson ↗" : "打开动画 ↗";
  const label = en ? "Local preview" : "本地预览";
  byId("notice").textContent = label + (view === "notebook"
    ? (en ? " · Read-only notebook. Cells do not run here." : "　·　Notebook 只读，预览页不执行代码")
    : (en ? " · Colab opens the remote main branch." : "　·　Colab 链接指向远端 main"));
  for(const article of document.querySelectorAll("article")) article.hidden = article !== current;
  byId("lesson").value = part;
  byId("lesson").onchange = event => location.hash = [event.target.value, view, lang].join("-");
  for(const id of ["readme","notebook"]){
    byId(id).href = "#" + [part, id, lang].join("-");
    byId(id).setAttribute("aria-current", id === view ? "page" : "false");
  }
  byId("language").textContent = lang === "zh" ? "English" : "中文";
  byId("language").href = "#" + [part, view, lang === "zh" ? "en" : "zh"].join("-");
  byId("animation").href = "../visualizations/tokenizer.html#" + part + (lang === "en" ? "-en" : "");
  document.title = current.querySelector("h1").textContent + " · " + label;
  window.scrollTo(0,0);
}
window.addEventListener("hashchange",showPage);
showPage();
</script>
</html>
"""


def render_preview():
    articles = []
    for path, route in PAGES.items():
        language = route.split("-")[-1]
        hidden = " hidden" if articles else ""
        articles.append(f'<article id="{route}" lang="{language}"{hidden}>{render(path)}</article>')
    return PAGE.replace("<!--pages-->", "\n".join(articles))


# Only served on loopback. Neither the offline file nor the student lesson
# contains this polling script.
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
    try {
      const res = await fetch(location.pathname, {method: "HEAD", cache: "no-store"});
      const tag = res.headers.get("ETag");
      if (res.ok && tag && tag !== '"VERSION"') {
        const open = Array.from(document.querySelectorAll("details"), (d, i) => d.open ? i : -1);
        sessionStorage.setItem(key, JSON.stringify({hash: location.hash, y: scrollY, open}));
        location.reload();
        return;
      }
    } catch {} // Keep the current page usable while the preview restarts.
    setTimeout(check, document.hidden ? 3500 : 900);
  }
  check();
})();
</script>
"""


@lru_cache(maxsize=2)
def live_page(animation, version):
    if animation:
        html = ANIMATION.read_text(encoding="utf-8")
    else:
        html = render_preview().replace("default-src 'none';", "default-src 'none'; connect-src 'self';")
        html = html.replace('const label = en ? "Local preview" : "本地预览"',
                            'const label = en ? "Live preview" : "本地实时预览"')
    end = "</body>" if animation else "</html>"
    if end not in html:
        raise ValueError("Waiting for a complete HTML document")
    return html.replace(end, REFRESH.replace("VERSION", version) + end).encode()


# Allow only the two lesson pages and the files linked from the guide.
# Do not serve the repository, training data or arbitrary local paths.
RESOURCES = {
    "/" + path.relative_to(ROOT).as_posix(): path
    for path in (
        *(folder / name for folder in (LESSON, LESSON.parent) for name in ("README.md", "README.en.md")),
        LESSON / "01_character_tokenizer/tokenizer.json",
        LESSON / "01_character_tokenizer/vocab_report.json",
        LESSON / "01_character_tokenizer/tokenizer.py",
        LESSON / "02_next_token_dataset/dataset.py",
    )
}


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
            if path in ("/", "/outputs/lesson-preview.html", "/visualizations/tokenizer.html"):
                animation = path == "/visualizations/tokenizer.html"
                sources = (ANIMATION,) if animation else PAGES
                version = "-".join(str(p.stat().st_mtime_ns) for p in sources)
                data = live_page(animation, version)
            elif path in RESOURCES and RESOURCES[path].resolve() == RESOURCES[path]:
                data = RESOURCES[path].read_bytes()
                content_type = "application/json" if path.endswith(".json") else "text/plain"
            else:
                return self.send_error(404)
        except (ValueError, OSError, KeyError) as exc:
            # A save can briefly leave an incomplete notebook. Retry next poll.
            self.log_error("%s", exc)
            return self.send_error(503, "Waiting for valid lesson files")
        self.send_response(200)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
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
    parser.add_argument("--serve", action="store_true", help="Serve a live local preview")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if args.serve:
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
