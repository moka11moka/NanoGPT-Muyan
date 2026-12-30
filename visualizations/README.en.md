# Interactive lessons

[中文](README.md) · [Project home](../README.en.md)

## Lesson 1 · From text to training examples

Follow the three red lines. Each `l` in `hello world` maps to ID 2. Should the model predict the same letter after every `l`?

![All three occurrences of l share ID 2. The space has ID 4.](tokenizer-preview.svg)

[Open the interactive lesson](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer-en) and select any letter in `hello world` to trace its ID.

To work offline, open [tokenizer.html](tokenizer.html) on GitHub and choose **Download raw file**. Open the saved file and choose **English**. It contains both parts.

Use the contents to jump to a passage. Each figure has its own controls. Step through it or play the animation as you read. Choose **Narrate** to listen, or read the accompanying text if your browser has no voice available.

### [01 · From characters to an 8K vocabulary](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer-en)

Enter `世界05` to see the IDs assigned by the class 8K tokenizer. Try a short text of your own. How does it handle spaces, Chinese characters and digits?

Compare what happens to `05` when you split digits individually. Follow the fixed BPE rules that turn the six bytes of `世界` into one token. When two rules apply, does their order matter? Try `abc`. Then select 4K, 8K and 16K to compare token counts on the same validation text and the number of embedding parameters.

[Train your own 8K tokenizer in the notebook](../01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.en.ipynb)

### [02 · Build a next-token dataset](https://moka11moka.github.io/NanoGPT-Muyan/#dataset-en)

Return to the character vocabulary. Predict what follows `hel` and `hell`. Switch to the 8K tokenizer and follow the sliding window. Why take five IDs but move only four positions? Change the stride to five and find the missing prediction.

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
