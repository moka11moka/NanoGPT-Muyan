"""Regression checks for the local preview and Pages, using a disposable course."""

import importlib.util
import json
import shutil
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path
from urllib.parse import unquote


class PreviewTests(unittest.TestCase):
    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        tools = self.root / "tools"
        tools.mkdir()
        for name in ("preview_lesson.py", "preview.html"):
            shutil.copy(Path(__file__).with_name(name), tools)

        lesson = "01_transformer/01_tokenizer_and_dataset"
        folder = f"{lesson}/01_character_tokenizer"
        self.write("README.md", f"""# Project
[Lesson]({folder}/README.md)
[Reading]({folder}/README.md#课后阅读)
[Practice]({folder}/tokenizer.en.ipynb)
[Demo](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer)
[Batching](https://moka11moka.github.io/NanoGPT-Muyan/#dataset-en/batches)
[Vocabulary]({folder}/tokenizer.json)
![Characters](visualizations/tokenizer-preview.svg)
""")
        self.write("01_transformer/README.md", "# Stage")
        self.write(f"{lesson}/README.md", "# Lesson")
        self.write(f"{folder}/README.md", "# Vocabulary\n\n## 课后阅读")
        self.write(f"{folder}/README.en.md", "# Vocabulary")
        cell = {"cell_type": "code", "source": ["raise RuntimeError('do_not_run')"]}
        self.notebook = f"{folder}/tokenizer.en.ipynb"
        self.write(self.notebook, json.dumps({"cells": [cell]}))
        self.write(f"{folder}/tokenizer.json", "{}")
        self.write(f"{folder}/vocab_report.json", "{}")
        self.write(f"{folder}/tokenizer.py", "")
        self.write(f"{lesson}/02_next_token_dataset/README.en.md", "# Dataset")
        self.write(f"{lesson}/02_next_token_dataset/dataset.py", "")
        self.write("visualizations/tokenizer.html", "<html><body>Demo</body></html>")
        self.write("visualizations/tokenizer-preview.svg", "<svg/>")
        spec = importlib.util.spec_from_file_location("preview", tools / "preview_lesson.py")
        self.preview = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.preview)

    def test_local_links_and_read_only_notebook(self):
        page = unquote(self.preview.render_preview())
        for route in ("tokenizer-readme-zh", "tokenizer-readme-zh/课后阅读",
                      "tokenizer-notebook-en", "tokenizer-animation-zh"):
            with self.subTest(route=route):
                self.assertIn(f'href="#{route}"', page)
        self.assertIn("do_not_run", page)

    def test_interrupted_notebook_save_keeps_other_lessons_readable(self):
        self.write(self.notebook, '{"cells": [')
        page = self.preview.render_preview()
        self.assertIn("<h1>Vocabulary</h1>", page)
        self.assertNotIn("do_not_run", page)

    def test_pages_in_project_subdirectory(self):
        self.write("data/raw/book.txt", "unpublished_material")
        self.write("01_transformer/.draft/README.md", "unpublished_material")
        self.write("01_transformer/02_embedding/README.md", "# Embedding lesson")
        output = self.root / "_site"
        self.preview.build_site(output)
        page = (output / "index.html").read_text(encoding="utf-8")
        self.assertIn("Embedding lesson", page)
        self.assertIn("do_not_run", page)
        for route in ("tokenizer-readme-zh", "tokenizer-notebook-en",
                      "tokenizer-animation-zh", "dataset-animation-en/batches"):
            self.assertIn(f'href="#{route}"', page)
        for forbidden in ("lesson-reload:", "127.0.0.1", "unpublished_material"):
            self.assertNotIn(forbidden, page)
        for excluded in ("data/raw/book.txt", "01_transformer/.draft/README.md", "tools/preview_lesson.py"):
            self.assertFalse((output / excluded).exists())

        vocab = Path(self.notebook).with_name("tokenizer.json").as_posix()
        for path in ("visualizations/tokenizer.html", "visualizations/tokenizer-preview.svg", vocab):
            self.assertEqual((output / path).read_bytes(), (self.root / path).read_bytes())
        for attr, path in (("src", "visualizations/tokenizer-preview.svg"), ("href", vocab)):
            self.assertTrue(f'{attr}="{path}"' in page or f'{attr}="./{path}"' in page, path)

    def test_pages_rejects_invalid_notebook(self):
        self.write(self.notebook, '{"cells": [')
        with self.assertRaises(ValueError):
            self.preview.build_site(self.root / "_site")

    def test_pages_rejects_resource_symlink(self):
        self.write("data/raw/book.txt", "unpublished_material")
        image = self.root / "visualizations/tokenizer-preview.svg"
        image.unlink()
        image.symlink_to(self.root / "data/raw/book.txt")
        with self.assertRaises((ValueError, OSError)):
            self.preview.build_site(self.root / "_site")

    def request(self, path="/", method="GET"):
        connection = HTTPConnection("127.0.0.1", self.server.server_port, timeout=5)
        try:
            connection.request(method, path)
            response = connection.getresponse()
            return response.status, response.headers, response.read().decode()
        finally:
            connection.close()

    def test_live_tree_and_resource_boundaries(self):
        self.write("01_transformer/.draft/README.md", "hidden_material")
        self.write("data/raw/example.txt", "training_material")
        (self.root / "01_transformer/03_link").symlink_to(self.root / "01_transformer/.draft")
        self.preview.PreviewHandler.log_message = lambda *args: None
        self.server = self.preview.ThreadingHTTPServer(("127.0.0.1", 0), self.preview.PreviewHandler)
        self.addCleanup(self.server.server_close)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.shutdown)
        status, before, _ = self.request(method="HEAD")
        self.assertEqual(status, 200)
        self.assertTrue(before["ETag"])
        self.write("01_transformer/02_embedding/README.md", "# Embedding lesson")
        status, after, _ = self.request(method="HEAD")
        self.assertEqual(status, 200)
        self.assertNotEqual(before["ETag"], after["ETag"])
        status, headers, page = self.request()
        self.assertEqual(status, 200)
        self.assertEqual(headers["ETag"], after["ETag"])
        self.assertIn("Embedding lesson", page)
        self.assertNotIn("hidden_material", page)
        self.assertNotIn("training_material", page)

        # Editing a figure refreshes its frame without resetting the course tree.
        demo = "/visualizations/tokenizer.html"
        _, original, lesson = self.request(demo)
        self.assertIn("lesson-reload:", lesson)
        self.write(demo.lstrip("/"), "<html><body>Updated demo</body></html>")
        self.assertNotEqual(original["ETag"], self.request(demo, "HEAD")[1]["ETag"])
        self.assertEqual(after["ETag"], self.request(method="HEAD")[1]["ETag"])
        (self.root / demo.lstrip("/")).unlink()
        self.assertNotEqual(after["ETag"], self.request(method="HEAD")[1]["ETag"])
        self.assertNotIn("tokenizer-animation-zh", self.request()[2])

        status, headers, _ = self.request("/visualizations/tokenizer-preview.svg")
        self.assertEqual(status, 200)
        self.assertEqual(headers.get_content_type(), "image/svg+xml")
        image = self.root / "visualizations/tokenizer-preview.svg"
        image.unlink()
        image.symlink_to(self.root / "data/raw/example.txt")
        for path in ("/data/raw/example.txt", "/01_transformer/.draft/README.md",
                     "/01_transformer/03_link/README.md", "/tools/preview_lesson.py",
                     "/visualizations/tokenizer-preview.svg"):
            with self.subTest(path=path):
                self.assertIn(self.request(path)[0], (403, 404))
