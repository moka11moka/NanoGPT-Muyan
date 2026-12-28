# Planned interactive demos

[中文](README.md) · [Project home](../README.en.md)

The first demos will use `hello world`. Select the two occurrences of `l` in `hello` and find the first layer where their representations differ.

These ten demos are planned. Each will identify which numbers come from a worked example and which come from a training run.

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
