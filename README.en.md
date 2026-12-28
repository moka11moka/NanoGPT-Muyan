# NanoGPT-Muyan

[中文](README.md) · English

Build a small GPT from scratch. Train it to finish a story, teach it to follow instructions, then use a program to grade its answers and train it on the feedback.

## [Lesson 1 · How does a model read hello world?](01_transformer/01_tokenizer_and_dataset/README.en.md)

Start with `hello`. It has five letters but needs only four distinct IDs.

| Character | h | e | l | l | o |
| --- | --- | --- | --- | --- | --- |
| ID | 0 | 1 | 2 | 2 | 3 |

Both occurrences of `l` share an ID. Now try `hello world`. The space needs an ID too, or the text will come back as `helloworld`.

[Open the practice notebook](01_transformer/01_tokenizer_and_dataset/tokenizer.en.ipynb) · [Try it in Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/tokenizer.en.ipynb)

## What to learn first

| Stage | What you’ll build | How to check it |
| --- | --- | --- |
| [01 · Build a Transformer](01_transformer/README.en.md) | Text embeddings, attention, position encoding and a feed-forward network | Compare next-character predictions after `hel` and `hell` |
| [02 · Pretrain and generate text](02_pretraining_and_inference/README.en.md) | A training loop that saves and reloads a small GPT | Compare continuations of the same opening line before and after training |
| [03 · Mid-training and instruction tuning](03_midtraining_and_sft/README.en.md) | An arithmetic data mix, followed by examples of how to answer | Score the math and the answer format separately |
| [04 · Reinforcement learning](04_reinforcement_learning/README.en.md) | A grader that scores several answers to one question and gives the model a learning signal | Compare accuracy against more supervised training on the same held-out questions |

The four stages cover 28 topics. The first exercise is ready to try. The later chapters are experiment plans. Each core topic will include a worked example, annotated code, an animation and a controlled comparison.

## Get started

We recommend **Python 3.12**. The first exercise uses only the standard library and runs on a CPU. You can try it in Colab or clone the repository locally.

```bash
git clone https://github.com/moka11moka/NanoGPT-Muyan.git
cd NanoGPT-Muyan
python3.12 --version
```

Already have a local copy? Open the project folder. If you use Conda, run `python --version` in your active environment and check for `Python 3.12.x`.

Work through the notebook first. Once you can turn `hello world` into IDs and back without losing a character, move the vocabulary and both functions into [tokenizer.py](01_transformer/01_tokenizer_and_dataset/tokenizer.py) for the next lesson.

[Prepare the data](data/README.en.md) · [Planned visualizations](visualizations/README.en.md)
