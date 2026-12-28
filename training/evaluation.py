"""Teacher-forced loss, one greedy answer per question and serial inference timing."""

import math
import statistics
from contextlib import contextmanager
from time import perf_counter

import torch
import torch.nn.functional as F

from .data import OUTPUT_SIZE, PROMPT_SIZE, VOCAB, batch, encode


@contextmanager
def _inference(model):
    was_training = model.training
    model.eval()
    try:
        with torch.inference_mode():
            yield next(model.parameters()).device
    finally:
        model.train(was_training)


def grade(example, generated):
    """Ignore tokens after EOS. '017' is numerically right for 17 but malformed."""
    prediction, eos, _ = generated.partition("\n")
    numeric = prediction.isascii() and prediction.isdigit()
    correct = numeric and int(prediction) == int(example.answer)
    format_ok = (numeric and bool(eos) and len(prediction) < OUTPUT_SIZE
                 and prediction == str(int(prediction)))
    return dict(prompt=example.prompt, answer=example.answer, prediction=prediction,
                correct=correct, format_ok=format_ok)


def _next(model, x):
    return model(x)[:, -1].argmax(-1, keepdim=True)


def evaluate(model, examples):
    if not examples:
        raise ValueError("Evaluation needs at least one question")
    with _inference(model) as device:
        x, y = batch(examples, device)
        logits = model(x)
        # Mean over supervised tokens, not examples of unequal answer lengths.
        loss = F.cross_entropy(logits.flatten(0, 1), y.flatten()).item()
        top1 = (logits.argmax(-1) == y).sum().item() / (y != -100).sum().item()

        # The generator never sees the reference answer, even at the second digit.
        prefix = x[:, :PROMPT_SIZE]
        for _ in range(OUTPUT_SIZE):
            prefix = torch.cat((prefix, _next(model, prefix)), dim=1)
        outputs = prefix[:, PROMPT_SIZE:].tolist()
    samples = [grade(ex, "".join(VOCAB[i] for i in tokens))
               for ex, tokens in zip(examples, outputs)]
    count = len(samples)
    return dict(loss=loss, ppl=math.exp(loss), token_acc=top1, count=count,
                answer_acc=sum(s["correct"] for s in samples) / count,
                format_acc=sum(s["format_ok"] for s in samples) / count,
                joint_acc=sum(s["correct"] and s["format_ok"] for s in samples) / count,
                samples=samples)


def synchronize(device):
    if device.type == "cuda":
        torch.cuda.synchronize(device)
    elif device.type == "mps":
        torch.mps.synchronize()


def benchmark(model, repeats=20):
    """Batch 1, resident prompt, no KV cache. Always generate the full token budget."""
    if repeats < 1:
        raise ValueError("repeats must be positive")
    first, total = [], []
    with _inference(model) as device:
        prompt = torch.tensor([encode("12+05=")], device=device)
        for i in range(3 + repeats):
            x = prompt
            synchronize(device)
            start = perf_counter()
            token = _next(model, x)
            synchronize(device)
            ready = perf_counter()
            for _ in range(OUTPUT_SIZE - 1):
                x = torch.cat((x, token), dim=1)
                token = _next(model, x)
            synchronize(device)
            end = perf_counter()
            if i >= 3:  # discard warm-up requests
                first.append(ready - start)
                total.append(end - start)
    decode_seconds = sum(t - f for t, f in zip(total, first))
    return dict(ttft_ms=statistics.median(first) * 1000,
                latency_ms=statistics.median(total) * 1000,
                p95_ms=sorted(total)[math.ceil(repeats * 0.95) - 1] * 1000,
                decode_tps=repeats * (OUTPUT_SIZE - 1) / decode_seconds,
                input_tokens=prompt.size(1), output_tokens=OUTPUT_SIZE, repeats=repeats)
