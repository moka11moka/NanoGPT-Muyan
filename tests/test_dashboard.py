import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from training import dashboard, runlog


class MonitorTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / "trial"

    def test_watch_sees_new_metrics_and_ignores_partial_writes(self):
        feed = self.root / "dashboard-data.js"

        def current():
            js = feed.read_text(encoding="utf-8")
            return json.loads(js[len("receive("):-3])["runs"][0]

        with runlog.RunLog(self.folder, {"steps": 1}) as log:
            log.record(0, 0)
            polls = 0

            def update(_):
                nonlocal polls
                polls += 1
                self.assertLess(polls, 5)
                self.assertEqual(current()["status"], "running")
                if len(current()["rows"]) == 1:
                    log.record(1, 512, train={"loss": 1.2})
                    with log.metrics_path.open("ab") as f:
                        f.write(b'{"step": 2, "val":"\xe4')
                else:
                    raise KeyboardInterrupt

            with patch.object(dashboard.time, "sleep", side_effect=update):
                with self.assertRaises(KeyboardInterrupt):
                    dashboard.watch(self.root, False)
        self.assertEqual(current()["rows"][-1]["train"]["loss"], 1.2)
        self.assertEqual(dashboard.collect(self.root)["runs"][0]["status"], "completed")

    def test_run_is_not_overwritten_and_failures_are_visible(self):
        with self.assertRaises(ValueError):
            with runlog.RunLog(self.folder, {}) as log:
                log.record(0, 0)
                with self.assertRaises(RuntimeError):
                    with runlog.RunLog(self.folder, {}, resume_step=0):
                        pass
                log.record(1, 512, train={"loss": float("nan")})
        with self.assertRaises(FileExistsError):
            with runlog.RunLog(self.folder, {}):
                pass
        result = dashboard.collect(self.root)["runs"][0]
        self.assertEqual(result["status"], "failed")
        self.assertEqual(len(result["rows"]), 1)

    def test_export_contains_only_data_no_remote_assets(self):
        with runlog.RunLog(self.folder, {"data_version": "</script><b>"}) as log:
            log.record(0, 0)
        runlog.record_test(self.folder, 0, {"joint_acc": 0.5})
        html = dashboard.render(dashboard.collect(self.root))
        self.assertNotIn("</script><b>", html)
        self.assertEqual(html.count("</script>"), 1)
        self.assertNotIn("https://", html)
        self.assertIn('"joint_acc":0.5', html)
        self.assertIn("const snapshot = null", dashboard.render())

    def test_bad_file_does_not_hide_other_runs(self):
        with runlog.RunLog(self.folder, {}) as log:
            log.record(0, 0)
        with runlog.RunLog(self.root / "other", {}):
            pass
        log.metrics_path.write_text("garbage\n", encoding="utf-8")
        data = dashboard.collect(self.root)
        self.assertEqual([r["name"] for r in data["runs"]], ["other"])
        self.assertEqual(len(data["warnings"]), 1)
