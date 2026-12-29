# Interactive demos

[中文](README.md) · [Project home](../README.en.md)

## Lesson 1 · One animation, two exercises

![Characters, IDs and the vocabulary](tokenizer-preview.svg)

Open [tokenizer.html](tokenizer.html) on GitHub and choose **Download raw file**, or use the local copy. Double-click the file and choose **English**. Both parts work offline. **Narrate** uses a local voice when available. You can always read the captions.

| Part | Try this | Practice |
| --- | --- | --- |
| [01 · From characters to an 8K vocabulary](tokenizer.html#tokenizer-en) | Split `05` into digits. Swap the two BPE rules for `abc`. In **Train 8K**, follow the five merges that turn six bytes into ID `4741` for `世界`. | [Notebook](../01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.en.ipynb) |
| [02 · Build a next-token dataset](tokenizer.html#dataset-en) | Hide the targets and predict what follows `hel` and `hell`. In **Batches**, change the stride from 4 to 5. Which prediction disappears? | [Notebook](../01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/dataset.en.ipynb) |

Use the arrow keys to step and the space bar to play or pause. [Back to Lesson 1](../01_transformer/01_tokenizer_and_dataset/README.en.md)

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
