# 02 · 构造训练样本

[第 1 课](../README.md) · [English](README.en.md)

**[在 Colab 写代码](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/dataset.ipynb)** · [Notebook](dataset.ipynb) · [动画 02 · 训练样本](../../../visualizations/tokenizer.html#dataset)

一段话已经能变成 ID 了，模型拿什么当答案？读到 `hel` 时，下一个字符是 `l`。再读一个 `l`，答案就变成了 `o`。把原文错开一位，每个位置都有了可以核对的答案。

先在纸上做 `hello`，再把两篇短文切成多行样本，每两行组成一批。第一批会得到两张 `[2, 4]` 的表，一张放输入，一张放目标。

先用[上一节](../01_character_tokenizer/README.md)的 **8 项字符表**。`h e l o 空格 w r d` 依次编号为 0 到 7。`hello` 对应 `[0, 1, 2, 2, 3]`。打开 Notebook，先运行准备格。可以直接使用给出的 ID，也可以粘贴自己写的词表和 `encode`。这部分只需要 Python。

## 1 · 一个单词能出几道题？

遮住表格最后两行。每次多读一个字符，先猜下一个字符，再核对它的 ID。

| 已经读到 | `h` | `he` | `hel` | `hell` |
| --- | --- | --- | --- | --- |
| 当前位置的输入 | h | e | l | l |
| 输入 ID | 0 | 1 | 2 | 2 |
| 下一个字符 | e | l | l | o |
| 目标 ID | 1 | 2 | 2 | 3 |

**动手写 `make_example(ids)`。** 返回两个等长列表 `x, y`。`x` 收集输入 ID，`y` 收集同一列的目标 ID。读完最后的 `o`，原文就结束了，所以 5 个字符只能出 4 道题。

```text
x    [0, 1, 2, 2]    hell
y    [1, 2, 2, 3]    ello
```

换成 `hello world`。先写出第 5 个目标和最后一个目标，再数一数这条样本能预测几次。

从 `hello` 去掉最后一个字符，得到输入 `hell`。去掉第一个字符，得到目标 `ello`。`hello world` 的两行各有 **10 个位置**，第 5 个目标是空格（ID 4），最后一个是 `d`（ID 7）。

## 2 · 换成两篇短文，怎样标出篇末？

第一篇仍是 `hello world`。第二篇改成 `hello 世界！12+05=17`，里面的中文和数字超出了 8 项字符表。现在用上一节保存的 **8,192 项字节级 BPE 词表**重新编码两篇短文。词表已包含 6 个特殊符号。不同词表里的同一个 ID 可能代表不同内容，别把刚才的字符 ID 拼进去。

- **课堂版**　从本节目录运行，默认用仓库里的 `../01_character_tokenizer/tokenizer.json`。下面的实测数字来自这份文件。
- **自己训练**　把路径改为 `../01_character_tokenizer/outputs/tokenizer.json`。沿用 8,192 项的设置。ID 和行数可能变化，按错位关系核对。
- **Colab**　先下载[课堂版 tokenizer.json](../01_character_tokenizer/tokenizer.json)，或下载上一节自己生成的 `outputs/tokenizer.json`。在 Colab 左侧点文件夹图标，上传到当前目录，文件名保持 `tokenizer.json`。没有文件也能完成字符练习。
- 读取词表需要 `tokenizers==0.22.2`。最后组批要用 PyTorch（`torch`），CPU 就能跑。缺包时在新代码格运行 `%pip install tokenizers==0.22.2 torch`，重启内核后从头运行。

下面的代码可以在本节目录依次运行。在 Colab 里把文件路径改为 `"tokenizer.json"`。想复用手写函数，可以在第 3 步直接用 `make_example(window)` 替换 `split_ids(window)`。

```python
from tokenizers import Tokenizer

bpe = Tokenizer.from_file("../01_character_tokenizer/tokenizer.json")
eos = bpe.token_to_id("<|endoftext|>")
pad = bpe.token_to_id("<|pad|>")
assert bpe.get_vocab_size() == 8192
assert eos is not None and pad is not None and eos != pad
```

分别编码两篇短文，先打印每篇的 ID，再手动加一个篇末标记 EOS（`<|endoftext|>`）。这份分词器不会自动加 EOS 或补齐用的 PAD（`<|pad|>`）。两篇拼好后，应该恰好有两个 EOS。

看第二篇末尾。数字逐位切开，所以 `1` 和 `7` 各占一格。最后一个 `7` 也有了预测目标，就是 EOS。

**动手试。** 先自己拼接两篇短文，再和下面的代码对照。解码时试试把 `skip_special_tokens` 改成 `True`。为什么文字里看不见篇末标记，ID 列表里却还有两个 EOS？

```python
documents = ["hello world", "hello 世界！12+05=17"]
stream = []
for text in documents:
    ids = bpe.encode(text, add_special_tokens=False).ids
    assert bpe.decode(ids) == text
    print(text, ids)
    stream.extend(ids)
    stream.append(eos)  # 每篇末尾只加一次

assert stream.count(eos) == len(documents)
print(bpe.decode(stream, skip_special_tokens=False))
print("stream =", stream)
```

**课堂版实测。** `hello world` 从 11 个字符变成 5 个 token。依次解码这 5 个 ID，会得到 `he`、`ll`、`o`、` wor`、`ld`。第四段开头有一个空格。第二篇有 14 个 token，加上两个 EOS，一共 `5 + 14 + 2 = 21` 个 ID。

EOS 告诉模型一篇结束了。这里把两篇连续拼接，所以第一个 EOS 的下一个目标是第二篇的首个 token。**EOS 不会自动屏蔽注意力**。同一个窗口里，第二篇仍能看到第一篇的前文。要隔开两篇，需要分开取样或单独限制注意力。

## 3 · 要预测 4 次，为什么要取 5 个 ID？

设每行放 `T = 4` 个输入。最后一个输入也要有答案，所以先取 `T + 1` 个 ID。回想 `hello` 的第五个字符 `o`，它就是第四道题的答案。

下表写的是在 `stream` 中的位置，从 0 开始。用这些位置去查具体的 ID。

| 窗口 | 取出的位置 | 输入 `x` | 目标 `y` |
| --- | --- | --- | --- |
| 第 1 个 | 0–4 | 0–3 | 1–4 |
| 第 2 个 | 4–8 | 4–7 | 5–8 |

每次起点前进 4 格，叫作步长（stride）。位置 4 先当上一行的最后一个答案，再当下一行的第一个输入。若前进 5 格，就漏掉了从位置 4 预测位置 5 的那道题。每行从自己的第一个输入开始读，模型不会自动接续上一行的上下文。

**如果最后只剩 3 个 ID 呢？** 单独取最后三个 token 做一次实验。`1`、`7`、EOS 只能出两道题。输入用 PAD 在右边补两格，对应的目标填 `-100`。后面用 `CrossEntropyLoss(ignore_index=-100)` 计算损失时会跳过这两格。EOS 是有效答案，照常计分。`-100` 只写进目标，不能拿去查词向量。

```python
def split_ids(ids):
    return ids[:-1], ids[1:]

T = 4

def make_row(window, width, pad_id):
    x, y = split_ids(window)
    missing = width - len(x)
    return x + [pad_id] * missing, y + [-100] * missing

rows = []
for start in range(0, len(stream) - 1, T):
    window = stream[start:start + T + 1]
    x, y = make_row(window, T, pad)
    rows.append((x, y))
    print(start, "x =", x, "y =", y)

if rows:
    # 另取最后 3 个 ID 观察补齐，不额外加入训练集。
    print("tail =", make_row(stream[-3:], T, pad))
    targets = [t for _, y in rows for t in y if t != -100]
    assert targets == stream[1:]
    assert targets[-1] == eos
    print("最后一个有效目标", targets[-1], bpe.id_to_token(targets[-1]))
```

课堂版的 21 个 ID 正好给出 20 个目标，每行 4 个，不需要补齐。单独跑一次 `make_row(stream[-3:], T, pad)` 才能看到补齐。输入是 `[22, 28, 1, 1]`，目标是 `[28, 0, -100, -100]`。这里 22 和 28 分别是数字 `1` 和 `7` 的 ID，0 代表 EOS，1 代表 PAD。

**检查有没有漏题。** 去掉所有 `-100`，逐行读出目标，应该刚好等于 `stream[1:]`。整串有 `N` 个 ID，就有 `N − 1` 个有效目标。最后一个是第二篇的 EOS，即使它后面还有补齐位置。

动手把步长从 `T` 临时改成 `T + 1`，观察哪条检查失败。对照表格找到漏掉的目标，再改回 `T`。

## 4 · 把两行一起交给模型

先试 `dataset[0]`。`Dataset` 的 `__getitem__` 按行号取出 `(x, y)`，把两个列表分别转成长度为 4 的整数张量。`__len__` 告诉我们一共有多少行。

再看 `next(iter(loader))`。`DataLoader` 一次取 `B = 2` 行，把输入叠在一起，再把目标叠在一起。`shuffle=False` 保留原顺序，方便和上面打印的前两行对照。

```python
import torch
from torch.utils.data import Dataset, DataLoader

class NextTokenDataset(Dataset):
    def __init__(self, rows):
        self.rows = rows

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, index):
        x, y = self.rows[index]
        return torch.tensor(x, dtype=torch.long), torch.tensor(y, dtype=torch.long)

B = 2
dataset = NextTokenDataset(rows)
print(len(dataset), dataset[0])
loader = DataLoader(dataset, batch_size=B, shuffle=False)
X, Y = next(iter(loader))
print("X", list(X.shape), X)
print("Y", list(Y.shape), Y)
assert X.shape == Y.shape == (B, T)
assert X[1, 0] == Y[0, -1]
print([list(x.shape) for x, _ in loader])
```

第一批的 `X` 和 `Y` 形状都是 **`[B, T] = [2, 4]`**，两行，每行四个位置。把 `Y[0, -1]` 和 `X[1, 0]` 圈出来，它们都取自位置 4。若样本行数是奇数，最后一批只有一行，形状是 `[1, 4]`。

### 对照课堂版的第一批

| 行 | 输入 `X` | 目标 `Y` |
| --- | --- | --- |
| 0 | `[337, 697, 84, 2881]` | `[697, 84, 2881, 997]` |
| 1 | `[997, 0, 337, 697]` | `[0, 337, 697, 84]` |

第 0 行最后要猜 `ld`（997）。第 1 行从 `ld` 开始，先猜篇末 EOS（0），再猜第二篇开头的 `he`（337）。两篇一共得到 5 行，三批的形状依次是 `[2, 4]`、`[2, 4]`、`[1, 4]`。最后一行的目标是 `[34, 22, 28, 0]`，最后一个答案正是 EOS。

## 带着这批数据去学 Embedding

把自己写的 `make_example` 和整理好的组批代码存到 [dataset.py](dataset.py)。重启内核，从头运行，并核对第一批和最后一个有效目标。

[下一课](../../README.md)把 `X` 中的每个 ID 换成一个长度为 `D` 的向量，形状从 `[B, T]` 变成 `[B, T, D]`。`Y` 仍是 `[B, T]`，留给损失函数。回想 `hello` 里的两个 `l`，它们查到同一行词向量。只看这个向量，能分清它们的位置吗？

## 课后阅读

- **博客**　[Karpathy · Character-Level Language Models](https://karpathy.github.io/2015/05/21/rnn-effectiveness/#character-level-language-models)。先看 `hello` 那张图。两次都读到 `l`，为什么第一次要猜 `l`，第二次却要猜 `o`？
- **源码**　[nanoGPT · get_batch](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/train.py#L116-L125)。只看最后两行。`x` 从 `i` 开始取，`y` 从 `i+1` 开始取。用 `hello` 试一次，正好得到 `hell` 和 `ello`。
- **官方文档**　[PyTorch · Automatic batching (default)](https://docs.pytorch.org/docs/2.8/data.html#automatic-batching-default)。接着看 Working with `collate_fn`。两条形状为 `[4]` 的输入怎样叠成 `[2, 4]`？
