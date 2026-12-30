# 02 · 构造训练样本

[第 1 课](../README.md) · [English](README.en.md)

沿用上一节的 8K 词表。把 `hello world` 的 5 个 ID 抄两遍，第二行左移一格，得到 4 道续写题。

| 已经读到 | `he` | `hell` | `hello` | `hello wor` |
| --- | --- | --- | --- | --- |
| 当前输入 `X` | 337 | 697 | 84 | 2881 |
| 目标 `Y` | 697 | 84 | 2881 | **997** |

GPT 读 `X`，训练时对照 `Y` 计算损失。看最后一列，`hello wor` 后面是 `ld`（997）。

打开[交互讲义](https://moka11moka.github.io/NanoGPT-Muyan/#dataset)，切到「字符 · hello」。`hel` 和 `hell` 都以 `l` 结尾，答案怎么变了？切到「字符 · hello world」，隐藏 10 个目标。第一个 `o` 后面是什么？

## 每行预测 4 次，为什么要取 5 个 ID？

打开 [Notebook](dataset.ipynb)，或[直接用 Colab 写](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/dataset.ipynb)。写 `make_example(ids)`，让 `hello` 错开一格，得到输入 `hell` 和目标 `ello`。

换回[上一节的 8K 词表](../01_character_tokenizer/README.md)，`hello world` 和 `hello 世界！12+05=17` 分别有 5 和 14 个 token。各加一个篇末标记（EOS），共 21 个 ID，能预测 20 次。

每次取 5 个 ID，下一行的起点向右移 4 格。试着把步长改成 5，看看漏掉了哪道题。改回来，再把得到的 5 行样本每两行组成一批。最后一批有几行？

<details>
<summary>独立运行本节，核对分批和补齐的结果</summary>

离线阅读时，在 GitHub 打开 [tokenizer.html](../../../visualizations/tokenizer.html#dataset)，点 **Download raw file**。双击下载的文件，选择「02 构造训练样本」。

字符练习只用 Python，准备格里已有示例 ID。加载词表和组批需要 `tokenizers==0.22.2` 和 PyTorch。缺包时在新代码格运行 `%pip install tokenizers==0.22.2 torch`，重启内核，按顺序运行。CPU 即可。

本地从本节目录运行，默认读取[课堂版 tokenizer.json](../01_character_tokenizer/tokenizer.json)，不用重新训练。在 Colab 里把这个文件上传到当前目录，保留文件名 `tokenizer.json`。想用自己的词表，本地路径改为 `../01_character_tokenizer/outputs/tokenizer.json`，在 Colab 里上传自己的文件。换词表后，两篇都要重新编码。

课堂版中，`Dataset` 每次取一行，`DataLoader` 每批取两行。按原顺序取样，输入和目标的形状依次是 `[2, 4]`、`[2, 4]`、`[1, 4]`。第一批中，第 1 行最后的目标和第 2 行开头的输入都是 `ld`（ID 997）。

这 5 行刚好填满。另取末尾的 `1`、`7`、EOS 做补齐实验。输入补 PAD，目标补 `-100`，让损失函数跳过补齐的位置。EOS 仍要计分。把自己写的函数整理到 [dataset.py](dataset.py)。

</details>

[下一课 · Embedding](../../README.md) 会把每个输入 ID 换成向量。回到字符版 `hello`，两个 `l` 查到的是同一个向量。模型怎么知道它们各自的位置？

## 课后阅读

<details>
<summary>看 hello 图例，对照 nanoGPT 的切片和 PyTorch 的组批方法</summary>

- **博客**　[Karpathy · Character-Level Language Models](https://karpathy.github.io/2015/05/21/rnn-effectiveness/#character-level-language-models)。先看 `hello` 那张图。两次都读到 `l`，为什么第一次要猜 `l`，第二次却要猜 `o`？
- **源码**　[nanoGPT · get_batch](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/train.py#L116-L125)。只看最后两行。`x` 从 `i` 开始取，`y` 从 `i+1` 开始取。用 `hello` 试一次，正好得到 `hell` 和 `ello`。
- **官方文档**　[PyTorch · Automatic batching (default)](https://docs.pytorch.org/docs/2.8/data.html#automatic-batching-default)。接着看 Working with `collate_fn`。两条形状为 `[4]` 的输入怎样叠成 `[2, 4]`？

</details>
