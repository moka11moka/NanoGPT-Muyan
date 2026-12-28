# 02 · Pretrain and generate text

[Home](../README.en.md) · [Previous · Build a Transformer](../01_transformer/README.en.md) · [中文](README.md)

Pick an opening line like “That morning, I opened the door and found a”. Save the model’s continuations before, during and after training.

| Order | Topic | Try it |
| --- | --- | --- |
| 11 | Backpropagation | Draw a small computation graph. Work out the gradients by hand and check them with PyTorch autograd. |
| 12 | Optimizers | Compare the paths taken by SGD, momentum, Adam and AdamW from the same starting point. |
| 13 | Learning rates and gradient clipping | Plot warmup and cosine decay. Record gradient norms before and after clipping. |
| 14 | [Prepare the data](../data/README.en.md) | Clean and deduplicate documents before splitting them. Record the data mix and pack short texts into fixed-length sequences. |
| 15 | Pretraining and checkpoints | Initialize the weights and overfit a few sentences. Then train on the full set and track both training and validation loss. |
| 16 | Sampling and the KV cache | Change temperature, top-k and top-p one at a time. Measure how much time the cache saves. |

Save and reload the model, optimizer and step count. In evaluation mode, check that the logits for the same input match within numerical tolerance. Repeat the check with and without the KV cache.

Record the random seed, parameter count, context length, total training tokens and tokens per second so others can repeat the experiment.

[Run the training monitor](../training/README.en.md). Measure a baseline at step zero, then track validation, throughput and latency. Select a checkpoint on validation and reserve the test split for a final evaluation.

[Next · Mid-training and instruction tuning](../03_midtraining_and_sft/README.en.md)
