# 02 · Build a next-token dataset

[Lesson 1](../README.en.md) · [中文](README.md)

The 8K tokenizer from part 1 gave us five IDs for `hello world`. Write them twice and shift the second row one place left to get four prediction tasks.

| Prefix | `he` | `hell` | `hello` | `hello wor` |
| --- | --- | --- | --- | --- |
| Current input `X` | 337 | 697 | 84 | 2881 |
| Target `Y` | 697 | 84 | 2881 | **997** |

GPT reads `X`. We compare its predictions with `Y` to compute the loss. In the last column, `ld` (997) follows `hello wor`.

In the [interactive lesson](https://moka11moka.github.io/NanoGPT-Muyan/#dataset-en), switch to the character version of `hello`. Why do `hel` and `hell` end in the same letter but have different targets? Try `hello world` in character mode and hide the ten targets. What follows the first `o`?

## Why do four predictions need five IDs?

Open the [notebook](dataset.en.ipynb) or [write the code in Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/dataset.en.ipynb). Write `make_example(ids)` to shift `hello` into input `hell` and target `ello`.

Switch back to the [8K vocabulary from part 1](../01_character_tokenizer/README.en.md). Re-encode `hello world` and `hello 世界！12+05=17` to get 5 and 14 tokens. Add one end-of-sequence marker (EOS) per text for 21 IDs and 20 predictions.

Take five IDs at a time and advance by four. Try a stride of five. Which prediction disappears? Switch back and batch the resulting five rows in pairs. How many rows are in the last batch?

<details>
<summary>Run this part on its own and check the windows, padding and first batch</summary>

For offline use, open [tokenizer.html](../../../visualizations/tokenizer.html#dataset-en) on GitHub and choose **Download raw file**. Open the saved file, switch to **English** and select **02 Next-token dataset**.

The character exercise uses only Python. The setup cell includes sample IDs. Loading the tokenizer and building batches requires `tokenizers==0.22.2` and PyTorch. If needed, run `%pip install tokenizers==0.22.2 torch` in a new cell, restart the kernel and run the cells in order. A CPU is enough.

Run the notebook from this directory to load the [bundled tokenizer.json](../01_character_tokenizer/tokenizer.json) without training. In Colab, upload the file to the working directory under the name `tokenizer.json`. To use your own tokenizer, change the local path to `../01_character_tokenizer/outputs/tokenizer.json` or upload your own file in Colab. Re-encode both texts whenever you switch tokenizers.

With the class tokenizer, the `Dataset` returns one row at a time and the `DataLoader` collects rows in pairs. In order, the input and target shapes are `[2, 4]`, `[2, 4]` and `[1, 4]`. In the first batch, the last target of row one and the first input of row two are both `ld` (ID 997).

All five rows are full. Try padding just the final three tokens, `1`, `7` and EOS. Pad inputs with PAD and targets with `-100` so the loss skips the padded positions. EOS still counts. Move your functions into [dataset.py](dataset.py).

</details>

[Next · Embeddings](../../README.en.md) will turn each input ID into a vector. In the character version of `hello`, both occurrences of `l` look up the same vector. How can the model tell their positions apart?

## Further reading

<details>
<summary>The hello diagram, nanoGPT slices and PyTorch batching</summary>

- **Blog**　[Karpathy · Character-Level Language Models](https://karpathy.github.io/2015/05/21/rnn-effectiveness/#character-level-language-models) — Start with the `hello` diagram. Both prefixes end in `l`. Why should the next character be `l` after `hel` but `o` after `hell`?
- **Code**　[nanoGPT · get_batch](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/train.py#L116-L125) — Look at the last two lines of the excerpt. The input `x` starts at `i` and the target `y` at `i+1`. Try it on `hello` to get `hell` and `ello`.
- **Docs**　[PyTorch · Automatic batching (default)](https://docs.pytorch.org/docs/2.8/data.html#automatic-batching-default) — Continue to Working with `collate_fn`. How do two `[4]` inputs become a `[2, 4]` batch?

</details>
