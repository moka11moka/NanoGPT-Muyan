# 01 · 从字符到 8K 词表

[第 1 课](../README.md) · [English](README.en.md)

**[在 Colab 写代码](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.ipynb)** · [Notebook](tokenizer.ipynb) · [动画 01 · 从字符到 8K 词表](../../../visualizations/tokenizer.html#tokenizer)

先用一句话写出能还原空格的分词器。把 `world` 换成 `世界`，亲眼看看它在哪里卡住，再自己训练能处理两种语言的 **8,192 项词表**。

## 同一个字母出现两次，要给几个编号？

`hello world` 有 11 个字符，为什么只需要 8 个编号？在 Notebook 里写完下面四格，每写完一格按 **Shift + Enter** 核对结果。

**1. 切分文本。** 按空白切会得到 `hello` 和 `world` 两个词，中间的空格丢了。把切出来交给模型的每个单位叫作 **token**。先让每个字符算一个 token，空格也占一格。表里的 `␠` 代表一个普通空格。

**2. 建词表。** 从左到右读，第一次见到的字符从 0 开始依次编号，用字典 `stoi` 记下来。动画播到第二个 `l` 时暂停，看看它连到了哪一格。

| 字符 | h | e | l | o | ␠ | w | r | d |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ID | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |

**3. 编码。** 写 `encode(text)`，用同一张词表处理下面三行。如果 `world` 的第一个编号是 0，检查每次编码时有没有重新建表。

```text
hello        → [0, 1, 2, 2, 3]
world        → [5, 3, 6, 2, 7]
hello world  → [0, 1, 2, 2, 3, 4, 5, 3, 6, 2, 7]
```

**4. 解码。** 写 `decode(ids)`。分别试试 `hello  world`（中间两个空格）、`lol` 和空字符串，检查 `decode(encode(text)) == text` 是否都成立。

把这两个函数和词表整理到 [tokenizer.py](tokenizer.py)，重新导入试一次。接下来把输入换成 `hello 世界`。

## 字符表里没有「世」，怎么办？

查到 `世` 就停了。现在随手给它一个新编号，以后模型的词嵌入表里也没有对应的行。换一个角度，电脑本来就能把任意一段文字写成字节。

```python
data = "世界".encode("utf-8")
print(list(data))              # [228, 184, 150, 231, 149, 140]
assert data.decode("utf-8") == "世界"
```

把 **256 种字节**都纳入词表，生字就能拆开表示了。上面的数是字节值，训练器会为它们分配 ID。可两个字要占 6 个位置。如果「世界」经常挨着出现，能不能只占一个位置？

**先划边界，再学合并。** 看 `hello 世界！12+05=17`。我们希望「世界」有机会合并，又希望做算术时能一位一位地读 `05`。这就需要**预分词**。在 Notebook 里用 `%pip install tokenizers==0.22.2` 安装依赖，先用 `Digits(individual_digits=True)` 把数字逐位分开，再用 `ByteLevel(add_prefix_space=False)` 处理其余文本。把每段的起止位置映射回原文，会看到下面的结果。

```text
['hello', ' 世界', '！', '1', '2', '+', '0', '5', '=', '1', '7']
```

`' 世界'` 前的空格还在。BPE 只能在各段内部合并，不能跨过数字之间的边界。去掉 `Digits` 再跑，`05` 会落进同一段。能否真的合成一个 token，取决于接下来学到了什么。

## BPE 在段内怎么选？

取三个已经切好的片段 `hello`、`hello`、`help`。先用英文手算，因为这里每个字母刚好是一个字节。两个 `hello` 都要数，段尾和下一段开头不能凑成一对。

| 当前的三个片段 | 出现最多的相邻对 | 替换后发生了什么 |
| --- | --- | --- |
| `h e l l o` × 2，`h e l p` | `h + e` 和 `e + l` 各 3 次 | 练习中并列选先看到的 `h + e`，得到 `he` |
| `he l l o` × 2，`he l p` | `he + l` 共 3 次 | 原来的 `e + l` 已经消失，得到 `hel` |
| `hel l o` × 2，`hel p` | `hel + l` 和 `l + o` 各 2 次 | 先暂停。按同样规则，你会选哪一对？ |

这就是**字节对编码（BPE）**的训练过程。每轮统计相邻对，选最高频的一对，从左向右替换不重叠的匹配，再重新统计。用 `aaaa` 验证一下，可以数出 3 对 `aa`，但一轮只能替换 2 处。

**编码新词还要重新数吗？** 只用前两条规则，`helmet` 先变成 `he l m e t`，再变成 `hel m e t`。顺序也要保存。假设 `ab` 和 `bc` 都在词表里，输入 `abc` 时先合 `bc` 得到 `a bc`，先合 `ab` 得到 `ab c`。Notebook 里可以手写计数和替换，交换规则再核对。

## 从三个短词到一张 8K 词表

学会一次合并，词表就多一项。一直合并下去，表要建多大才合适？先拿 8K 做一次实验，后面再用相同的文本试试减半和翻倍的代价。

**8K 怎么分？** 这里的 K 按 1,024 算。先给 6 个特殊符号留位置，再放入 256 种字节，最多还能学 `8,192 − 6 − 256 = 7,930` 次合并。

| ID | 符号 | 什么时候用 |
| --- | --- | --- |
| 0 | `<\|endoftext\|>` | EOS，下一节手动加在每篇末尾 |
| 1 | `<\|pad\|>` | PAD，补齐短样本 |
| 2、3 | `<\|im_start\|>`、`<\|im_end\|>` | 留给后面的对话起止标记 |
| 4、5 | `<think>`、`</think>` | 留给后面的推理片段 |

注册符号只是分配 ID。编码普通文本时不会自动在结尾加 EOS。`vocab_size` 是上限，`min_frequency=2` 表示相邻对至少出现两次才能合并。只用前面的三个短词，很快就没有可合并的对了。

**用什么训练？** 取 Project Gutenberg 的[《西遊記》](https://www.gutenberg.org/ebooks/23962)和 [Alice’s Adventures in Wonderland](https://www.gutenberg.org/ebooks/11)。第一次运行会下载两份 UTF-8 文本。离线时把 [pg23962.txt](https://www.gutenberg.org/cache/epub/23962/pg23962.txt) 与 [pg11.txt](https://www.gutenberg.org/cache/epub/11/pg11.txt) 放在运行目录的 `outputs/books/` 下。使用或分发前请核对所在地的版权要求。

**先留出没见过的段落。** 去掉书头书尾，按空行分段。中文行内换行直接拼回去，英文换行补一个空格。过滤短于 40 个字符的段落，完全相同的段落只留一次。对每段的 UTF-8 字节计算 SHA-256，把结果转成整数。除以 10 余 0 的段落留作验证，其余拿来训练。这样重跑时同一段总在同一侧。

为什么现在就分？如果训练合并规则时偷看了验证段落，后面再统计它有多短，就测不出新文本上的表现了。课堂版得到 **3,087 段训练文本，中文 281 段、英文 73 段验证文本**。同一本书的其他段落仍可能很相似，这个实验只比较两本书上的压缩效果。

**检查训练结果。** Notebook 的 `fit(8192)` 用 `BpeTrainer` 在训练段落上学习规则，保存完整分词器，再从 `outputs/tokenizer.json` 加载。课堂版确实学到了 7,930 次合并。双空格、空串、中文和 emoji 都能原样还原。`🌍` 的四个字节需要一起解码，逐个解码会看到替换字符。

| 原文 | 课堂版的切法 | ID |
| --- | --- | --- |
| `hello world` | `he · ll · o · ␠wor · ld` | `337, 697, 84, 2881, 997` |
| `hello 世界！12+05=17` | `he · ll · o · ␠ · 世界 · ！ · 1 · 2 · + · 0 · 5 · = · 1 · 7` | `337, 697, 84, 226, 4741, 579, 22, 23, 16, 21, 26, 34, 22, 28` |

**追一下「世界」的 ID 是怎么来的。** 先别急着换词表。最开始见过的 `[228, 184, 150, 231, 149, 140]` 是 UTF-8 字节值。训练器把这六个字节映射到自己的六个 ID。只挑能在「世界」里用上的规则，看看它们怎样把六格变回一格。

| 课堂版规则序号 | 这一步合并哪一对 | 剩余 ID |
| --- | --- | --- |
| 尚未合并 | 每个字节单独查表 | `166, 122, 250, 169, 249, 240` |
| 4 | `166 + 122` | `265, 250, 169, 249, 240` |
| 149 | `169 + 249` | `265, 250, 410, 240` |
| 839 | `265 + 250` | `1100, 410, 240` |
| 840 | `410 + 240` | `1100, 1101` |
| 4,480 | `1100 + 1101` | `4741` |

最后一步才把「世」和「界」合在一起。课堂版前 262 个位置已经分配，合并规则从 1 开始数，ID 从 0 开始数，所以第 4,480 条规则新增的 ID 恰好是 `262 + 4,480 − 1 = 4,741`。

**既然能合并，为什么不继续到 16K？** 固定语料、划分、预分词和最低频次，只改变词表上限。对同一批验证段落计数，不另加 EOS。这里是[课堂版实测记录](vocab_report.json)。

| 词表 | 中文 token | 英文 token | 合计 | 一张 256 维词嵌入表的参数量 |
| --- | ---: | ---: | ---: | ---: |
| 4,096 | 60,217 | 6,556 | 66,773 | 1,048,576 |
| **8,192** | **53,620** | **5,652** | **59,272** | **2,097,152** |
| 16,384 | 48,763 | 4,984 | 53,747 | 4,194,304 |

从 4K 到 8K，少了 **7,501** 个 token。再翻一倍，少了 **5,525** 个，词嵌入表却再多 2,097,152 个参数。若输出层与输入共享权重，这张表只存一份。输出层仍要为每个位置给出整个词表的分数。

**本课选 8K 做起点。** 这两本书以中文为主，无法代表正式预训练的语料。正式训练前，按真实的中文、英文、代码和数学比例重做对照。也可以加载候选开源分词器，关闭自动添加特殊符号，用同一批文本测长度、还原和模型开销。相同的词表大小不能保证 ID 一致。要复用已有模型权重，就要对齐它的分词器和特殊 ID。

[02 · 构造训练样本](../02_next_token_dataset/README.md) 会先用字符版 `hello` 解释目标从哪来，再用上面两行真实 ID 组批。可以直接用[课堂版分词器](tokenizer.json)，也可以换成自己训练的 `outputs/tokenizer.json`。换词表时，两篇都要重新编码。

## 课后阅读

- **博客**　[Karpathy · Character-Level Language Models](https://karpathy.github.io/2015/05/21/rnn-effectiveness/#character-level-language-models)。看 `hello` 那张图。两个 `l` 出现的位置不同，为什么用同一个编号？
- **教程**　[Hugging Face · 字节对编码（BPE）](https://huggingface.co/learn/llm-course/zh-CN/chapter6/5)。跟着 `hug`、`pug` 和 `hugs` 的例子数一遍，看看为什么先合并 `u` 和 `g`。
- **实作**　[Hugging Face · 模块化构建 tokenizer](https://huggingface.co/learn/llm-course/zh-CN/chapter6/8)。看「从头开始构建 BPE tokenizer」，找出预分词器和解码器分别做了什么。
- **文档**　[Tokenizers · Pre-tokenizers](https://huggingface.co/docs/tokenizers/v0.22.2/en/api/pre-tokenizers)。看 `Digits`、`Sequence` 和 `ByteLevel`。为什么能保留前导零，又不用给每个整数分配 ID？
- **文档**　[Tokenizers · BpeTrainer](https://huggingface.co/docs/tokenizers/v0.22.2/api/trainers)。对照 `vocab_size`、`min_frequency`、`initial_alphabet` 和 `special_tokens`。哪两组条目会先占用预算？
- **源码**　[nanoGPT · prepare.py](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/data/shakespeare_char/prepare.py#L23-L35)。对照 `stoi` 和 `itos`。nanoGPT 先给字符排序，本课按第一次出现的顺序编号。同一个字母在两张表里的 ID 可以不同。

### 选读 · 从子词到字节

- **论文**　[Sennrich 等（2016）· Neural Machine Translation of Rare Words with Subword Units](https://aclanthology.org/P16-1162.pdf#page=3)。读 PDF 第 3 页的 3.2 节和第 4 页的算法 1。遇到词表里没有的生词，能不能把它拆成几个见过的片段？
- **论文**　[Radford 等（2019）· Language Models are Unsupervised Multitask Learners](https://cdn.openai.com/better-language-models/language_models_are_unsupervised_multitask_learners.pdf#page=4)。读 GPT-2 报告第 2.2 节。手写字符表遇到大写 `H` 就停了，GPT-2 从 256 种字节值开始建表，为什么就能处理它？
