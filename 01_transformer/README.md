# 01 · 手写 Transformer

[返回首页](../README.md) · [English](README.en.md)

读到 `hel` 时，`hello` 里的下一个字母是 `l`。读到 `hell` 时，下一个字母却是 `o`。两次看到的最后一个字母都是 `l`，模型还需要哪些信息？

| 顺序 | 主题 | 动手试一试 |
| --- | --- | --- |
| 01 | [分词与训练样本](01_tokenizer_and_dataset/README.md) · [交互讲义](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer) | 从 8 个字符到 8K 词表。先用 `hell` 和 `ello` 看懂输入与目标如何对齐，再用两篇短文组批。 |
| 02 | Embedding | 把一批输入 ID 换成向量。用字符表查看 `hello` 中两个 `l` 的向量，加上位置向量后再比较。 |
| 03 | Softmax 与交叉熵 | 正确答案的概率从 0.1 涨到 0.9，损失降了多少？ |
| 04 | 自注意力 | 用 Q、K 算出一行权重，再对 V 加权求和。去掉缩放，看看权重怎么变。 |
| 05 | 因果掩码、MHA 与 GQA | 改掉后文，检查前面的预测是否不变。再算算共享 K、V 能省多少缓存。 |
| 06 | 旋转位置编码 RoPE | 把 Q 和 K 的位置同时向后移两格，比较旋转后的点积。 |
| 07 | 前馈网络 FFN | 画出 ReLU、GELU、SiLU 的曲线，再看 SwiGLU 如何控制哪些特征通过。 |
| 08 | 残差连接 | 从 ResNet 的残差结构入手，对比使用 `x + F(x)` 和只用 `F(x)` 时各层的梯度。 |
| 09 | 归一化 | 手算 LayerNorm 和 RMSNorm，再比较把归一化放在子层前后有什么区别。 |
| 10 | 组装 GPT | 堆叠 Transformer Block，接上 LM Head。共享输入和输出权重后，少了多少参数？ |

## 做一次对照实验

先搭一个 GPT-2 风格的小模型。固定分词器、数据、训练步数与测试题，每次替换一个组件，比较验证集上的损失和下一个 token 的预测准确率。

| 组件 | 起点 | 可替换的设计 |
| --- | --- | --- |
| 位置 | 学习式绝对位置编码 | RoPE |
| 注意力 | 多头注意力 MHA | 分组查询注意力 GQA |
| 前馈网络 | GELU FFN | SwiGLU |
| 归一化 | Pre-LayerNorm | Pre-RMSNorm |

[下一阶段 · 预训练与推理](../02_pretraining_and_inference/README.md)
