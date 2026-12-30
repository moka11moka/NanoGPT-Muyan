# 01 · From characters to an 8K vocabulary

[Lesson 1](../README.en.md) · [中文](README.md)

Give the 11 characters in `hello world` an ID each. Reuse IDs for repeated letters and eight are enough. Change the text to `hello 世界` and the lookup fails at `世`.

UTF-8 can represent both Chinese characters in six bytes. Add two digits and see how the tokenizer we trained on two books splits the text.

> `世界05` → `世界` · `0` · `5`
>
> Why does `世界` form one token while `05` takes two?

We want the model to predict one digit at a time in arithmetic problems. During pre-tokenization, we put a boundary between `0` and `5`. No merge can cross it.

Open the [interactive lesson](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer-en) and turn off **Separate each digit** in Figure 3. The boundary disappears in the top row, but `05` still takes two slots below. Joining two characters also requires a rule learned during training.

## Which pair merges first?

Open the [notebook](tokenizer.en.ipynb) or [write the code in Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.en.ipynb). Write a character tokenizer that preserves two consecutive spaces. Then work through byte-pair encoding (BPE) by hand on `hello`, `hello` and `help`. Both `he` and `el` occur three times. If you merge `he` first, how many `e + l` pairs remain? Apply the first two rules you learned to a new word, `helmet`.

Train an 8K tokenizer on two books. Trace the merges in the class tokenizer to see how the six bytes in `世界` become ID `4741`. Compare 4K, 8K and 16K vocabularies on the same validation paragraphs. Does doubling the vocabulary halve the token count?

<details>
<summary>Open the offline lesson, prepare the books and check your results</summary>

For offline use, open [tokenizer.html](../../../visualizations/tokenizer.html#tokenizer-en) on GitHub and choose **Download raw file**. Open the saved file and switch to **English**.

Run the notebook from this directory. Press **Shift + Enter** to run each cell. The character exercises use only the Python standard library. Move your vocabulary, `encode` and `decode` into [tokenizer.py](tokenizer.py). From pre-tokenization onward, you’ll need `tokenizers==0.22.2`. Run `%pip install tokenizers==0.22.2` in a new cell if needed. A CPU is enough.

The first training run downloads [Journey to the West](https://www.gutenberg.org/ebooks/23962) and [Alice’s Adventures in Wonderland](https://www.gutenberg.org/ebooks/11). For offline use, place [pg23962.txt](https://www.gutenberg.org/cache/epub/23962/pg23962.txt) and [pg11.txt](https://www.gutenberg.org/cache/epub/11/pg11.txt) in `outputs/books/` under your working directory. Check local copyright rules before using or distributing the texts.

After cleaning and deduplication, learn the merges on the training paragraphs alone. The class vocabulary has 6 special tokens, 256 byte values and 7,930 learned entries, for a total of 8,192. Reload your `outputs/tokenizer.json` and check that empty strings, double spaces, Chinese characters and emoji survive a round trip.

The ID above comes from the [bundled tokenizer.json](tokenizer.json). Compare the [class report](vocab_report.json) with your `outputs/vocab_report.json`. If IDs or counts differ, check the source checksums and training settings first.

</details>

Now you have a sequence of IDs. Where do the answers come from? [Build a next-token dataset in part 2](../02_next_token_dataset/README.en.md).

## Further reading

<details>
<summary>Worked examples, trainer settings, nanoGPT source and two optional papers</summary>

- **Blog**　[Karpathy · Character-Level Language Models](https://karpathy.github.io/2015/05/21/rnn-effectiveness/#character-level-language-models) — Look at the `hello` diagram. Why do both occurrences of `l` share an ID?
- **Tutorial**　[Hugging Face · Byte-Pair Encoding](https://huggingface.co/learn/llm-course/en/chapter6/5) — Count pairs in the `hug`, `pug` and `hugs` example. Why do `u` and `g` merge first?
- **Walkthrough**　[Hugging Face · Building a BPE tokenizer from scratch](https://huggingface.co/learn/llm-course/en/chapter6/8#building-a-bpe-tokenizer-from-scratch) — Locate the pre-tokenizer and decoder. What does each do?
- **Docs**　[Tokenizers · Pre-tokenizers](https://huggingface.co/docs/tokenizers/v0.22.2/en/api/pre-tokenizers) — Read `Digits`, `Sequence` and `ByteLevel`. How can we keep a leading zero without assigning an ID to every integer?
- **Docs**　[Tokenizers · BpeTrainer](https://huggingface.co/docs/tokenizers/v0.22.2/api/trainers) — Compare `vocab_size`, `min_frequency`, `initial_alphabet` and `special_tokens`. Which two groups use some of the budget up front?
- **Code**　[nanoGPT · prepare.py](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/data/shakespeare_char/prepare.py#L23-L35) — Compare `stoi` and `itos`. nanoGPT sorts the characters first. We assign IDs in order of first appearance, so the same letter can have different IDs in the two tables.

### Optional · From subwords to bytes

- **Paper**　[Sennrich et al. (2016) · Neural Machine Translation of Rare Words with Subword Units](https://aclanthology.org/P16-1162.pdf#page=3) — Read Section 3.2 on PDF page 3 and Algorithm 1 on page 4. Can we represent a new word by splitting it into pieces we already know?
- **Paper**　[Radford et al. (2019) · Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf#page=4) — Read Section 2.2 of the GPT-2 report. Our character tokenizer stops at uppercase `H`. Why does starting from all 256 byte values let GPT-2 handle it?

</details>
