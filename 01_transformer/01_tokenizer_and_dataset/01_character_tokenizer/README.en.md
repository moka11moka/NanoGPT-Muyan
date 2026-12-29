# 01 · From characters to an 8K vocabulary

[Lesson 1](../README.en.md) · [中文](README.md)

**[Code in Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.en.ipynb)** · [Notebook](tokenizer.en.ipynb) · [Animation · 01](../../../visualizations/tokenizer.html#tokenizer-en)

Start with a tokenizer that can recover every space. Replace `world` with `世界`, find the point of failure, then train an **8,192-entry vocabulary** that handles both.

## Does the same letter need two IDs?

`hello world` has 11 characters. Why do we need only 8 IDs? Try these four steps in the notebook. Press **Shift + Enter** after each cell.

**1. Split the text.** Splitting on whitespace gives two words but drops the space. Each unit passed to the model is called a **token**. Start with one token per character. The space counts too. The table uses `␠` to show it.

**2. Build the vocabulary.** Read left to right. Give each new character the next ID, starting at 0. Save the mapping in `stoi`. Pause at the second `l` in the animation and check which entry lights up.

| Character | h | e | l | o | ␠ | w | r | d |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ID | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |

**3. Encode.** Write `encode(text)`. Keep the same table for all three inputs. If `world` starts with 0, check whether you rebuilt the vocabulary.

```text
hello        → [0, 1, 2, 2, 3]
world        → [5, 3, 6, 2, 7]
hello world  → [0, 1, 2, 2, 3, 4, 5, 3, 6, 2, 7]
```

**4. Decode.** Write `decode(ids)`. Try `hello  world` with two spaces, `lol` and the empty string. Each should pass `decode(encode(text)) == text`.

Move the table and both functions into [tokenizer.py](tokenizer.py). Import them and try again. Now change the input to `hello 世界`.

## What if the table has no entry for 世?

Lookup stops at `世`. Inventing an ID would leave us without a trained embedding row for it. How does a computer already store unfamiliar text? As bytes.

```python
data = "世界".encode("utf-8")
print(list(data))              # [228, 184, 150, 231, 149, 140]
assert data.decode("utf-8") == "世界"
```

Including **all 256 byte values** lets us represent unseen characters. These numbers are byte values. The trainer assigns their IDs. Two characters now take six positions. Could `世界` take just one if the two characters often occur together?

**Decide where merges are allowed.** Look at `hello 世界！12+05=17`. We want to allow a merge inside `世界` and still read `05` digit by digit for arithmetic. This is the job of **pre-tokenization**. Install the dependency with `%pip install tokenizers==0.22.2` in the notebook. First isolate digits with `Digits(individual_digits=True)`, then apply `ByteLevel(add_prefix_space=False)`. Mapping offsets back to the input gives these pieces.

```text
['hello', ' 世界', '！', '1', '2', '+', '0', '5', '=', '1', '7']
```

The space before `世界` survives. BPE merges within each piece, so it cannot join the two digits. Remove `Digits` and try again. Now `05` occupies one piece. Whether it becomes a single token depends on what the trainer learns.

## How does BPE choose a pair?

Take three pieces, `hello`, `hello` and `help`. Each letter here takes one byte, so we can count by hand. Count both occurrences of `hello`. Never pair the last letter of one piece with the first of another.

| Current pieces | Most frequent neighbors | Result |
| --- | --- | --- |
| `h e l l o` × 2, `h e l p` | `h + e` and `e + l` occur 3 times each | Our exercise breaks ties by first appearance. Pick `h + e` to form `he`. |
| `he l l o` × 2, `he l p` | `he + l` occurs 3 times | The old pair `e + l` has disappeared. Form `hel`. |
| `hel l o` × 2, `hel p` | `hel + l` and `l + o` occur twice each | Pause here. Which one would you pick under the same rule? |

This is **byte-pair encoding (BPE)** training. Count neighbors, pick the most frequent pair, replace non-overlapping matches from left to right and recount. Check `aaaa`. There are three adjacent pairs but only two replacements in one pass.

**Do we recount when encoding new words?** Apply just the first two rules to `helmet`. It becomes `he l m e t` and then `hel m e t`. Keep the order too. Suppose `ab` and `bc` are both available. Merging `bc` first in `abc` gives `a bc`. Merging `ab` first gives `ab c`. Try the counting and replacement code in the notebook, then reverse the rules.

## From three short words to an 8K vocabulary

One merge gives one new entry. If we keep merging, how large should we let the table grow? Try 8K first, then check the cost of halving and doubling that budget on the same text.

**Where do the 8K slots go?** Here K means 1,024. Reserve six slots for special tokens and 256 for the byte alphabet. That leaves at most `8,192 − 6 − 256 = 7,930` merges.

| ID | Token | Purpose |
| --- | --- | --- |
| 0 | `<\|endoftext\|>` | EOS, appended manually after each document in the next exercise |
| 1 | `<\|pad\|>` | PAD, used to fill short examples |
| 2, 3 | `<\|im_start\|>`, `<\|im_end\|>` | Reserved for message boundaries |
| 4, 5 | `<think>`, `</think>` | Reserved for reasoning spans |

Registering a token assigns its ID. Our encoder does not append EOS automatically. `vocab_size` is a ceiling. With `min_frequency=2` a pair must occur at least twice to qualify. Three short words would run out of eligible pairs almost immediately.

**What can we train on?** Use Project Gutenberg’s [Journey to the West](https://www.gutenberg.org/ebooks/23962) and [Alice’s Adventures in Wonderland](https://www.gutenberg.org/ebooks/11). The first run downloads two UTF-8 files. To work offline, put [pg23962.txt](https://www.gutenberg.org/cache/epub/23962/pg23962.txt) and [pg11.txt](https://www.gutenberg.org/cache/epub/11/pg11.txt) under `outputs/books/` in the working directory. Check local copyright requirements before using or redistributing the texts.

**Set aside unseen paragraphs first.** Remove the file wrappers and split on blank lines. Join hard-wrapped Chinese lines directly and English lines with a space. Drop paragraphs under 40 characters and keep one copy of each exact match. Compute the SHA-256 of each UTF-8 paragraph as an integer. Remainder zero modulo ten means validation, everything else means training. A paragraph always lands on the same side.

Why now? Learning merges from the validation paragraphs would bias our measurement on unseen text. The classroom run has **3,087 training paragraphs and 281 Chinese plus 73 English validation paragraphs**. Paragraphs from the same book can still be similar. This measures compression on these two books.

**Check the result.** In the notebook, `fit(8192)` uses `BpeTrainer` on the training paragraphs. Save the entire tokenizer and reload it from `outputs/tokenizer.json`. The classroom run reached 7,930 merges. Double spaces, empty strings, Chinese and emoji all round-trip. Decode the four bytes of `🌍` together. Decoding one at a time gives replacement characters.

| Input | Classroom split | IDs |
| --- | --- | --- |
| `hello world` | `he · ll · o · ␠wor · ld` | `337, 697, 84, 2881, 997` |
| `hello 世界！12+05=17` | `he · ll · o · ␠ · 世界 · ！ · 1 · 2 · + · 0 · 5 · = · 1 · 7` | `337, 697, 84, 226, 4741, 579, 22, 23, 16, 21, 26, 34, 22, 28` |

**Where did the ID for 世界 come from?** The six numbers `[228, 184, 150, 231, 149, 140]` were UTF-8 byte values. The trainer maps those bytes to its own six IDs. Follow only the rules that apply to this piece as the six positions collapse to one.

| Classroom rule number | Pair merged | Remaining IDs |
| --- | --- | --- |
| Before merging | Look up each byte | `166, 122, 250, 169, 249, 240` |
| 4 | `166 + 122` | `265, 250, 169, 249, 240` |
| 149 | `169 + 249` | `265, 250, 410, 240` |
| 839 | `265 + 250` | `1100, 410, 240` |
| 840 | `410 + 240` | `1100, 1101` |
| 4,480 | `1100 + 1101` | `4741` |

Only the last step joins 世 and 界. The first 262 slots were allocated before merging. Rule numbers start at one, IDs at zero. Rule 4,480 thus adds ID `262 + 4,480 − 1 = 4,741` in this tokenizer.

**Why stop at 8K when we could merge more?** Keep the corpus, split, pre-tokenization and minimum frequency fixed. Change only the vocabulary limit. Count tokens on the same validation paragraphs without adding EOS. Here are the [recorded measurements](vocab_report.json).

| Vocabulary | Chinese tokens | English tokens | Total | Parameters in one 256-wide embedding |
| --- | ---: | ---: | ---: | ---: |
| 4,096 | 60,217 | 6,556 | 66,773 | 1,048,576 |
| **8,192** | **53,620** | **5,652** | **59,272** | **2,097,152** |
| 16,384 | 48,763 | 4,984 | 53,747 | 4,194,304 |

Moving from 4K to 8K saves **7,501** tokens. Doubling again saves **5,525** and adds 2,097,152 embedding parameters. Tying the output and input weights stores one copy of the table. The output still scores every vocabulary entry at each position.

**We use 8K as a starting point.** These two books skew heavily toward Chinese. Before pretraining, repeat the comparison on the intended mix of Chinese, English, code and math. To evaluate an existing tokenizer, disable automatic special tokens and compare length, round trips and model cost on the same text. Equal vocabulary sizes do not guarantee matching IDs. Reusing trained model weights requires the matching tokenizer and special IDs.

In [02 · Next-token dataset](../02_next_token_dataset/README.en.md), use the character version of `hello` to see where targets come from. Then batch both ID sequences above. Use the [classroom tokenizer](tokenizer.json) or your own `outputs/tokenizer.json`. Re-encode both documents if you switch tokenizers.

## Further reading

- **Blog**　[Karpathy · Character-Level Language Models](https://karpathy.github.io/2015/05/21/rnn-effectiveness/#character-level-language-models) — Look at the `hello` diagram. Why do both occurrences of `l` share an ID?
- **Tutorial**　[Hugging Face · Byte-Pair Encoding](https://huggingface.co/learn/llm-course/en/chapter6/5) — Count pairs in the `hug`, `pug` and `hugs` example. Why do `u` and `g` merge first?
- **Walkthrough**　[Hugging Face · Building a BPE tokenizer from scratch](https://huggingface.co/learn/llm-course/en/chapter6/8#building-a-bpe-tokenizer-from-scratch) — Locate the pre-tokenizer and decoder. What does each do?
- **Docs**　[Tokenizers · Pre-tokenizers](https://huggingface.co/docs/tokenizers/v0.22.2/en/api/pre-tokenizers) — Read `Digits`, `Sequence` and `ByteLevel`. How can we keep a leading zero without assigning an ID to every integer?
- **Docs**　[Tokenizers · BpeTrainer](https://huggingface.co/docs/tokenizers/v0.22.2/api/trainers) — Compare `vocab_size`, `min_frequency`, `initial_alphabet` and `special_tokens`. Which two groups use some of the budget up front?
- **Code**　[nanoGPT · prepare.py](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/data/shakespeare_char/prepare.py#L23-L35) — Compare `stoi` and `itos`. nanoGPT sorts the characters first. We assign IDs in order of first appearance, so the same letter can have different IDs in the two tables.

### Optional · From subwords to bytes

- **Paper**　[Sennrich et al. (2016) · Neural Machine Translation of Rare Words with Subword Units](https://aclanthology.org/P16-1162.pdf#page=3) — Read Section 3.2 on PDF page 3 and Algorithm 1 on page 4. Can we represent a new word by splitting it into pieces we already know?
- **Paper**　[Radford et al. (2019) · Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf#page=4) — Read Section 2.2 of the GPT-2 report. Our character tokenizer stops at uppercase `H`. Why does starting from all 256 byte values let GPT-2 handle it?
