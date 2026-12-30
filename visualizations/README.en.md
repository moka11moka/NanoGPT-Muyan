# Interactive lessons

[中文](README.md) · [Project home](../README.en.md)

## Lesson 1 · From text to training examples

Cover the last two letters of `hello world`. Can a small GPT finish `hello wor` in one step?

![All three occurrences of l share ID 2. The space has ID 4.](tokenizer-preview.svg)

[Open the interactive lesson](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer-en) and select an `l`. Follow the three red lines. Why do all three positions share ID 2?

For offline reading, open [tokenizer.html](tokenizer.html) on GitHub and choose **Download raw file**. Open the file and select **English**.

Use the contents to jump between figures. Step through an animation, play it or choose **Narrate**. If speech is unavailable, read the text beside the figure.

### [01 · From characters to an 8K vocabulary](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer-en)

Try `世界05` and your own text in the 8K tokenizer. How many slots do spaces, Chinese characters and digits take?

Toggle digit splitting for `05`. Follow the BPE merges from six bytes to one token for `世界`, then test two merge orders on `abc`. Compare validation token counts and embedding parameters for 4K, 8K and 16K vocabularies.

Finish with `hello world`. The classroom 8K tokenizer gives you five IDs.

[Train your own 8K tokenizer in the notebook](../01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.en.ipynb)

### [02 · Build a next-token dataset](https://moka11moka.github.io/NanoGPT-Muyan/#dataset-en)

Figure 1 uses those same five IDs. Shift them one place to find four predictions. For a hand calculation, choose **Chars · hello** and compare what follows `hel` and `hell`.

Why take five IDs but advance by four? Set the stride to five and find the missed prediction. In Figure 6, switch between **Training** and **Generation**. Which one needs a target? Next, embeddings turn input IDs into vectors.

[Build a batch in the notebook](../01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/dataset.en.ipynb) · [Back to lesson 1](../01_transformer/01_tokenizer_and_dataset/README.en.md)

## Ten planned experiments

| Topic | Try this | What to watch |
| --- | --- | --- |
| Embedding | Replace the second `l` in `hello` with `o`. | Which row does the model look up? How does the vector change? |
| Attention | Turn off the causal mask during training. | Can the model see the answer ahead of time? Where does the attention go? |
| RoPE | Shift both Q and K forward by two positions. | Both vectors rotate. Does their dot product change? |
| FFN | Switch activation functions. | Which values survive in the wider layer? How does the output change after projection? |
| Residual connections | Toggle the skip connection. | Which layer's gradient changes the most? |
| RMSNorm | Multiply the input by 10. | Does the output grow tenfold too? |
| Backpropagation | Step backward from the loss. | How do gradients from two paths add up? |
| AdamW | Start SGD and AdamW at the same point. | How far and in which direction does each step move the parameters? |
| KV cache | Generate one token at a time. | Which keys and values can the model reuse? Which ones must it compute? |
| GRPO | Give every answer to the same question an identical reward. | Can the group advantages still distinguish the answers? |
