# NanoGPT-Muyan

中文 · [English](README.en.md)

从零手写一个小型 GPT，训练它续写短文、按指令答题，再用程序给答案打分，让模型从反馈中学习。

**[开始第一课](01_transformer/01_tokenizer_and_dataset/README.md)** · [在 Colab 写代码](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/tokenizer.ipynb) · [预览 Notebook](01_transformer/01_tokenizer_and_dataset/tokenizer.ipynb)

## 课程目录

课程分为 4 个阶段，共 28 个主题。第一课有讲义、动画和编程练习，后续章节列出了实验计划。

| 课次 | 阶段 | 动手实验 |
| --- | --- | --- |
| 01–10 | [手写 Transformer](01_transformer/README.md) | 从分词到组装 GPT，比较模型读到 `hel` 和 `hell` 时的预测。 |
| 11–16 | [预训练与推理](02_pretraining_and_inference/README.md) | 用同一句话开头，比较训练前后的续写。 |
| 17–21 | [中训与指令微调](03_midtraining_and_sft/README.md) | 要求模型只用数字作答，分别检查算术和格式是否正确。 |
| 22–28 | [强化学习](04_reinforcement_learning/README.md) | 给同一道题的多个回答打分，对比强化学习和继续微调的答对率。 |

[训练数据怎么准备](data/README.md) · [交互动画目录](visualizations/README.md)

## 第一课 · 手写分词器

`hello world` 有 11 个字符，为什么只需要 8 个不同的编号？

![从左到右给新字符编号，三个 l 都是 2，空格是 4](visualizations/tokenizer-preview.svg)

1. 下载[分词动画](visualizations/tokenizer.html)，双击打开。在两个单词之间多加一个空格，看看编号序列怎么变。
2. 在 Notebook 的 5 个代码格里依次练习切分、建词表、编码、解码和构造训练样本。每写完一格，按 `Shift + Enter` 核对结果。
3. 把词表、`encode` 和 `decode` 写进 [tokenizer.py](01_transformer/01_tokenizer_and_dataset/tokenizer.py)。重新导入这两个函数，检查 `hello  world` 编码再解码后是否保留了两个空格。

[课后阅读](01_transformer/01_tokenizer_and_dataset/README.md#课后阅读)里有 Karpathy 的图解、nanoGPT 源码和 BPE、GPT-2 论文选读。

<details>
<summary>在本地运行 Notebook（可选）</summary>

推荐使用 Python 3.12。第一课只用标准库，无需 GPU。使用 Colab 可以跳过本地安装。

首次下载仓库时运行以下命令。已有仓库可以直接进入项目目录。

```bash
git clone https://github.com/moka11moka/NanoGPT-Muyan.git
cd NanoGPT-Muyan
```

在项目根目录启动 JupyterLab。如果已经安装，可以跳过第一行。

```bash
python -m pip install jupyterlab
python -m jupyterlab 01_transformer/01_tokenizer_and_dataset/tokenizer.ipynb
```

</details>
