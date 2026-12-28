# Lesson 1 · Build a tokenizer with hello world

[Home](../../README.en.md) · [Build a Transformer](../README.en.md) · [中文](README.md)

**[Open the notebook](tokenizer.en.ipynb)** · [Try it in Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/tokenizer.en.ipynb) · [Save your work in tokenizer.py](tokenizer.py)

How many tokens are in `hello world`? It depends on how you split it.

| Method | Pieces | Count |
| --- | --- | --- |
| Split into words and drop the space | `hello`, `world` | 2 |
| Split into characters and keep the space | `h`, `e`, `l`, `l`, `o`, `␠`, `w`, `o`, `r`, `l`, `d` | 11 |

Each piece is a **token**. For this lesson, use one character per token. The symbol `␠` marks an ordinary space in the table. Use the space bar in your code.

## 1. Build a lookup table

Read `hello world` from left to right. Assign an ID starting at zero each time you see a new character. When you reach the second `l`, reuse the first one’s ID.

| Character | h | e | l | o | space | w | r | d |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ID | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |

This table is your **vocabulary**. Write a program that builds it from the text as a dictionary named `stoi`. Why do 11 characters need only 8 IDs?

## 2. Encode and decode with the same vocabulary

Write `encode(text)` to look up each character’s ID in order. Then write `decode(ids)` to turn the IDs back into text.

```text
hello        → [0, 1, 2, 2, 3]
world        → [5, 3, 6, 2, 7]
hello world  → [0, 1, 2, 2, 3, 4, 5, 3, 6, 2, 7]
```

In this vocabulary, `w` is always 5. Put two spaces between the words and check that both survive decoding.

## 3. Predict the next character

Use `hello` as one training example. After `hel`, the next character is `l`. After `hell`, it’s `o`.

| Position | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| Input character | h | e | l | l |
| Target character | e | l | l | o |

Each target is the next character in the original text. Turn both rows into IDs, then repeat with `hello world`.

## 4. Move the reusable parts into a Python file

Finish the exercises in the notebook, restart the kernel and run it from the top. Move the vocabulary, `encode` and `decode` into [tokenizer.py](tokenizer.py) so you can import them in the embeddings lesson. Keep your experiments and their output in the notebook.

We recommend Python 3.12. The exercises use only the standard library, so you can also work directly in the `.py` file. Both files leave the implementation to you.

**Optional**　Try the Chinese greeting `你好，世界`. Split it into characters, then UTF-8 bytes. What happens to the token count when BPE merges frequent adjacent pieces?

[Next topic · Embeddings](../README.en.md)
