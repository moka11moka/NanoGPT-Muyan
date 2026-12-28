# 训练数据怎么准备

[English](README.en.md) · [返回项目首页](../README.md)

[第一课](../01_transformer/01_tokenizer_and_dataset/README.md)只用一句 `hello world`。这句话用来检查分词和还原，评估模型时要另外准备没见过的文本。

| 任务 | 从哪里开始 | 怎么检查 |
| --- | --- | --- |
| 字符分词 | 按首次出现的顺序，给 `hello world` 中的 8 种字符编号。 | 用同一份词表处理 `hello`、`world` 和 `hello  world`。最后一句有两个空格，还原时要保留。 |
| 续写短文 | 自己写几段话，或取少量 [TinyStories](https://huggingface.co/datasets/roneneldan/TinyStories) 故事。 | 先去掉重复故事，按整篇划分训练集和验证集，再分词、切段。 |
| 回答算术题 | 用程序生成算式并验算答案。 | 先划分算式，再改写题目。把「12 加 5 等于几」和「求 12 与 5 的和」放在同一组。 |

原始文件放在 `data/raw/`，处理结果放在 `data/processed/`。两个目录都不会提交到 Git。记录数据来源、版本、样本数、划分规则和随机种子，方便别人生成同一批题。
