# Lesson 1 · Tokenization and training examples

[Home](../../README.en.md) · [Build a Transformer](../README.en.md) · [中文](README.md)

We want the model to read `37|` and write `37`. First, turn that example into numbers the model can use. All you need is the **Python 3.12** standard library.

## 1. Turn characters into IDs

Open [tokenizer.py](tokenizer.py) and write `encode(text)`. It takes a string and returns a list of integers.

Use `0123456789|` as your vocabulary. Each character is one token. Number them starting at zero. The separator comes last, so its ID is 10.

```text
37|37  →  [3, 7, 10, 3, 7]
07|07  →  [0, 7, 10, 0, 7]
```

Try both examples. The second one checks that the leading zero survives.

Run your file from the root of the repository. If a Python 3.12 virtual environment is active, you can use `python` in place of `python3.12`.

```bash
python3.12 01_transformer/01_tokenizer_and_dataset/tokenizer.py
```

<details>
<summary>2. Turn the IDs back into text</summary>

Write `decode(ids)`. Check that `decode(encode(text)) == text` for `37|37`, `07|07`, a single separator and an empty string.

Try a character outside the vocabulary and an ID of `-1`. Which character would Python select with a negative index? How could you alert the caller to invalid input?

</details>

<details>
<summary>3. Shift the targets by one position</summary>

At each position, the model predicts the next character. One example, `37|37`, gives us four predictions.

| What the model has read | Next character |
| --- | --- |
| `3` | `7` |
| `37` | `\|` |
| `37\|` | `3` |
| `37\|3` | `7` |

Write two equal-length lists of IDs, one for the inputs and one for the targets. Repeat for `73|73`. Which two predictions actually test copying?

</details>

<details>
<summary>4. Set aside 20 new examples for testing</summary>

Choose two distinct digits from 0 to 9 and repeat the pair on both sides of the separator, as in `07|07`. There are 90 ordered pairs.

Reserve the 20 pairs whose digits differ by 4 or 6 for testing. Train on the other 70. Check that both `37|37` and `73|73` are in the test set.

Once you’ve built the model, give it only the prefix up to and including the separator. Count a success only when it generates both digits correctly on its own.

</details>

**Optional**　Compare the character and UTF-8 byte counts of a Chinese character, an English letter and an emoji. When BPE merges frequent pairs into a single token, what happens to vocabulary size and sequence length?

[Next topic · Embeddings](../README.en.md)
