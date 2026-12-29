# 02 · Build a next-token dataset

[Lesson 1](../README.en.md) · [中文](README.md)

**[Code in Colab](https://colab.research.google.com/github/moka11moka/NanoGPT-Muyan/blob/main/01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/dataset.en.ipynb)** · [Notebook](dataset.en.ipynb) · [Animation · 02](../../../visualizations/tokenizer.html#dataset-en)

Now that we have IDs, where do the answers come from? After `hel` comes `l`. Read one more `l` and the answer changes to `o`. Shift the text by one position and you have a target for every prediction.

Start with `hello` on paper. Then turn two short texts into rows of training examples and batch them in pairs. The first batch gives two tables of shape `[2, 4]`, one for inputs and one for targets.

Use the **eight character IDs** from the [previous section](../01_character_tokenizer/README.en.md). The characters `h e l o space w r d` have IDs 0 through 7 in that order. This gives `[0, 1, 2, 2, 3]` for `hello`. Run the notebook setup cell with the supplied IDs, or paste your vocabulary and `encode` there. This part needs only Python.

## 1 · How many predictions fit in one word?

Cover the last two rows. Read one more character at a time, guess what comes next, then check its ID.

| Prefix seen so far | `h` | `he` | `hel` | `hell` |
| --- | --- | --- | --- | --- |
| Current input | h | e | l | l |
| Input ID | 0 | 1 | 2 | 2 |
| Next character | e | l | l | o |
| Target ID | 1 | 2 | 2 | 3 |

**Write `make_example(ids)`.** Return two lists of equal length, `x, y`. Put input IDs in `x` and the corresponding target IDs in `y`. Nothing follows the final `o`, so five characters give four predictions.

```text
x    [0, 1, 2, 2]    hell
y    [1, 2, 2, 3]    ello
```

Try `hello world`. Work out the fifth and last targets, then count the predictions in this example.

For `hello`, drop the last ID for the input `hell` and the first for the target `ello`. With `hello world` each row has **10 positions**. The fifth target is a space (ID 4) and the last is `d` (ID 7).

## 2 · Where does each document end?

Keep `hello world` as the first document. For the second, try `hello 世界！12+05=17`. Our eight characters don’t cover the Chinese text and digits. Encode both documents from scratch with the previous section’s **8,192-entry byte-level BPE vocabulary**. That count includes six special tokens. The same ID can mean different things in different vocabularies, so keep the character IDs out of this stream.

- **Classroom version**　Run from this section’s folder. The examples below use the repository file `../01_character_tokenizer/tokenizer.json`.
- **Your own tokenizer**　Change the path to `../01_character_tokenizer/outputs/tokenizer.json`. Keep the 8,192-entry setting. The IDs and row count can change, so check the shift between inputs and targets.
- **Colab**　Download the [classroom tokenizer.json](../01_character_tokenizer/tokenizer.json) or your own `outputs/tokenizer.json` from the previous section. Click the folder icon on the left in Colab and upload it to the current directory as `tokenizer.json`. You can complete the character exercise without the file.
- Loading the file needs `tokenizers==0.22.2`. The final batching step uses PyTorch (`torch`) on CPU. For missing dependencies, run `%pip install tokenizers==0.22.2 torch` in a new cell, restart the kernel and run from the top.

Run the following blocks in order from this section’s folder. In Colab, set the file path to `"tokenizer.json"`. To reuse your own function, replace `split_ids(window)` with `make_example(window)` in step 3.

```python
from tokenizers import Tokenizer

bpe = Tokenizer.from_file("../01_character_tokenizer/tokenizer.json")
eos = bpe.token_to_id("<|endoftext|>")
pad = bpe.token_to_id("<|pad|>")
assert bpe.get_vocab_size() == 8192
assert eos is not None and pad is not None and eos != pad
```

Encode the documents separately. Print each list of IDs, then append one end-of-document token, EOS (`<|endoftext|>`), to each. This tokenizer adds neither EOS nor the padding token PAD (`<|pad|>`) automatically. You should see exactly two EOS tokens in the combined stream.

Look at the end of the second document. Each digit gets its own ID, so `1` and `7` take one position each. The last `7` now has a target, EOS.

**Try it.** Join the documents yourself, then compare your code with the example. Try setting `skip_special_tokens` to `True` when decoding. Why do both EOS tokens disappear from the text but stay in the ID list?

```python
documents = ["hello world", "hello 世界！12+05=17"]
stream = []
for text in documents:
    ids = bpe.encode(text, add_special_tokens=False).ids
    assert bpe.decode(ids) == text
    print(text, ids)
    stream.extend(ids)
    stream.append(eos)  # Once per document

assert stream.count(eos) == len(documents)
print(bpe.decode(stream, skip_special_tokens=False))
print("stream =", stream)
```

**Classroom result.** The 11 characters of `hello world` become five tokens. Decoding these IDs individually gives `he`, `ll`, `o`, ` wor` and `ld`. Notice the leading space in the fourth piece. The second document has 14 tokens. Adding two EOS tokens gives `5 + 14 + 2 = 21` IDs.

EOS marks the end of a document. In this continuous stream, the first EOS predicts the first token of the next document. **EOS does not mask attention.** Within one window, the second document can still attend to earlier text from the first. To isolate documents, sample them separately or restrict attention explicitly.

## 3 · Why take five IDs for four predictions?

Put `T = 4` inputs in each row. The last input needs a target too, so start with `T + 1` IDs. Recall the fifth character of `hello`. The `o` answers the fourth question.

The table shows zero-based **positions** in `stream`. Look up the actual IDs at these positions.

| Window | Positions read | Input `x` | Target `y` |
| --- | --- | --- | --- |
| First | 0–4 | 0–3 | 1–4 |
| Second | 4–8 | 4–7 | 5–8 |

Advance the start by four positions each time. This distance is the stride. Position 4 supplies the last answer in the first row and the first input in the second. A stride of five would skip the prediction from position 4 to position 5. Each row starts a fresh context, so the model cannot read the previous row.

**What if only three IDs remain?** Try the final three tokens in isolation. The tokens `1`, `7` and EOS give two predictions. Add two PADs on the right of the input and put `-100` in the corresponding target slots. Later, `CrossEntropyLoss(ignore_index=-100)` will skip those slots. EOS still counts. Only targets can contain `-100`, since it cannot index an embedding.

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
    # Use the last three IDs to show padding without adding an extra row.
    print("tail =", make_row(stream[-3:], T, pad))
    targets = [t for _, y in rows for t in y if t != -100]
    assert targets == stream[1:]
    assert targets[-1] == eos
    print("Last valid target", targets[-1], bpe.id_to_token(targets[-1]))
```

The classroom stream gives 20 targets from 21 IDs. Four per row divides evenly. To see padding, try `make_row(stream[-3:], T, pad)` on its own. It gives input `[22, 28, 1, 1]` and target `[28, 0, -100, -100]`. Here 22 and 28 stand for the digits `1` and `7`, 0 marks EOS and 1 marks PAD.

**Check for gaps.** Read the targets in order and skip every `-100`. You should recover exactly `stream[1:]`. A stream of `N` IDs gives `N − 1` valid targets. The last one is the second document’s EOS, even when padding follows it.

Temporarily change the stride from `T` to `T + 1`. Which check fails? Find the missing target in the table, then restore the stride to `T`.

## 4 · Send two rows to the model together

Start with `dataset[0]`. The `__getitem__` method of the `Dataset` looks up one pair `(x, y)` by row number and converts each list to an integer tensor of length four. The `__len__` method gives the row count.

Now look at `next(iter(loader))`. The `DataLoader` takes `B = 2` rows at a time, stacking inputs and targets separately. Set `shuffle=False` to compare the batch with the first two rows printed above.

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

Both `X` and `Y` have shape **`[B, T] = [2, 4]`** in the first batch, two rows of four positions each. Circle `Y[0, -1]` and `X[1, 0]`. Both came from position 4. An odd number of examples leaves a final batch of shape `[1, 4]`.

### Check the first batch with the classroom tokenizer

| Row | Input `X` | Target `Y` |
| --- | --- | --- |
| 0 | `[337, 697, 84, 2881]` | `[697, 84, 2881, 997]` |
| 1 | `[997, 0, 337, 697]` | `[0, 337, 697, 84]` |

The last target in row 0 is `ld` (997). Row 1 starts with `ld`, predicts EOS (0), then predicts `he` (337), the start of the second document. Five rows give three batches of shapes `[2, 4]`, `[2, 4]` and `[1, 4]`. The final row’s targets are `[34, 22, 28, 0]`, ending with EOS.

## Bring this batch to the embeddings lesson

Save your `make_example` and batching code in [dataset.py](dataset.py). Restart the kernel, run from the top and check the first batch and the last valid target.

In the [next lesson](../../README.en.md), replace every ID in `X` with a vector of length `D`. The shape changes from `[B, T]` to `[B, T, D]`. Keep `Y` at `[B, T]` for the loss. Both occurrences of `l` in `hello` look up the same vector. Can you tell their positions apart from that vector alone?

## Further reading

- **Blog**　[Karpathy · Character-Level Language Models](https://karpathy.github.io/2015/05/21/rnn-effectiveness/#character-level-language-models) — Start with the `hello` diagram. Both prefixes end in `l`. Why should the next character be `l` after `hel` but `o` after `hell`?
- **Code**　[nanoGPT · get_batch](https://github.com/karpathy/nanoGPT/blob/3adf61e154c3fe3fca428ad6bc3818b27a3b8291/train.py#L116-L125) — Look at the last two lines of the excerpt. The input `x` starts at `i` and the target `y` at `i+1`. Try it on `hello` to get `hell` and `ello`.
- **Docs**　[PyTorch · Automatic batching (default)](https://docs.pytorch.org/docs/2.8/data.html#automatic-batching-default) — Continue to Working with `collate_fn`. How do two `[4]` inputs become a `[2, 4]` batch?
