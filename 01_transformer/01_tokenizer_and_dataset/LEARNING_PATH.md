# 第 1 课 · 学习路线与自测

[第 1 课](README.md) · [English](LEARNING_PATH.en.md)

读到 `hello wor`，下一步猜 `l`，还是一次补上 `ld`？先看分词器怎样切，再用这些片段教小 GPT 续写。

## [01 · 从字符到 8K 词表](01_character_tokenizer/tokenizer.ipynb)

**字符表够用吗？** 给 `hello world` 多加一个空格，11 格变成 12 格，词表仍有 8 项。换成 `hello 世界`，「世」查不到了。用 UTF-8 能还原两个汉字，代价是 6 个字节。

**哪里能合并？** 在 `hello 世界！12+05=17` 中，若要逐位预测 `05`，预分词时该在哪儿划界？

**先合并谁？** 用 `hello`、`hello`、`help` 手算字节对编码（BPE）。`he` 和 `el` 各出现 3 次，按练习规则选出第一对。记下合并顺序，用它切一个新词，能原样解码吗？

**换成两本书。** 用 `tokenizers==0.22.2` 在[《西遊記》和《爱丽丝梦游仙境》的训练段落](../../data/README.md)上学习合并规则。课堂版的 8,192 项包括 6 个特殊 token、256 个字节和 7,930 次合并产生的新条目。加载[课堂版词表](01_character_tokenizer/tokenizer.json)再试 `hello world`。5 个 token 仍能还原全部 11 个字符。

[课堂实验记录](01_character_tokenizer/vocab_report.json)中，同一批验证文本的 token 数如下。

| 词表 | 4K | 8K | 16K |
| --- | ---: | ---: | ---: |
| token 数 | 66,773 | 59,272 | 53,747 |

从 8K 到 16K 少了多少个 token？向量长度不变，嵌入表会扩大到几倍？

## [02 · 构造训练样本](02_next_token_dataset/dataset.ipynb)

**答案在哪儿？** [讲义图 1](https://moka11moka.github.io/NanoGPT-Muyan/#dataset)沿用 `hello world` 的 5 个 ID。错开一格，得到 4 道题，最后一道的答案是 `ld`（997）。

**手算对照。** 切到「字符 · hello」，跟着 Notebook 用字符表手算。输入 `hell`，目标 `ello`，两个 `l` 分别对应 `l` 和 `o`。换成 `hello world`，11 个字符能出 10 道题。

**最后一格预测什么？** 用课堂版 8K 词表重新编码 `hello world` 和 `hello 世界！12+05=17`，每篇末尾加一个 EOS。两篇分别有 5 和 14 个 token，加上两个篇末标记，共 21 个 ID，可以预测 20 次。每行预测 `T = 4` 次，就取 `T + 1 = 5` 个 ID，每次起点前进 4 格。检查第 1 行最后的目标和第 2 行开头的输入是否相同。

**一次交给模型两行。** 用 PyTorch 的 `Dataset` 取一行，`DataLoader` 每批取 `B = 2` 行。第一批输入和目标的形状都是 `[2, 4]`。另取末尾 3 个 ID 试试补齐。输入补 PAD，目标补 `-100`，计算损失时只跳过补齐的位置，EOS 仍是有效答案。

**图 6 · 训练和续写。** 提高答案 `ld` 的概率，损失怎么变？续写时没有 `Y`，选中 997 后，下一步读到的前文是什么？

[下一课 · Embedding](../README.md) 会把输入从 `[B, T]` 变成 `[B, T, D]`。回到最初的字符表，两个 `l` 都查到编号 2 对应的向量。模型怎样才能区分它们的位置？
