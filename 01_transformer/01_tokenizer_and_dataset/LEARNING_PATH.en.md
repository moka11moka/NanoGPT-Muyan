# Lesson 1 · Learning path and self-checks

[Lesson 1](README.en.md) · [中文](LEARNING_PATH.md)

After `hello wor`, should GPT predict `l` or both letters of `ld`? First choose the pieces, then turn them into prediction tasks.

## [01 · From characters to an 8K vocabulary](01_character_tokenizer/tokenizer.en.ipynb)

**Will eight entries do?** Add a second space to `hello world`. Eleven positions become twelve, but eight IDs still suffice. Try `hello 世界`. The lookup fails at `世`. UTF-8 preserves both Chinese characters in six bytes.

**Where can we merge?** To predict the digits of `05` separately in `hello 世界！12+05=17`, where should pre-tokenization put a boundary?

**Which pair comes first?** Work through byte-pair encoding (BPE) on `hello`, `hello` and `help`. Both `he` and `el` occur three times. Break the tie as in the exercise. Record the merge order and apply it to a new word. Can you recover the original?

**Move on to two books.** Use `tokenizers==0.22.2` to learn merges from the [training paragraphs of Journey to the West and Alice’s Adventures in Wonderland](../../data/README.en.md). The 8,192 entries include six special tokens, 256 byte values and 7,930 entries learned through merges. Load the [class tokenizer](01_character_tokenizer/tokenizer.json) and try `hello world` again. All eleven characters survive the round trip through five tokens.

The [class report](01_character_tokenizer/vocab_report.json) compares the same validation text across three vocabularies.

| Vocabulary | 4K | 8K | 16K |
| --- | ---: | ---: | ---: |
| Tokens | 66,773 | 59,272 | 53,747 |

How many tokens do you save from 8K to 16K? At a fixed vector width, how much larger is the embedding table?

## [02 · Build a next-token dataset](02_next_token_dataset/dataset.en.ipynb)

**Where are the targets?** [Figure 1](https://moka11moka.github.io/NanoGPT-Muyan/#dataset-en) uses the five IDs for `hello world`. Shifting by one gives four predictions. The last target is `ld` (997).

**Check by hand.** Try **Chars · hello**. The notebook starts here too. Input `hell` and target `ello` pair the two `l`s with `l` and `o`. With `hello world`, eleven characters give ten predictions.

**What should the last token predict?** Encode `hello world` and `hello 世界！12+05=17` again with the class 8K tokenizer. Append one EOS to each. The texts contain five and fourteen tokens respectively. With two end markers, that gives 21 IDs and 20 predictions. To make `T = 4` predictions per row, take `T + 1 = 5` IDs and advance by four. Check that the last target of row one equals the first input of row two.

**Give the model two rows at a time.** Have a PyTorch `Dataset` return one row and a `DataLoader` collect `B = 2` rows. The inputs and targets in your first batch both have shape `[2, 4]`. Separately, try padding just the final three IDs. Fill missing inputs with PAD and missing targets with `-100` so the loss ignores only those positions. EOS still counts as a target.

**Figure 6 · Training and generation.** Raise the probability of `ld`. What happens to the loss? During generation there is no `Y`. If GPT picks 997, what prefix will it read next?

[Next · Embeddings](../README.en.md) turns inputs of shape `[B, T]` into vectors of shape `[B, T, D]`. In the original character example, both occurrences of `l` look up the vector at ID 2. How can the model tell their positions apart?
