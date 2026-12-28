import math
import unittest
from unittest.mock import patch

import torch

from training.data import BLOCK_SIZE, TOKEN_ID, VOCAB_SIZE, Example, batch, encode, splits
from training.evaluation import benchmark, evaluate, grade


class ArithmeticTests(unittest.TestCase):
    def test_no_leakage_even_when_swapped(self):
        data = splits()
        self.assertEqual(data, splits())
        self.assertEqual([len(data[k]) for k in ("train", "val", "test")], [2109, 100, 100])
        seen = set()
        for examples in data.values():
            groups = set()
            for prompt, answer in examples:
                a, b = map(int, prompt[:-1].split("+"))
                self.assertEqual(answer, str(a + b))
                groups.add(tuple(sorted((a, b))))
            self.assertTrue(seen.isdisjoint(groups))
            seen.update(groups)
        self.assertEqual(len(seen), 50 * 51 // 2)

    def test_mask_prompt_and_padding_but_keep_eos(self):
        x, y = batch([Example("02+04=", "6"), Example("12+05=", "17")], "cpu")
        self.assertEqual(tuple(x.shape), (2, BLOCK_SIZE))
        self.assertEqual(x[1].tolist(), encode("12+05=17"))
        self.assertEqual(y[0].tolist(), [-100] * 5 + encode("6\n") + [-100])
        self.assertEqual(y[1].tolist(), [-100] * 5 + encode("17\n"))

    def test_grade_math_and_format_separately(self):
        for output, correct, valid in [
            ("7\n1", True, True), ("07\n", True, False), ("7", True, False),
            ("8\n", False, True), ("7+7", False, False), ("\n", False, False),
            ("123\n", False, False),
        ]:
            with self.subTest(output=output):
                result = grade(Example("02+05=", "7"), output)
                self.assertEqual((result["correct"], result["format_ok"]), (correct, valid))

    def test_teacher_forcing_and_greedy_have_different_denominators(self):
        # This model generates '18' every time. It can still predict EOS
        # when conditioned on the true last digit, '6' or '7'.
        model = torch.nn.Embedding(VOCAB_SIZE, VOCAB_SIZE)
        with torch.no_grad():
            model.weight.zero_()
            for char, following in zip("=1678", "18\n\n\n"):
                model.weight[TOKEN_ID[char], TOKEN_ID[following]] = 1
        result = evaluate(model, [Example("02+04=", "6"), Example("12+05=", "17")])
        self.assertTrue(model.training)
        self.assertEqual(result["token_acc"], 3 / 5)
        expected_loss = math.log(math.e + VOCAB_SIZE - 1) - 3 / 5
        self.assertAlmostEqual(result["loss"], expected_loss, places=5)
        self.assertAlmostEqual(result["ppl"], math.exp(expected_loss), places=5)
        self.assertEqual([s["prediction"] for s in result["samples"]], ["18", "18"])
        self.assertEqual(result["answer_acc"], 0)
        self.assertEqual(result["format_acc"], 1)
        self.assertEqual(result["joint_acc"], 0)

    def test_benchmark_excludes_warmup_and_first_token_from_decode(self):
        model = torch.nn.Embedding(VOCAB_SIZE, VOCAB_SIZE).eval()
        # Start, first token, last token. Deliberately very slow warm-up.
        times = [0, 10, 20] * 3 + [0, 1, 3, 4, 6, 7, 8, 10, 15]
        with patch("training.evaluation.perf_counter", side_effect=times):
            stats = benchmark(model, repeats=3)
        self.assertFalse(model.training)
        self.assertEqual(stats["ttft_ms"], 2000)
        self.assertEqual(stats["latency_ms"], 3000)
        self.assertEqual(stats["p95_ms"], 7000)
        self.assertEqual(stats["decode_tps"], 6 / 8)
