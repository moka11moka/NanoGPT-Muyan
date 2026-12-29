# Lesson 1 · Learning path and self-checks

[Lesson 1](README.en.md) · [中文](LEARNING_PATH.md)

The same `hello world` takes eleven tokens at the start and just five later on. How can we save six tokens without losing a single character? Follow both exercises to see exactly what the model gets as inputs and targets.

## [01 · From characters to an 8K vocabulary](01_character_tokenizer/tokenizer.en.ipynb)

**Find an ID for an unseen character.** Add a second space to `hello world`. The sequence grows from eleven to twelve positions, but the vocabulary still has eight entries. Replace `world` with `世界` and the lookup fails at `世`. UTF-8 lets you recover both Chinese characters, at a cost of six bytes.

**Which pieces can merge?** Try `hello 世界！12+05=17`. If you merge `05` into a single token, can you still ask the model to predict each digit separately? Use pre-tokenization to set boundaries around individual digits. Then work through byte-pair encoding (BPE) on `hello`, `hello` and `help`. Both `he` and `el` occur three times in the first round. Break the tie as shown in the exercise and record the order of the merges. Apply the learned rules in that order to a new word. Can you decode the result back to the original?

**Move on to two books.** Use `tokenizers==0.22.2` to learn merges from the [training paragraphs of Journey to the West and Alice’s Adventures in Wonderland](../../data/README.en.md). The 8,192 entries include six special tokens, 256 byte values and 7,930 entries learned through merges. Load the [class tokenizer](01_character_tokenizer/tokenizer.json) and try `hello world` again. All eleven characters survive the round trip through five tokens.

In the [class report](01_character_tokenizer/vocab_report.json), the 4K, 8K and 16K vocabularies split the same validation text into **66,773, 59,272 and 53,747** tokens respectively. How many tokens do you save by moving from 8K to 16K? With the same vector width, how does the size of the embedding table change?

## [02 · Build a next-token dataset](02_next_token_dataset/dataset.en.ipynb)

**The next position holds the answer.** Use the character vocabulary to shift `hello` by one position. The input is `hell` and the target is `ello`. The first `l` predicts `l`, the second predicts `o`. Repeat with `hello world` to get ten input-target pairs from eleven characters.

**What should the last token predict?** Encode `hello world` and `hello 世界！12+05=17` again with the class 8K tokenizer. Append one EOS to each. The texts contain five and fourteen tokens respectively. With two end markers, that gives 21 IDs and 20 predictions. To make `T = 4` predictions per row, take `T + 1 = 5` IDs and advance by four. Check that the last target of row one equals the first input of row two.

**Give the model two rows at a time.** Have a PyTorch `Dataset` return one row and a `DataLoader` collect `B = 2` rows. The inputs and targets in your first batch both have shape `[2, 4]`. Separately, try padding just the final three IDs. Fill missing inputs with PAD and missing targets with `-100` so the loss ignores only those positions. EOS still counts as a target.

[Next · Embeddings](../README.en.md) turns inputs of shape `[B, T]` into vectors of shape `[B, T, D]`. In the original character example, both occurrences of `l` look up the vector at ID 2. How can the model tell their positions apart?
