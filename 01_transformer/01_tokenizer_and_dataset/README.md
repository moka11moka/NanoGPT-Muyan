# 第 1 课 · 从文字到训练样本

[手写 Transformer](../README.md) · [English](README.en.md)

想训练一个能续写短文的小 GPT，先遮住 `hello world` 末尾的 `ld`。只给它看 `hello wor`，怎么让它练习补全？

| 顺序 | 动手做什么 | 练习 |
| --- | --- | --- |
| [01 · 从字符到 8K 词表](01_character_tokenizer/README.md) | 手算几轮字节对编码（BPE），再用两本书训练一份有 8,192 项的词表。试试 `hello 世界！12+05=17` 能否原样还原。 | [动画](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer) · [Notebook](01_character_tokenizer/tokenizer.ipynb) · [Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.ipynb) |
| [02 · 构造训练样本](02_next_token_dataset/README.md) | 把编号错开一格，配出输入和答案。用字符版 `hello` 手算，再给两篇短文组批。第一批的两张表都是两行四列吗？ | [动画](https://moka11moka.github.io/NanoGPT-Muyan/#dataset) · [Notebook](02_next_token_dataset/dataset.ipynb) · [Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/dataset.ipynb) |

从字符练习开始，只需 Python 标准库。训练词表需要 `tokenizers==0.22.2` 和[两本公版书](../../data/README.md)，可本地读取或下载。第二节可以独立做，用同一个库加载[课堂版 tokenizer.json](01_character_tokenizer/tokenizer.json)，再用 PyTorch 组批。全程用 CPU 即可。

先看 `hello` 里的两个 `l`，为什么编号相同，下一步要猜的字符却不同？需要离线阅读时，下载 [tokenizer.html](../../visualizations/tokenizer.html)，双击打开。

[分词器课后阅读](01_character_tokenizer/README.md#课后阅读) · [训练样本课后阅读](02_next_token_dataset/README.md#课后阅读) · [学习路线与自测](LEARNING_PATH.md)
