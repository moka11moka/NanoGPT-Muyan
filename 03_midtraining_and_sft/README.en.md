# 03 · Mid-training and instruction tuning

[Home](../README.en.md) · [Previous · Pretrain and generate text](../02_pretraining_and_inference/README.en.md) · [中文](README.md)

Ask “What is 12 plus 5? Reply with digits only.” If the model writes “The answer is 17,” it got the math right and the format wrong. Measure those skills separately.

| Order | Topic | Try it |
| --- | --- | --- |
| 17 | Mid-training | Start two runs from the same pretrained weights. Keep the original data mix in one and add more arithmetic in the other. Use next-token prediction and the same token budget for both. |
| 18 | Curriculum and forgetting | Compare easy-to-hard ordering with random mixing. Check the original text validation set for signs of forgetting. |
| 19 | Supervised fine-tuning (SFT) | Separate questions from answers with a chat template. Mark the tokens that contribute to the loss and compare answer-only training with full-sequence training. |
| 20 | LoRA and distillation | Count the trainable parameters in a low-rank update. Then compare learning from a single correct label with learning from a teacher’s probability distribution. |
| 21 | Evaluation | Use the same questions, prompts and decoding settings to compare the pretrained, mid-trained and instruction-tuned models. |

Hold out questions the model never saw in training. For each version, count correct calculations, correctly formatted answers and answers that pass both checks.

[Run the per-question evaluation](../training/README.en.md). Check numeric and format accuracy, then isolate answers that regressed since the previous evaluation.

[Next · Reinforcement learning](../04_reinforcement_learning/README.en.md)
