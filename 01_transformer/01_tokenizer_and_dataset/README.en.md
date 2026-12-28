# Lesson 1 · Build a tokenizer with hello world

[Home](../../README.en.md) · [Build a Transformer](../README.en.md) · [中文](README.md)

**[Start coding in Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/tokenizer.en.ipynb)** · [Preview the notebook on GitHub](tokenizer.en.ipynb)

**[Watch the animation](../../visualizations/tokenizer.html)**. Download the HTML file, open it in a browser and select English. Pause at the second `l` in the vocabulary step. Which entry do the two letters point to?

We wrote one line, `hello world`. We build the vocabulary from that line and use it to make the only example in our dataset. There is no external corpus or vocabulary to download.

Each of the five steps in the animation matches one empty code cell in the notebook. Press `Shift + Enter` to run each cell and check your work.

## 1. Split the text

How many tokens are in `hello world`? It depends on how you split it.

| Method | Pieces | Count |
| --- | --- | --- |
| Split into words and drop the space | `hello`, `world` | 2 |
| Split into characters and keep the space | `h`, `e`, `l`, `l`, `o`, `␠`, `w`, `o`, `r`, `l`, `d` | 11 |

Each piece is a **token**. For this lesson, use one character per token. The symbol `␠` marks an ordinary space in the table. Use the space bar in your code.

## 2. Build a vocabulary

Read `hello world` from left to right. Assign an ID starting at zero each time you see a new character. When you reach the second `l`, reuse the first one’s ID.

| Character | h | e | l | o | space | w | r | d |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ID | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |

This table is your **vocabulary**. Write a program that builds it from the text as a dictionary named `stoi`. Why do 11 characters need only 8 IDs?

## 3. Encode

Write `encode(text)` to look up each character’s ID in order. Use the vocabulary from the previous step for all three examples.

```text
hello        → [0, 1, 2, 2, 3]
world        → [5, 3, 6, 2, 7]
hello world  → [0, 1, 2, 2, 3, 4, 5, 3, 6, 2, 7]
```

If the first ID in `world` is 0, check whether you’re rebuilding the vocabulary every time you encode a string.

## 4. Decode

Write `decode(ids)` to turn the IDs back into text. Try `hello  world` (two spaces), `lol` and the empty string. Check that `decode(encode(text)) == text` holds for all three.

## 5. Prepare training examples for next-character prediction

Use `hello` as one training example. After `hel`, the next character is `l`. After `hell`, it’s `o`.

| Position | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| Input character | h | e | l | l |
| Target character | e | l | l | o |

Each target is the next character in the original text. Turn both rows into IDs, then repeat with `hello world`. Each row should now have 10 IDs.

Why one fewer? There is no character after the final `d`. The full line gives us **one example with ten prediction positions**. The targets are taken directly from the text. We haven’t trained a model yet.

## After the exercises · Move your code into tokenizer.py

Restart the kernel and run the notebook from the top. Put the vocabulary, `encode` and `decode` in the empty [tokenizer.py](tokenizer.py) next to the notebook. Keep your calculations and printed results in the notebook. Import both functions from the file and repeat the two-space test. You’ll use them again in the embeddings lesson.

We recommend Python 3.12. The exercises use only the standard library, so you can also work directly in the `.py` file.

**Optional**　Try the Chinese greeting `你好，世界`. Split it into characters, then UTF-8 bytes. What happens to the token count when BPE merges frequent adjacent pieces?

[Next topic · Embeddings](../README.en.md)
