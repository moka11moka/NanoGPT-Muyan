# 数据

[返回大纲](../README.md)

| 任务 | 数据来源 | 如何避免重复 |
| --- | --- | --- |
| 数字复制 | [Day 1](../01_transformer/day01/README.md) 手写生成规则 | 两位数字交换顺序后仍分到同一集合 |
| 短文本续写 | 自写短句，或选用 [TinyStories](https://huggingface.co/datasets/roneneldan/TinyStories) 的小规模子集 | 文档去重并划分训练集与验证集，再分词和拼接 |
| 算术问答 | 按题型和难度生成，程序验算 | 先按题目划分，再生成不同问法 |

下载的语料放在 `data/raw/`，处理结果放在 `data/processed/`。提交实验记录时注明数据来源、版本、抽样数量和种子，保留可复现的生成或下载说明。
