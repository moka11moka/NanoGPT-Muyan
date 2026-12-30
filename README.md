# NanoGPT-Muyan

中文 · [English](README.en.md)

从零手写一个小型 GPT，训练它续写短文、按指令答题，再用程序给答案打分，让模型从反馈中学习。

**[在线学习](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer-readme-zh)** · [第一课动画](https://moka11moka.github.io/NanoGPT-Muyan/#tokenizer) · [在 Colab 写代码](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.ipynb) · [预览 Notebook](01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.ipynb)

## 课程目录

课程分为 4 个阶段，共 28 个主题。第一课有两份 Notebook，配套讲义和动画，后续章节列出了实验计划。

| 课次 | 阶段 | 动手实验 |
| --- | --- | --- |
| 01–10 | [手写 Transformer](01_transformer/README.md) | 训练分词器，把文本做成样本，再组装能预测下一个 token 的 GPT。 |
| 11–16 | [预训练与推理](02_pretraining_and_inference/README.md) | 用同一句话开头，比较训练前后的续写。 |
| 17–21 | [中训与指令微调](03_midtraining_and_sft/README.md) | 要求模型只用数字作答，分别检查算术和格式是否正确。 |
| 22–28 | [强化学习](04_reinforcement_learning/README.md) | 给同一道题的多个回答打分，对比强化学习和继续微调的答对率。 |

[训练数据怎么准备](data/README.md) · [交互动画目录](visualizations/README.md)

## [第一课 · 从文字到训练样本](01_transformer/01_tokenizer_and_dataset/README.md)

给 `hello world` 里的每个字符编个号。重复的字符共用一个编号，8 个编号就够了。现在把 `world` 换成 `世界`，第一个汉字该用哪个编号？

![从左到右给新字符编号，三个 l 都是 2，空格是 4](visualizations/tokenizer-preview.svg)

| 顺序 | 动手试试 | 写代码 |
| --- | --- | --- |
| [01 · 从字符到 8K 词表](01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/README.md) | 用两本中英文原著训练 8K 词表，再把 `hello 世界` 编码、解码，看看能否原样还原。 | [Notebook](01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.ipynb) · [Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.ipynb) |
| [02 · 构造训练样本](01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/README.md) | 把 `hell` 和 `ello` 上下对齐，再用同样的方法给两篇短文配上预测目标，组成第一批样本。 | [Notebook](01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/dataset.ipynb) · [Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/dataset.ipynb) |

[离线动画](visualizations/README.md) · [分词器课后阅读](01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/README.md#课后阅读) · [训练样本课后阅读](01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/README.md#课后阅读)

<details>
<summary>在本地运行 Notebook（可选）</summary>

推荐 Python 3.12，无需 GPU。字符练习和手算 BPE 只用标准库。训练和加载 8K 词表需要 `tokenizers==0.22.2`，组批用 PyTorch。使用 Colab 可以跳过本地安装。

首次下载仓库时运行以下命令。已有仓库可以直接进入项目目录。

```bash
git clone https://github.com/moka11moka/NanoGPT-Muyan.git
cd NanoGPT-Muyan
```

在项目根目录安装两节练习用到的依赖，启动 JupyterLab。

```bash
python -m pip install jupyterlab tokenizers==0.22.2 torch
python -m jupyterlab 01_transformer/01_tokenizer_and_dataset
```

打开 `01_character_tokenizer/tokenizer.ipynb`，用本地或下载的[两本公版书](data/README.md)训练词表。也可以直接打开 `02_next_token_dataset/dataset.ipynb`，加载仓库里的 [tokenizer.json](01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.json)，无需重新训练。

</details>
