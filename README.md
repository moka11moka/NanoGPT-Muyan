# NanoGPT-Muyan

中文 · [English](README.en.md)

从零写一个能续写短文的小型 GPT，再教它按指令答题，最后用程序给答案打分，让模型从反馈中学习。

## [第一课 · 怎样把 hello world 交给模型？](01_transformer/01_tokenizer_and_dataset/README.md)

先看 `hello`。它有 5 个字母，却只需要 4 个不同的编号。

| 字符 | h | e | l | l | o |
| --- | --- | --- | --- | --- | --- |
| 编号 | 0 | 1 | 2 | 2 | 3 |

两个 `l` 用同一个编号。把例子换成 `hello world`，中间的空格也得有自己的编号，否则还原时就变成了 `helloworld`。

[打开分步练习](01_transformer/01_tokenizer_and_dataset/tokenizer.ipynb) · [在 Colab 中练习](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/tokenizer.ipynb)

## 先学什么

| 学习顺序 | 动手做什么 | 怎么检查 |
| --- | --- | --- |
| [01　手写 Transformer](01_transformer/README.md) | 把文本变成向量，写出注意力、位置编码和前馈网络 | 看模型读到 `hel` 和 `hell` 时，分别预测哪个字符 |
| [02　预训练与推理](02_pretraining_and_inference/README.md) | 用短文训练 GPT，保存模型，再加载它 | 给同一句开头，比较训练前后的续写 |
| [03　中训与指令微调](03_midtraining_and_sft/README.md) | 先增加算术练习，再教模型按指定格式回答 | 分开统计答对了几道、格式对了几道 |
| [04　强化学习](04_reinforcement_learning/README.md) | 让模型一题多答，写程序判分，再用奖励更新模型 | 在同一套新题上，对比强化学习和继续微调的答对率 |

四个阶段共 28 个主题。第一课可以直接动手，后面的章节是实验计划。每个核心模块都会配上手算例子、带注释的代码、动画和对照实验。

## 开始写第一行代码

推荐 **Python 3.12**。第一课的代码只用标准库，不需要 GPU。可以直接在 Colab 里做练习，也可以把仓库下载到本地。

```bash
git clone https://github.com/moka11moka/NanoGPT-Muyan.git
cd NanoGPT-Muyan
python3.12 --version
```

已有本地仓库就直接打开项目目录。使用 Conda 时，在激活的环境中运行 `python --version`，确认显示 `Python 3.12.x`。

先在 Notebook 里逐步试验。能把 `hello world` 编成数字、再原样还原后，把词表和两个函数整理到 [tokenizer.py](01_transformer/01_tokenizer_and_dataset/tokenizer.py)，下一课就能直接复用。

[训练数据怎么准备](data/README.md) · [交互动画计划](visualizations/README.md)
