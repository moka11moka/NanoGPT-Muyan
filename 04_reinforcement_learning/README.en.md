# 04 · Reinforcement learning

[Home](../README.en.md) · [Previous · Mid-training and instruction tuning](../03_midtraining_and_sft/README.en.md) · [中文](README.md)

Pick a question the model sometimes gets right. Sample several answers and grade them with a program. After one update, how much has the probability of a correct answer changed?

| Order | Topic | Try it |
| --- | --- | --- |
| 22 | Policies, actions, trajectories and rewards | Record the probabilities at each step, the chosen token and the score for the whole answer. |
| 23 | Policy gradients and REINFORCE | Implement one update. Compare the probability of the same high-scoring answer before and after it. |
| 24 | PPO | Work out an advantage and a policy ratio by hand. Change the clipping range and track policy drift with KL divergence. |
| 25 | Direct preference optimization (DPO) | Pair a preferred and a rejected answer. Calculate how each log probability changes relative to the reference model. |
| 26 | GRPO | Sample several answers to one question and compute their group-relative advantages. What happens when all rewards are equal? |
| 27 | Verifiable rewards (RLVR) | Give the grader an answer listing every possible number. Does it award points just because the right number appears? |
| 28 | Compare training methods | Start from the same SFT checkpoint. Continue supervised training in one run and use reinforcement learning in the other. Track training and sampling costs separately. |

Implement REINFORCE and GRPO. For PPO and DPO, start with the loss functions. Give each model one attempt per question and compare accuracy on the same held-out set with fixed decoding settings.

Reuse the held-out evaluation in the [training lab](../training/README.en.md). Log training reward, KL and the fraction of all-pass and all-fail groups separately. Time sampling and updates independently.

[Review the learning path](../README.en.md)
