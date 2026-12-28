# NanoGPT-Muyan

中文 · [English](README.en.md)

从零写一个能续写短文的小型 GPT，再教它按指令答题，最后用程序给答案打分，让模型从反馈中学习。

**[第一课 · 把文本变成训练样本](01_transformer/01_tokenizer_and_dataset/README.md)**

给模型看 `37|`，让它接着写 `37`。换成 `73|`，它能写出 `73` 吗？

第一课先把 `37|37` 拆成 5 个字符，给每个字符编号。写完 Attention 和位置编码后，再回到这道题，试试模型能不能复制没见过的组合。

## 先学什么

| 学习顺序 | 动手做什么 | 怎么检查 |
| --- | --- | --- |
| [01　手写 Transformer](01_transformer/README.md) | 把文本变成向量，写出注意力、位置编码和前馈网络 | 输入两位数字，让模型按原顺序写回来 |
| [02　预训练与推理](02_pretraining_and_inference/README.md) | 用短文训练 GPT，保存模型，再加载它 | 给同一句开头，比较训练前后的续写 |
| [03　中训与指令微调](03_midtraining_and_sft/README.md) | 先增加算术练习，再教模型按指定格式回答 | 分开统计答对了几道、格式对了几道 |
| [04　强化学习](04_reinforcement_learning/README.md) | 让模型一题多答，写程序判分，再用奖励更新模型 | 在同一套新题上，对比强化学习和继续微调的答对率 |

四个阶段共 28 个主题。第一课可以直接动手，后面的章节是实验计划。每个核心模块都会配上手算例子、带注释的代码、动画和对照实验。

## 开始写第一行代码

推荐 **Python 3.12**。第一课只用标准库，有 CPU 就能做。后面写模型时再用 PyTorch。

```bash
git clone https://github.com/moka11moka/NanoGPT-Muyan.git
cd NanoGPT-Muyan
python3.12 --version
```

已有本地仓库就直接打开项目目录。使用 Conda 时，在激活的环境中运行 `python --version`，确认显示 `Python 3.12.x`。

[tokenizer.py](01_transformer/01_tokenizer_and_dataset/tokenizer.py) 是留给你写的空文件。先写一个 `encode(text)`，试试能不能保住 `07` 开头的零。

[训练数据怎么准备](data/README.md) · [交互动画计划](visualizations/README.md)
