# Interactive demos

[中文](README.md) · [Project home](../README.en.md)

## [Lesson 1 · Turn hello world into IDs](tokenizer.html)

![Characters, IDs and the vocabulary](tokenizer-preview.svg)

Open [tokenizer.html](tokenizer.html) on GitHub and click **Download raw file**, or use the file in your local clone. Open it in a browser and select **English**. The animation works offline. **Narrate** uses a local voice when one is available. Captions are always visible.

1. Watch `hello`. The two occurrences of `l` share ID 2, so five letters need only four distinct IDs.
2. Try `world` at the bottom of the page. The vocabulary comes from the full line `hello world`, so `w` still gets ID 5.
3. Select **Dataset**. Use the arrow keys to reach the end of `hello` and see why the next character is a space.

[Back to the exercises](../01_transformer/01_tokenizer_and_dataset/README.en.md)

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
| KV cache | Generate one character at a time. | Which keys and values can the model reuse? Which ones must it compute? |
| GRPO | Give every answer to the same question an identical reward. | Can the group advantages still distinguish the answers? |
