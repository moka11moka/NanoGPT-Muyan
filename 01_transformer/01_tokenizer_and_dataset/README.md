# 第 1 课 · 用 hello world 写一个分词器

[首页](../../README.md) · [手写 Transformer](../README.md) · [English](README.en.md)

**[在 Colab 里开始写](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/tokenizer.ipynb)** · [在 GitHub 预览 Notebook](tokenizer.ipynb)

**[先看动画，再写代码](../../visualizations/tokenizer.html)**。下载这个 HTML 文件，双击打开。播放到第二个 `l` 时暂停，看看它和前一个 `l` 连到了词表里的哪一格。

这节课只用自己写的 `hello world`。词表（Vocab）从这句话里建，数据集（Dataset）也只放用这句话做成的 1 条样本。不需要下载语料或现成词表。

动画里的 5 步对应 Notebook 里的 5 个空白代码格。每次写完一格，按 `Shift + Enter` 看结果。

## 1. 切分文本

`hello world` 有几个 token？得先看怎么切。

| 切法 | 切出来的内容 | 数量 |
| --- | --- | --- |
| 按单词切，忽略空格 | `hello`、`world` | 2 |
| 按字符切，保留空格 | `h`、`e`、`l`、`l`、`o`、`␠`、`w`、`o`、`r`、`l`、`d` | 11 |

每一小段叫一个 **token**。这节课按字符切。`␠` 在图里表示一个普通空格，写代码时直接敲空格键。

## 2. 建词表

从左到右读 `hello world`。第一次遇到的字符，从 0 开始依次编号。读到第二个 `l` 时，沿用第一个 `l` 的编号。

| 字符 | h | e | l | o | 空格 | w | r | d |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ID | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |

这张表叫**词表**。先自己写一个字典 `stoi`，让程序根据原文生成它。检查一下，11 个字符，为什么只有 8 个编号？

## 3. 编码

写 `encode(text)`，按顺序查出每个字符的 ID。下面三次都用上一步建好的词表。

```text
hello        → [0, 1, 2, 2, 3]
world        → [5, 3, 6, 2, 7]
hello world  → [0, 1, 2, 2, 3, 4, 5, 3, 6, 2, 7]
```

如果 `world` 的第一个编号是 0，检查一下每次编码时有没有重新建表。

## 4. 解码

写 `decode(ids)`，把 ID 还原成原文。用 `hello  world`（中间有两个空格）、`lol` 和空字符串分别试一次，检查 `decode(encode(text)) == text` 是否都成立。

## 5. 构造预测下一个字符的训练样本

拿 `hello` 做一条训练样本。模型读到 `hel` 时要猜 `l`，读到 `hell` 时要猜 `o`。

| 位置 | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| 输入字符 | h | e | l | l |
| 目标字符 | e | l | l | o |

每一列的目标都是原文里的下一个字符。试着把两行换成 ID，再用 `hello world` 做一遍。两行应该各有 10 个 ID。

为什么少了一个？最后的 `d` 后面没有字符。整句做成了 **1 条样本，10 个预测位置**。下排的答案来自原文，这一步还没训练模型。

## 课后 · 整理到 tokenizer.py

重启内核，从头运行一遍。把词表、`encode` 和 `decode` 写进同目录下留空的 [tokenizer.py](tokenizer.py)，把手算过程和打印结果留在 Notebook。再从这个文件导入两个函数，试一次带两个空格的例子。下一课学 Embedding 时会用到它们。

推荐 Python 3.12。练习只用标准库，也可以直接在 `.py` 文件中完成。

**选做**　再看一句「你好，世界」。按字符和 UTF-8 字节分别切一次。再想想，用 BPE 把高频相邻片段合起来，token 数量会怎样变化？

## 课后阅读

先读博客里的例子。等自己的代码跑通了，再对照下面两段 nanoGPT 源码。

- **博客**　[Karpathy · Character-Level Language Models](https://karpathy.github.io/2015/05/21/rnn-effectiveness/#character-level-language-models)。先看 `hello` 那张图。两次都读到 `l`，为什么第一次要猜 `l`，第二次却要猜 `o`？
- **源码**　[nanoGPT · prepare.py](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/data/shakespeare_char/prepare.py#L23-L35)。对照 `stoi` 和 `itos`。nanoGPT 先给字符排序，本课按第一次出现的顺序编号。同一个字母在两张表里的 ID 可以不同。
- **源码**　[nanoGPT · get_batch](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/train.py#L116-L125)。只看最后两行。`x` 从 `i` 开始取，`y` 从 `i+1` 开始取。用 `hello` 试一次，正好得到 `hell` 和 `ello`。

### 选读 · 从字符到子词

- **教程**　[Hugging Face · 字节对编码（BPE）](https://huggingface.co/learn/llm-course/zh-CN/chapter6/5)。跟着 `hug`、`pug` 和 `hugs` 的例子数一遍，看看为什么先合并 `u` 和 `g`。
- **论文**　[Sennrich 等（2016）· Neural Machine Translation of Rare Words with Subword Units](https://aclanthology.org/P16-1162.pdf#page=3)。读第 3.2 节和算法 1。遇到词表里没有的生词，能不能把它拆成几个见过的片段？
- **论文**　[Radford 等（2019）· Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf#page=4)。读 GPT-2 报告第 2.2 节。本课遇到大写 `H` 就停了，GPT-2 从 256 种字节值开始建表，为什么就能处理它？

[下一课 · Embedding](../README.md)
