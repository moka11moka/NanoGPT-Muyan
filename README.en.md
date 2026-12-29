# NanoGPT-Muyan

[中文](README.md) · English

Build a small GPT from scratch. Train it to finish stories and follow instructions, then write a program to grade its answers so it can learn from feedback.

**[Start lesson 1](01_transformer/01_tokenizer_and_dataset/README.en.md)** · [Code in Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/tokenizer.en.ipynb) · [Preview the notebook](01_transformer/01_tokenizer_and_dataset/tokenizer.en.ipynb)

## Course outline

The course covers 28 topics in four stages. Lesson 1 includes a walkthrough, an animation and coding exercises. Later chapters outline the planned experiments.

| Lessons | Stage | Experiment |
| --- | --- | --- |
| 01–10 | [Build a Transformer](01_transformer/README.en.md) | Train a small GPT to predict the next character after `hel` and `hell`. |
| 11–16 | [Pretraining and inference](02_pretraining_and_inference/README.en.md) | Compare how the model continues the same opening line before and after training. |
| 17–21 | [Mid-training and instruction tuning](03_midtraining_and_sft/README.en.md) | Ask for answers in digits only. Score arithmetic and formatting separately. |
| 22–28 | [Reinforcement learning](04_reinforcement_learning/README.en.md) | Grade several answers per question. Compare accuracy with continued supervised tuning. |

[Prepare the training data](data/README.en.md) · [Interactive demos](visualizations/README.en.md)

## Lesson 1 · Build a tokenizer

Why do the 11 characters in `hello world` need only 8 distinct IDs?

![Assign IDs in order of first appearance. All three occurrences of l get ID 2 and the space gets ID 4.](visualizations/tokenizer-preview.svg)

1. Download the [tokenizer demo](visualizations/tokenizer.html), open it in a browser and select English. Add a second space between the words. How does the sequence of IDs change?
2. Use the five notebook cells to split the text, build a vocabulary, encode, decode and prepare training examples. Press `Shift + Enter` to check each cell.
3. Move the vocabulary, `encode` and `decode` into [tokenizer.py](01_transformer/01_tokenizer_and_dataset/tokenizer.py). Import the functions and check that both spaces in `hello  world` survive encoding and decoding.

[Further reading](01_transformer/01_tokenizer_and_dataset/README.en.md#further-reading) includes Karpathy’s illustrated example, the nanoGPT source and selected sections of the BPE paper and GPT-2 report.

<details>
<summary>Run the notebook locally (optional)</summary>

We recommend Python 3.12. Lesson 1 uses only the standard library and runs on a CPU. If you use Colab, skip the local setup.

Clone the repository once. If you already have a copy, go straight to the project directory.

```bash
git clone https://github.com/moka11moka/NanoGPT-Muyan.git
cd NanoGPT-Muyan
```

Start JupyterLab from the project root. Skip the first line if JupyterLab is already installed.

```bash
python -m pip install jupyterlab
python -m jupyterlab 01_transformer/01_tokenizer_and_dataset/tokenizer.en.ipynb
```

</details>
