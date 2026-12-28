import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import torch

from training import data, runlog, train
from training.model import GPT


class TrainingTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def invoke(self, name, *args):
        with redirect_stdout(io.StringIO()):
            train.main(["--runs-dir", str(self.root), "--name", name, *args])
        return self.root / name

    def test_causal_attention(self):
        model = GPT(data.VOCAB_SIZE, data.BLOCK_SIZE).eval()
        x = torch.tensor([data.encode("12+05=17"), data.encode("12+05=99")])
        logits = model(x)
        torch.testing.assert_close(logits[0, :6], logits[1, :6])

    def test_train_validate_and_explicit_test(self):
        run = self.invoke("demo", "--steps", "7", "--eval-every", "4", "--log-every", "3")
        rows = runlog.read_rows(run / "metrics.jsonl")
        self.assertEqual([r["step"] for r in rows], [0, 3, 4, 6, 7])
        evaluations = [r for r in rows if "val" in r and "bench" in r]
        self.assertEqual([r["step"] for r in evaluations], [0, 4, 7])
        self.assertNotIn("train", rows[0])
        for row in rows[1:]:
            self.assertEqual(row["tokens"], row["step"] * 64 * data.BLOCK_SIZE)
            m = row["train"]
            self.assertAlmostEqual(m["train_tps"] * m["step_ms"] / 1000, 64 * data.BLOCK_SIZE)
        best = min(evaluations, key=lambda row: row["val"]["loss"])
        self.assertFalse(list(run.glob("test-*.json")))
        self.invoke("demo", "--test", "best")
        result = json.loads((run / f"test-{best['step']}.json").read_text())
        self.assertEqual(result["test"]["count"], len(data.splits()["test"]))
        self.assertEqual(rows, runlog.read_rows(run / "metrics.jsonl"))

    def test_resume_matches_uninterrupted_training(self):
        options = ("--batch-size", "8", "--seed", "73", "--eval-every", "4")
        full = self.invoke("full", "--steps", "8", *options)
        resumed = self.invoke("resumed", "--steps", "4", *options)
        # Simulate a process dying after logging a step but before saving weights.
        with (resumed / "metrics.jsonl").open("a") as log:
            log.write('{"step": 6}\n')
        self.invoke("resumed", "--resume", "--steps", "8")
        self.assertEqual([r["step"] for r in runlog.read_rows(resumed / "metrics.jsonl")], [0, 4, 8])
        for filename in ("last.pt", "best.pt"):
            expected = torch.load(full / filename, weights_only=True)
            actual = torch.load(resumed / filename, weights_only=True)
            self.assertEqual(actual["step"], expected["step"])
            for key, param in expected["model"].items():
                torch.testing.assert_close(actual["model"][key], param, rtol=0, atol=0)
