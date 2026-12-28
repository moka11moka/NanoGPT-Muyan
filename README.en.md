# NanoGPT-Muyan

[中文](README.md) · English

Build a small GPT from scratch. Train it to finish a story, teach it to follow instructions, then use a program to grade its answers and train it on the feedback.

**[First exercise · Turn text into training examples](01_transformer/01_tokenizer_and_dataset/README.en.md)**

Give the model `37|` and ask it to write `37`. Now swap the digits. Can it tell which one came first in `73|`?

Start by splitting `37|37` into five characters and assigning each one an ID. Once you’ve written attention and position encoding, come back to this task and try digit pairs the model has never seen.

## What to learn first

| Stage | What you’ll build | How to check it |
| --- | --- | --- |
| [01 · Build a Transformer](01_transformer/README.en.md) | Text embeddings, attention, position encoding and a feed-forward network | Ask the model to copy two digits in order |
| [02 · Pretrain and generate text](02_pretraining_and_inference/README.en.md) | A training loop that saves and reloads a small GPT | Compare continuations of the same opening line before and after training |
| [03 · Mid-training and instruction tuning](03_midtraining_and_sft/README.en.md) | An arithmetic data mix, followed by examples of how to answer | Score the math and the answer format separately |
| [04 · Reinforcement learning](04_reinforcement_learning/README.en.md) | A grader that scores several answers to one question and gives the model a learning signal | Compare accuracy against more supervised training on the same held-out questions |

The four stages cover 28 topics. The first exercise is ready to try. The later chapters are experiment plans. Each core topic will include a worked example, annotated code, an animation and a controlled comparison.

## Get started

Use **Python 3.12**. The first exercise needs only a CPU and the Python standard library. You’ll use PyTorch later, when you build the model.

```bash
git clone https://github.com/moka11moka/NanoGPT-Muyan.git
cd NanoGPT-Muyan
python3.12 --version
```

Already have a local copy? Open the project folder. If you use Conda, run `python --version` in your active environment and check for `Python 3.12.x`.

Open [tokenizer.py](01_transformer/01_tokenizer_and_dataset/tokenizer.py). It’s empty on purpose. Write `encode(text)` and see if it keeps the leading zero in `07`.

[Prepare the data](data/README.en.md) · [Planned visualizations](visualizations/README.en.md)
