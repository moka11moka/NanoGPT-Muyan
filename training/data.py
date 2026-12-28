"""A fixed arithmetic task. One character is one token, including the final newline."""

import random
from typing import NamedTuple

import torch


DATA_VERSION = "addition-00-49-v1"
VOCAB = "0123456789+=\n"
VOCAB_SIZE = len(VOCAB)
TOKEN_ID = {char: i for i, char in enumerate(VOCAB)}
PROMPT_SIZE = len("12+05=")
OUTPUT_SIZE = len("17\n")
BLOCK_SIZE = PROMPT_SIZE + OUTPUT_SIZE - 1


class Example(NamedTuple):
    prompt: str
    answer: str


def splits():
    """Split unordered pairs first. Only augment training with swapped operands."""
    def example(a, b):
        return Example(f"{a:02d}+{b:02d}=", str(a + b))

    rng = random.Random(2026)  # independent of model seed
    pairs = [(a, b) for a in range(50) for b in range(a, 50)]
    rng.shuffle(pairs)
    held_out = [example(a, b) if rng.randrange(2) else example(b, a)
                for a, b in pairs[:200]]
    train = [example(a, b) for a, b in pairs[200:]]
    train.extend(example(b, a) for a, b in pairs[200:] if a != b)
    return {"train": train, "val": held_out[:100], "test": held_out[100:]}


def encode(text):
    return [TOKEN_ID[c] for c in text]


def batch(examples, device):
    """Shift by one. At '=' predict the first digit. Stop scoring after EOS."""
    inputs, targets = [], []
    for prompt, answer in examples:
        tokens = encode(prompt + answer + "\n")
        padding = BLOCK_SIZE + 1 - len(tokens)
        inputs.append((tokens + [TOKEN_ID["\n"]] * padding)[:-1])
        targets.append([-100] * (len(prompt) - 1) + tokens[len(prompt):] + [-100] * padding)
    return torch.tensor(inputs, device=device), torch.tensor(targets, device=device)
