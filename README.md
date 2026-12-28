# NanoGPT-Muyan

中文 · [English](README.en.md)

从零写一个能续写短文的小型 GPT，再教它按指令答题，最后用程序给答案打分，让模型从反馈中学习。

## [第一课 · 用 hello world 写一个分词器](01_transformer/01_tokenizer_and_dataset/README.md)

先看 `hello`。它有 5 个字母，却只需要 4 个不同的编号。两个 `l` 都是 2。

![hello world 每个字符对应的 ID 和词表](visualizations/tokenizer-preview.svg)

整节课的语料就一句 `hello world`。从左往右给第一次出现的字符编号，就有了图中这张 8 项词表。橙色那一格是空格，漏掉它就会把两个单词连在一起。

**[看分词动画](visualizations/tokenizer.html)**　把 `tokenizer.html` 下载到本地，双击打开。试试在两个单词中间再敲一次空格。

**[在 Colab 里开始写](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/tokenizer.ipynb)** · [在 GitHub 预览 Notebook](01_transformer/01_tokenizer_and_dataset/tokenizer.ipynb)

## 每一课怎么学

1. **读 README**。先跟着例子手算一遍。比如 `hello world` 有 11 个字符，为什么只用 8 个不同的编号？
2. **在 Notebook 里写代码**。第一课有 5 个空白代码格，依次练习切分、建词表、编码、解码和构造训练样本。每写完一格，按 `Shift + Enter` 对照预期结果。
3. **把能复用的代码整理成 `.py`**。重启内核，从头运行一遍。把词表、`encode` 和 `decode` 写进留空的 [tokenizer.py](01_transformer/01_tokenizer_and_dataset/tokenizer.py)，再导入函数，检查 `hello  world` 中间的两个空格能否原样保留。

## 先学什么

| 学习顺序 | 动手做什么 | 怎么检查 |
| --- | --- | --- |
| [01　手写 Transformer](01_transformer/README.md) | 把文本变成向量，写出注意力、位置编码和前馈网络 | 看模型读到 `hel` 和 `hell` 时，分别预测哪个字符 |
| [02　预训练与推理](02_pretraining_and_inference/README.md) | 用短文训练 GPT，保存模型，再加载它 | 给同一句开头，比较训练前后的续写 |
| [03　中训与指令微调](03_midtraining_and_sft/README.md) | 先增加算术练习，再教模型按指定格式回答 | 分开统计答对了几道、格式对了几道 |
| [04　强化学习](04_reinforcement_learning/README.md) | 让模型一题多答，写程序判分，再用奖励更新模型 | 在同一套新题上，对比强化学习和继续微调的答对率 |

四个阶段共 28 个主题。第一课和下面的训练实验可以直接运行，其余章节是实验计划。每个核心模块都会配上手算例子、带注释的代码、动画和对照实验。

## [训练监控 · 损失下降了，为什么还会多错一道题？](training/README.md)

第 550 步，两层 GPT 把 `02+02=` 答成了 `4`。第 575 步，它改答 `8`，整套题的平均损失却更低了。用这个加法实验，回看每一步的错题，比较不同学习率下的分数，再测首 token 耗时和吞吐。

在仓库根目录打开两个终端，一个看曲线，一个跑训练。

```bash
# 终端一
python -m training.dashboard --open

# 终端二
python -m pip install -r training/requirements.txt
python -m training.train --name demo --eval-every 25
```

## 在本地运行 Notebook

推荐 **Python 3.12**。第一课只用 Python 标准库，普通电脑就能跑。用 Colab 可以跳过安装，做完后记得把代码保存到自己的项目里。

第一次下载仓库时运行下面两行。已有仓库就直接进入项目目录。

```bash
git clone https://github.com/moka11moka/NanoGPT-Muyan.git
cd NanoGPT-Muyan
```

在 Python 3.12 环境里启动 JupyterLab。已经装过 JupyterLab 可以跳过安装那一行。

```bash
python --version
python -m pip install jupyterlab
python -m jupyterlab 01_transformer/01_tokenizer_and_dataset/tokenizer.ipynb
```

打开第一格，试着把 `hello world` 按单词和按字符各拆一次。打印两组结果，看看空格去了哪里。

[训练数据怎么准备](data/README.md) · [交互动画](visualizations/README.md)

## 每课的参考资料

每课末尾都有「课后阅读」。先看一篇能讲清例子的博客，自己写完后再对照官方文档和源码。想追到原理，就读选读里的论文。每份资料都会标出值得看的章节、图表或代码行，以及它能回答的具体问题。

[第一课延伸阅读 · Karpathy 博客、nanoGPT 源码、BPE 与 GPT-2 论文](01_transformer/01_tokenizer_and_dataset/README.md#课后阅读)
