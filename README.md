# NanoGPT-Muyan

从零手写一个小型 GPT。用 28 天拆开 Transformer，再用同一套模型做预训练、中训、指令微调和强化学习。

**第一个实验**　给模型看 `37|`，希望它接着写 `37`。把输入换成 `73|`，它能跟着换顺序吗？

两个输入的最后一个字符都是 `|`。要预测下一个数字，模型得回头看，还得分清哪个数字排在前面。我们会用这个例子一路讲到 Attention 和 RoPE。

**[从 Day 1 开始 →](01_transformer/day01/README.md)**　只需要 Python 3 和 CPU，不用下载数据。当前已搭好目录和首日练习，下面是课程计划，代码和动画将随实验逐步补充。

## 如何跟着做

每天预留 1～2 小时。先用一个小例子说清问题，手算一遍，再用 Python 和 PyTorch 张量运算实现。给关键张量标上形状，用可视化看中间结果，最后只改一个条件做对照。

```bash
git clone https://github.com/moka11moka/NanoGPT-Muyan.git
cd NanoGPT-Muyan
python3 --version
```

从 [tokenizer.py](01_transformer/day01/tokenizer.py) 这个空文件开始写。后续训练先用 10 万～100 万参数的小模型，在本地测出每秒处理的 token 数，再决定是否需要云端 GPU。

## 01 · 从字符到 Transformer

先让模型学会复制两位数字。用没见过的数字组合检验它是否学到了顺序。

| Day | 手写或拆解的模块 | 今天要验证什么 |
| --- | --- | --- |
| [01](01_transformer/day01/README.md) | Tokenizer 与 Dataset | 字符如何变成 ID？为什么输入和目标要错开一位？再比较字符、字节和 BPE。 |
| 02 | Token Embedding 与 Position Embedding | 同一个字符出现在两个位置，向量有什么不同？ |
| 03 | Softmax 与交叉熵 | 给正确答案的概率从 0.1 提高到 0.9，损失怎么变？ |
| 04 | Self-Attention | 手算一行 Q、K、V 的注意力权重与加权结果，比较缩放前后。 |
| 05 | Causal Mask、MHA、GQA | 改动未来字符会影响前面的预测吗？共享 K、V 能省多少缓存？ |
| 06 | RoPE 旋转位置编码 | 同时平移 Q 和 K 的位置，旋转后的点积会变吗？ |
| 07 | FFN 与门控 | 画出 ReLU、GELU、SiLU，再看 SwiGLU 如何筛选特征。 |
| 08 | 残差连接与 ResNet 思想 | 对比有无 `x + F(x)` 时，各层梯度的大小。 |
| 09 | LayerNorm 与 RMSNorm | 手算两种归一化，再比较 Pre-Norm 和 Post-Norm。 |
| 10 | Transformer Block、LM Head、权重共享 | 拼出完整 GPT，比较共享输入和输出权重前后的参数量。 |

**架构对照**　先搭 GPT-2 风格的小模型，再逐项换成常见的 LLaMA 风格组件。保持数据、训练步数和评测样本一致，每次只换一项。

| 组件 | 第一版 | 对照版 |
| --- | --- | --- |
| 位置 | 学习式绝对位置编码 | RoPE |
| 注意力 | MHA | GQA |
| 前馈网络 | GELU FFN | SwiGLU |
| 归一化 | Pre-LayerNorm | Pre-RMSNorm |

## 02 · 预训练与推理

[阶段实验](02_pretraining/README.md) · 让模型从随机初始化开始学习续写文本，保存并恢复一次训练。

| Day | 主题 | 今天要验证什么 |
| --- | --- | --- |
| 11 | 计算图与反向传播 | 手算梯度，用自动求导核对。 |
| 12 | SGD、Momentum、Adam、AdamW | 从同一个起点出发，比较优化器的更新轨迹。 |
| 13 | Warmup、余弦衰减、梯度裁剪 | 画出学习率和梯度范数曲线，定位不稳定的步骤。 |
| 14 | 清洗、去重、数据配比与 Packing | 把短文本拼成训练序列，检查训练集和验证集有无重叠。 |
| 15 | 初始化、训练循环、Checkpoint | 记录训练与验证损失，比较中断前后的续写。 |
| 16 | Temperature、Top-K、Top-P、KV Cache | 观察采样分布，核对启用缓存前后的下一步预测。 |

## 03 · 中训与指令微调

[阶段实验](03_midtraining_sft/README.md) · 在同一批题上比较 Base、Mid-trained 和 SFT 三个版本。

| Day | 主题 | 今天要验证什么 |
| --- | --- | --- |
| 17 | Mid-training | 固定 token 预算，提高目标任务的数据占比，观察能力变化。 |
| 18 | 课程学习与灾难性遗忘 | 比较从易到难和随机混合，同时回测原有任务。 |
| 19 | SFT、Chat Template、Loss Mask | 标出每个参与计算损失的 token，比较只学回答和学习全文。 |
| 20 | LoRA 与知识蒸馏 | 算出低秩更新的参数量，比较硬标签与教师概率分布。 |
| 21 | 评测 | 固定提示词与解码方式，逐题比较三个阶段的输出和错误。 |

## 04 · 强化学习

[阶段实验](04_rl/README.md) · 在能用程序验答案的任务上，手写 REINFORCE 和 GRPO。PPO 与 DPO 先拆解核心损失。

| Day | 主题 | 今天要验证什么 |
| --- | --- | --- |
| 22 | Policy、Action、Reward、Trajectory | 给一条生成序列标出每一步动作和最终奖励。 |
| 23 | Policy Gradient 与 REINFORCE | 一次更新后，高奖励答案的概率如何变化？ |
| 24 | PPO | 手算 Advantage、重要性比率和裁剪项，观察 KL 变化。 |
| 25 | DPO 偏好优化 | 对比偏好答案和非偏好答案相对参考模型的对数概率变化。 |
| 26 | GRPO | 同题采样多次，计算组内优势，检查奖励全相同时的信号。 |
| 27 | RLVR 与奖励漏洞 | 为验证器设计反例，防止模型靠格式漏洞得分。 |
| 28 | 训练与复测 | 对比继续 SFT 和 RL 的单次答对率，同时记录采样成本。 |

## 数据与动画

- [数据](data/README.md) · 从两位数字开始，逐步加入短文本与可自动判分的任务。
- [动画计划](visualizations/README.md) · 用 HTML 和 Canvas 展示真实训练快照。先做 Embedding、Attention 和 RoPE，再看梯度与策略更新。
- 按阶段保存代码和笔记。原始语料、权重和训练日志留在本地，仓库保留可复现的配置、样例和结果摘要。
