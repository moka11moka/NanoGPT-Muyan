# 01 · Build a Transformer

[Home](../README.en.md) · [中文](README.md)

In `hello`, the letter after `hel` is `l`. After `hell`, it’s `o`. Both prefixes end in `l`. What else does the model need to know to tell them apart?

| Order | Topic | Try it |
| --- | --- | --- |
| 01 | [Tokenization and training examples](01_tokenizer_and_dataset/README.en.md) · [Interactive lesson](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer-en) | Go from eight characters to an 8K vocabulary. Align `hell` with `ello`, then build a batch from two short texts. |
| 02 | Embeddings | Turn a batch of IDs into vectors. Using the character vocabulary, compare the two `l` vectors in `hello` before and after adding position embeddings. |
| 03 | Softmax and cross-entropy | How much does the loss fall when the probability of the correct answer rises from 0.1 to 0.9? |
| 04 | Self-attention | Use Q and K to compute a row of weights, then take a weighted sum of V. Try removing the scale factor. |
| 05 | Causal masking, MHA and GQA | Change a future token and check earlier predictions. Calculate the cache savings from sharing keys and values. |
| 06 | Rotary position embeddings (RoPE) | Shift both positions forward by two and compare the dot product of the rotated Q and K vectors. |
| 07 | Feed-forward networks | Plot ReLU, GELU and SiLU. Inspect how a SwiGLU gate changes each feature. |
| 08 | Residual connections | Take the shortcut idea from ResNet. Compare gradients across layers with `x + F(x)` and with `F(x)` alone. |
| 09 | Normalization | Compute LayerNorm and RMSNorm by hand. Try normalizing before and after the sublayer. |
| 10 | Assemble a GPT | Stack Transformer blocks and add an output head. Count the parameters saved by tying input and output weights. |

## Run a controlled comparison

Start with a small GPT-2-style model. Keep the tokenizer, data, training steps and test cases fixed. Swap one component at a time and record validation loss and next-token accuracy.

| Component | Starting point | Alternative |
| --- | --- | --- |
| Position | Learned absolute embeddings | RoPE |
| Attention | Multi-head attention (MHA) | Grouped-query attention (GQA) |
| Feed-forward network | GELU FFN | SwiGLU |
| Normalization | Pre-LayerNorm | Pre-RMSNorm |

[Next · Pretrain and generate text](../02_pretraining_and_inference/README.en.md)
