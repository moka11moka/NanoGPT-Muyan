# NanoGPT-Muyan

[中文](README.md) · English

Build a small GPT from scratch. Train it to finish stories and follow instructions, then write a program to grade its answers so it can learn from feedback.

**[Explore the course](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer-readme-en)** · [Interactive lesson](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer-en) · [Code in Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.en.ipynb) · [Preview the notebook](01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.en.ipynb)

## Course outline

The course covers 28 topics in four stages. Lesson 1 includes two notebooks, illustrated notes and an interactive demo. Later chapters outline the planned experiments.

| Lessons | Stage | Experiment |
| --- | --- | --- |
| 01–10 | [Build a Transformer](01_transformer/README.en.md) | Train a tokenizer, create training examples and assemble a GPT that predicts the next token. |
| 11–16 | [Pretraining and inference](02_pretraining_and_inference/README.en.md) | Compare how the model continues the same opening line before and after training. |
| 17–21 | [Mid-training and instruction tuning](03_midtraining_and_sft/README.en.md) | Ask for answers in digits only. Score arithmetic and formatting separately. |
| 22–28 | [Reinforcement learning](04_reinforcement_learning/README.en.md) | Grade several answers per question. Compare accuracy with continued supervised tuning. |

[Prepare the training data](data/README.en.md) · [Interactive demos](visualizations/README.en.md)

## [Lesson 1 · From text to training examples](01_transformer/01_tokenizer_and_dataset/README.en.md)

Give each character in `hello world` an ID. Reuse the ID for repeated characters and eight IDs are enough. Now replace `world` with `世界`. Which ID can you give the first Chinese character?

![Assign IDs in order of first appearance. All three occurrences of l get ID 2 and the space gets ID 4.](visualizations/tokenizer-preview.svg)

| Part | Try it | Start coding |
| --- | --- | --- |
| [01 · From characters to an 8K vocabulary](01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/README.en.md) | Train an 8K tokenizer on one Chinese and one English book. Can you recover `hello 世界` exactly? | [Notebook](01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.en.ipynb) · [Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.en.ipynb) |
| [02 · Build a next-token dataset](01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/README.en.md) | Line up `hell` with `ello`. Use the same shift to create targets for two short texts and build your first batch. | [Notebook](01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/dataset.en.ipynb) · [Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/dataset.en.ipynb) |

[Offline lesson](visualizations/README.en.md) · [Reading for part 1](01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/README.en.md#further-reading) · [Reading for part 2](01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/README.en.md#further-reading)

<details>
<summary>Run the notebooks locally (optional)</summary>

We recommend Python 3.12. A CPU is enough. The character exercises and the small BPE example use only the standard library. Training and loading the 8K vocabulary requires `tokenizers==0.22.2`. The batching exercise uses PyTorch. In Colab, skip the local setup.

Clone the repository once. If you already have a copy, go straight to the project directory.

```bash
git clone https://github.com/moka11moka/NanoGPT-Muyan.git
cd NanoGPT-Muyan
```

Install the dependencies for both parts and start JupyterLab from the project root.

```bash
python -m pip install jupyterlab tokenizers==0.22.2 torch
python -m jupyterlab 01_transformer/01_tokenizer_and_dataset
```

Open `01_character_tokenizer/tokenizer.en.ipynb` to train on [two public-domain books](data/README.en.md) from local files or a download. To start with part 2, open `02_next_token_dataset/dataset.en.ipynb` and load the bundled [tokenizer.json](01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.json).

</details>
