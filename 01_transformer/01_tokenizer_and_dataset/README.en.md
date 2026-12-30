# Lesson 1 · From text to training examples

[Transformer topics](../README.en.md) · [中文](README.md)

`hello world` has eleven characters but only eight distinct IDs. Replace `world` with `世界` and the table falls short. In part 1 you’ll learn to encode new text. In part 2 you’ll use those IDs to give GPT a prediction task.

| Part | What you will build | Practice |
| --- | --- | --- |
| [01 · From characters to an 8K vocabulary](01_character_tokenizer/README.en.md) | Work through byte-pair encoding (BPE) by hand, then train an 8,192-entry vocabulary on two books. Can you recover `hello 世界！12+05=17` exactly? | [Demo](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer-en) · [Notebook](01_character_tokenizer/tokenizer.en.ipynb) · [Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.en.ipynb) |
| [02 · Build a next-token dataset](02_next_token_dataset/README.en.md) | Turn `hello` into input `hell` and target `ello`. Try two short texts. Do the inputs and targets in your first batch each have two rows and four columns? | [Demo](https://moka11moka.github.io/NanoGPT-Muyan/#dataset-en) · [Notebook](02_next_token_dataset/dataset.en.ipynb) · [Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/dataset.en.ipynb) |

The character exercises use only the Python standard library. To train the tokenizer, use `tokenizers==0.22.2` with [two public-domain books](../../data/README.en.md) from local files or a download. You can start with part 2 by loading the [bundled tokenizer.json](01_character_tokenizer/tokenizer.json) with the same library. Use PyTorch for batching. A CPU is enough for both parts.

Pause at each `l` in `hello`. Why do they have the same character ID but different prediction targets? For offline use, download [tokenizer.html](../../visualizations/tokenizer.html) and choose **English**.

[Reading for part 1](01_character_tokenizer/README.en.md#further-reading) · [Reading for part 2](02_next_token_dataset/README.en.md#further-reading) · [Learning path and self-checks](LEARNING_PATH.en.md)
