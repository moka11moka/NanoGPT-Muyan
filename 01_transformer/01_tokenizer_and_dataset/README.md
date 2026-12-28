# 第 1 课 · 用 hello world 写一个分词器

[首页](../../README.md) · [手写 Transformer](../README.md) · [English](README.en.md)

**[打开 Notebook](tokenizer.ipynb)** · [在 Colab 中练习](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/tokenizer.ipynb) · [课后整理到 tokenizer.py](tokenizer.py)

`hello world` 有几个 token？得先看怎么切。

| 切法 | 切出来的内容 | 数量 |
| --- | --- | --- |
| 按单词切，忽略空格 | `hello`、`world` | 2 |
| 按字符切，保留空格 | `h`、`e`、`l`、`l`、`o`、`␠`、`w`、`o`、`r`、`l`、`d` | 11 |

每一小段叫一个 **token**。这节课按字符切。`␠` 在图里表示一个普通空格，写代码时直接敲空格键。

## 1. 先建一张表

从左到右读 `hello world`。第一次遇到的字符，从 0 开始依次编号。读到第二个 `l` 时，沿用第一个 `l` 的编号。

| 字符 | h | e | l | o | 空格 | w | r | d |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ID | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |

这张表叫**词表**。先自己写一个字典 `stoi`，让程序根据原文生成它。检查一下，11 个字符，为什么只有 8 个编号？

## 2. 用同一张表编码和解码

写 `encode(text)`，按顺序查出每个字符的 ID。再写 `decode(ids)`，把 ID 还原成原文。

```text
hello        → [0, 1, 2, 2, 3]
world        → [5, 3, 6, 2, 7]
hello world  → [0, 1, 2, 2, 3, 4, 5, 3, 6, 2, 7]
```

同一份词表里，`w` 始终是 5。试着把两个单词之间的空格改成两个，检查解码后能不能原样保留。

## 3. 让模型练习猜下一个字符

拿 `hello` 做一条训练样本。模型读到 `hel` 时要猜 `l`，读到 `hell` 时要猜 `o`。

| 位置 | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| 输入字符 | h | e | l | l |
| 目标字符 | e | l | l | o |

每一列的目标都是原文里的下一个字符。试着把两行换成 ID，再用 `hello world` 做一遍。

## 4. 整理成一个 Python 文件

先在 Notebook 里做完练习，重启内核，从头运行一遍。把词表、`encode` 和 `decode` 整理到 [tokenizer.py](tokenizer.py)，下一课学 Embedding 时直接导入。探索过程和试验输出留在 Notebook。

推荐 Python 3.12。练习本身只用标准库，也可以直接在 `.py` 文件中完成。两个文件都留出了自己写代码的空间。

**选做**　再看一句「你好，世界」。按字符和 UTF-8 字节分别切一次。再想想，用 BPE 把高频相邻片段合起来，token 数量会怎样变化？

[下一课 · Embedding](../README.md)
