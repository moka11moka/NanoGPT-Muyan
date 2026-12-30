# 01 · 从字符到 8K 词表

[第 1 课](../README.md) · [English](README.en.md)

小 GPT 读到 `hello wor`，该先补一个字母 `l`，还是一次补上 `ld`？

按字符切，`hello world` 有 11 格，重复字符共用编号，8 项就够。换成 `hello 世界`，表里查不到「世」。UTF-8 能用 6 个字节表示「世界」。再添两个数字，看课堂版分词器怎么切。

> `世界05` → `世界` · `0` · `5`
>
> 为什么「世界」能合成一个 token，「05」却要拆成两个？

为了逐位预测算式里的数字，预分词时先在 `0` 和 `5` 之间划条线，合并不能跨线。

在[交互讲义](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer)图 3 关掉「数字逐位切分」。上排少了一条线，下排的 `05` 仍占两格。还缺哪条合并规则？

## 哪两个片段会先合并？

在 [Notebook](tokenizer.ipynb) 里试试，或[直接用 Colab 写](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.ipynb)。先写字符分词器，保留连续空格。用 `hello`、`hello`、`help` 手算字节对编码（BPE）。`he` 和 `el` 各出现 3 次。先合并 `he`，还剩几对 `e + l`？用前两轮规则切分 `helmet`。

用两本书训练 8K 分词器。追踪课堂版的合并记录，看「世界」的 6 个字节怎样合成 ID `4741`。再用同一批验证段落比较 4K、8K 和 16K 词表。词表翻倍，token 数会减半吗？

<details>
<summary>打开离线讲义、准备两本书并核对训练结果</summary>

离线阅读时，在 GitHub 打开 [tokenizer.html](../../../visualizations/tokenizer.html#tokenizer)，点 **Download raw file**。双击下载的文件。

在本节目录启动 Notebook，按 **Shift + Enter** 逐格运行。字符练习只用 Python 标准库。把词表、`encode` 和 `decode` 整理到 [tokenizer.py](tokenizer.py)。从预分词开始需要 `tokenizers==0.22.2`，缺包时在新代码格运行 `%pip install tokenizers==0.22.2`。全程用 CPU 即可。

第一次训练会下载[《西遊記》](https://www.gutenberg.org/ebooks/23962)和 [Alice’s Adventures in Wonderland](https://www.gutenberg.org/ebooks/11)。离线运行时，提前把 [pg23962.txt](https://www.gutenberg.org/cache/epub/23962/pg23962.txt) 和 [pg11.txt](https://www.gutenberg.org/cache/epub/11/pg11.txt) 放进运行目录的 `outputs/books/`。使用或分发前请核对所在地的版权要求。

清理、去重后，只用训练段落学习合并规则。课堂版共有 6 个特殊 token、256 种字节和 7,930 次合并产生的条目，合计 8,192 项。重新加载自己保存的 `outputs/tokenizer.json`，试试空串、双空格、中文和 emoji 能否原样还原。

上面的 ID 来自[课堂版 tokenizer.json](tokenizer.json)。对照[课堂版实验记录](vocab_report.json)和自己的 `outputs/vocab_report.json`，如果 ID 或计数有差别，先核对原文校验值和训练设置。

</details>

回到 `hello world`。课堂版 8K 词表把它切成 5 格，`␣` 表示空格。

| 片段 | `he` | `ll` | `o` | `␣wor` | `ld` |
| --- | --- | --- | --- | --- | --- |
| ID | 337 | 697 | 84 | 2881 | **997** |

遮住最后一格，就有了一道续写题。怎么用这 5 格[给 GPT 出 4 道题](../02_next_token_dataset/README.md)？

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
