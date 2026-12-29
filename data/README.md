# 训练数据怎么准备

[English](README.en.md) · [返回项目首页](../README.md)

## 第 1 课 · 用两本书训练分词器

给 `hello world` 里的 8 种字符编号，只要读一遍这句话就够了。要找出中英文里经常一起出现的片段，就得多读一些文字。在[第一节 Notebook](../01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.ipynb) 里，我们用两本公版书训练分词器。

在 Notebook 所在目录运行。第一次训练会从 Project Gutenberg 下载缺少的文件。也可以提前下载下表中的 UTF-8 纯文本，按右栏路径放好。

| 原著 | 相对 Notebook 的路径 |
| --- | --- |
| [《西遊記》](https://www.gutenberg.org/cache/epub/23962/pg23962.txt) | `outputs/books/pg23962.txt` |
| [Alice’s Adventures in Wonderland](https://www.gutenberg.org/cache/epub/11/pg11.txt) | `outputs/books/pg11.txt` |

清理正文后，按段落精确去重，再按段落内容划分数据。把每段 UTF-8 文本的 SHA-256 摘要转为整数，除以 10 余 0 的留作验证，其余用于训练。这样同一段文字始终分到同一边。

**词表越大，一定越好吗？** 用同一批训练段落分别训练 4K、8K、16K 三份词表。在相同的验证段落上数 token，再比较词向量表要多存多少参数。[课堂实验记录](../01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/vocab_report.json) 里有原文校验值、段落数和三组结果。

自己训练得到的 8K 词表和实验记录保存在 `outputs/tokenizer.json` 和 `outputs/vocab_report.json`。做[第二节](../01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/README.md)时，直接加载第一节目录下的[课堂版 tokenizer.json](../01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.json)，这样每个人都能核对相同的 ID。单独做第二节无需下载原著。

## 第 14 课 · 为预训练准备语料

第一课已经能把两篇短文切成多批样本。换成成千上万篇故事后，如何确保验证集里的内容没有在训练中出现过？

| 任务 | 从哪里开始 | 怎么检查 |
| --- | --- | --- |
| 续写短文 | 自己写几段话，或取少量 [TinyStories](https://huggingface.co/datasets/roneneldan/TinyStories) 故事。 | 先去掉重复故事，按整篇划分训练集和验证集，再分词、切段。 |
| 回答算术题 | 用程序生成算式并验算答案。 | 先划分算式，再改写题目。把「12 加 5 等于几」和「求 12 与 5 的和」放在同一组。 |

把预训练原文放在 `data/raw/`，处理结果放在 `data/processed/`。Git 会忽略这两个目录和第一课的 `outputs/`。记录数据来源、版本、配比、样本数、划分规则和随机种子，方便别人复现实验。

[返回预训练与推理](../02_pretraining_and_inference/README.md)
