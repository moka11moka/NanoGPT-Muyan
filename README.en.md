# NanoGPT-Muyan

[中文](README.md) · English

Build a small GPT from scratch. Train it to finish a story, teach it to follow instructions, then use a program to grade its answers and train it on the feedback.

## [Lesson 1 · Build a tokenizer with hello world](01_transformer/01_tokenizer_and_dataset/README.en.md)

Start with `hello`. It has five letters but needs only four distinct IDs. Both occurrences of `l` get ID 2.

![Characters in hello world, their IDs and the vocabulary](visualizations/tokenizer-preview.svg)

The entire corpus is one line, `hello world`. Give each new character an ID in order of first appearance and you get the eight entries above. The orange tile is a space. Lose it and the two words run together.

**[Watch the tokenizer animation](visualizations/tokenizer.html)**　Download `tokenizer.html`, open it in a browser and select English. Try adding a second space between the words.

**[Start coding in Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/tokenizer.en.ipynb)** · [Preview the notebook on GitHub](01_transformer/01_tokenizer_and_dataset/tokenizer.en.ipynb)

## How to work through a lesson

1. **Read the README** and work through the example by hand. Why do the 11 characters in `hello world` need only 8 distinct IDs?
2. **Write your code in the notebook**. The first lesson has five empty code cells. Split the text, build a vocabulary, encode, decode, then prepare training examples. Press `Shift + Enter` after each step and compare your output with the expected result.
3. **Move reusable code into a `.py` file**. Restart the kernel and run the notebook from the top. Put the vocabulary, `encode` and `decode` in the empty [tokenizer.py](01_transformer/01_tokenizer_and_dataset/tokenizer.py). Import the functions and check that both spaces in `hello  world` survive a round trip.

## What to learn first

| Stage | What you’ll build | How to check it |
| --- | --- | --- |
| [01 · Build a Transformer](01_transformer/README.en.md) | Text embeddings, attention, position encoding and a feed-forward network | Compare next-character predictions after `hel` and `hell` |
| [02 · Pretrain and generate text](02_pretraining_and_inference/README.en.md) | A training loop that saves and reloads a small GPT | Compare continuations of the same opening line before and after training |
| [03 · Mid-training and instruction tuning](03_midtraining_and_sft/README.en.md) | An arithmetic data mix, followed by examples of how to answer | Score the math and the answer format separately |
| [04 · Reinforcement learning](04_reinforcement_learning/README.en.md) | A grader that scores several answers to one question and gives the model a learning signal | Compare accuracy against more supervised training on the same held-out questions |

The four stages cover 28 topics. The first lesson and the following training lab are ready to run. The other lessons are planned experiments. Each core topic will include a worked example, annotated code, an animation and a controlled comparison.

## [Training monitor · Why did loss fall while the model missed one more question?](training/README.en.md)

At step 550, a two-layer GPT answered `02+02=` with `4`. At step 575, it answered `8`. Its average validation loss still fell. Run the addition experiment to compare checkpoints, find regressions and measure first-token latency and throughput.

From the repository root, start the dashboard in one terminal and train in another.

```bash
# Terminal 1
python -m training.dashboard --open

# Terminal 2
python -m pip install -r training/requirements.txt
python -m training.train --name demo --eval-every 25
```

## Run the notebook locally

We recommend **Python 3.12**. The first lesson uses only the standard library and runs on a CPU. If you use Colab, skip the local setup and save your code to your own project when you finish.

Clone the repository once. If you already have a copy, open the project directory.

```bash
git clone https://github.com/moka11moka/NanoGPT-Muyan.git
cd NanoGPT-Muyan
```

Start JupyterLab in your Python 3.12 environment. Skip the install command if JupyterLab is already installed.

```bash
python --version
python -m pip install jupyterlab
python -m jupyterlab 01_transformer/01_tokenizer_and_dataset/tokenizer.en.ipynb
```

In the first code cell, split `hello world` into words and then into characters. Print both results. What happened to the space?

[Prepare the data](data/README.en.md) · [Interactive demos](visualizations/README.en.md)

## Reading lists

Each lesson ends with **Further reading**. Start with a blog post that walks through an example. Once your code works, compare it with the official docs and source. The optional papers explain the underlying ideas. Each entry points to a specific section, figure or code excerpt and tells you what question it answers.

[Lesson 1 reading list · Karpathy’s blog, nanoGPT code and papers on BPE and GPT-2](01_transformer/01_tokenizer_and_dataset/README.en.md#further-reading)
