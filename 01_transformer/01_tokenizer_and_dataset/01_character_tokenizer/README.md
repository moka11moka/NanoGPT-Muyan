# 01 · 从字符到 8K 词表

[第 1 课](../README.md) · [English](README.en.md)

给 `hello world` 里的 11 个字符编号。重复的字母共用一个编号，8 个编号就够了。把原文换成 `hello 世界`，读到「世」时，表里找不到对应的编号了。

换成 UTF-8，两个汉字都能表示了，代价是占了 6 个字节。再加两个数字，看看我们用两本书训练的分词器怎么切。

> `世界05` → `世界` · `0` · `5`
>
> 为什么「世界」能合成一个 token，「05」却要拆成两个？

我们想让模型逐位预测算式里的数字，所以在预分词时先给 `0` 和 `5` 画一道分界线。合并规则不能跨过这条线。

打开[交互讲义](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer)，在图 3 取消勾选「数字逐位切分」。上排的分界线消失了，下排的 `05` 仍占两格。原来，两个字符能不能合起来，还要看训练时学到了哪些规则。

## 哪两个片段会先合并？

在 [Notebook](tokenizer.ipynb) 里试试，或[直接用 Colab 写](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.ipynb)。先写出能保留两个连续空格的字符分词器，再用 `hello`、`hello`、`help` 手算字节对编码（BPE）。`he` 和 `el` 都出现了 3 次。先合并 `he`，还剩几对 `e + l`？记下前两轮的合并规则，试着用它们切分新词 `helmet`。

接着用两本书训练 8K 词表，跟着课堂版的合并记录，看看「世界」怎样从 6 个字节变成 ID `4741`。最后，在同一批验证段落上比较 4K、8K、16K 词表。词表翻倍，token 数量能减半吗？

<details>
<summary>打开离线讲义、准备两本书并核对训练结果</summary>

离线阅读时，在 GitHub 打开 [tokenizer.html](../../../visualizations/tokenizer.html#tokenizer)，点 **Download raw file**。双击下载的文件。

在本节目录启动 Notebook，按 **Shift + Enter** 逐格运行。字符练习只用 Python 标准库。把词表、`encode` 和 `decode` 整理到 [tokenizer.py](tokenizer.py)。从预分词开始需要 `tokenizers==0.22.2`，缺包时在新代码格运行 `%pip install tokenizers==0.22.2`。全程用 CPU 即可。

第一次训练会下载[《西遊記》](https://www.gutenberg.org/ebooks/23962)和 [Alice’s Adventures in Wonderland](https://www.gutenberg.org/ebooks/11)。离线运行时，提前把 [pg23962.txt](https://www.gutenberg.org/cache/epub/23962/pg23962.txt) 和 [pg11.txt](https://www.gutenberg.org/cache/epub/11/pg11.txt) 放进运行目录的 `outputs/books/`。使用或分发前请核对所在地的版权要求。

清理、去重后，只用训练段落学习合并规则。课堂版共有 6 个特殊 token、256 种字节和 7,930 次合并产生的条目，合计 8,192 项。重新加载自己保存的 `outputs/tokenizer.json`，试试空串、双空格、中文和 emoji 能否原样还原。

上面的 ID 来自[课堂版 tokenizer.json](tokenizer.json)。对照[课堂版实验记录](vocab_report.json)和自己的 `outputs/vocab_report.json`，如果 ID 或计数有差别，先核对原文校验值和训练设置。

</details>

有了这串 ID，模型该拿什么当答案？[下一节用它构造训练样本](../02_next_token_dataset/README.md)。

## 课后阅读

<details>
<summary>对照手算例子、训练器参数和 nanoGPT 源码，选读两篇论文</summary>

- **博客**　[Karpathy · Character-Level Language Models](https://karpathy.github.io/2015/05/21/rnn-effectiveness/#character-level-language-models)。看 `hello` 那张图。两个 `l` 出现的位置不同，为什么用同一个编号？
- **教程**　[Hugging Face · 字节对编码（BPE）](https://huggingface.co/learn/llm-course/zh-CN/chapter6/5)。跟着 `hug`、`pug` 和 `hugs` 的例子数一遍，看看为什么先合并 `u` 和 `g`。
- **实作**　[Hugging Face · 模块化构建 tokenizer](https://huggingface.co/learn/llm-course/zh-CN/chapter6/8)。看「从头开始构建 BPE tokenizer」，找出预分词器和解码器分别做了什么。
- **文档**　[Tokenizers · Pre-tokenizers](https://huggingface.co/docs/tokenizers/v0.22.2/en/api/pre-tokenizers)。看 `Digits`、`Sequence` 和 `ByteLevel`。为什么能保留前导零，又不用给每个整数分配 ID？
- **文档**　[Tokenizers · BpeTrainer](https://huggingface.co/docs/tokenizers/v0.22.2/api/trainers)。对照 `vocab_size`、`min_frequency`、`initial_alphabet` 和 `special_tokens`。哪两组条目会先占用预算？
- **源码**　[nanoGPT · prepare.py](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/data/shakespeare_char/prepare.py#L23-L35)。对照 `stoi` 和 `itos`。nanoGPT 先给字符排序，本课按第一次出现的顺序编号。同一个字母在两张表里的 ID 可以不同。

### 选读 · 从子词到字节

- **论文**　[Sennrich 等（2016）· Neural Machine Translation of Rare Words with Subword Units](https://aclanthology.org/P16-1162.pdf#page=3)。读 PDF 第 3 页的 3.2 节和第 4 页的算法 1。遇到词表里没有的生词，能不能把它拆成几个见过的片段？
- **论文**　[Radford 等（2019）· Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf#page=4)。读 GPT-2 报告第 2.2 节。手写字符表遇到大写 `H` 就停了，GPT-2 从 256 种字节值开始建表，为什么就能处理它？

</details>
