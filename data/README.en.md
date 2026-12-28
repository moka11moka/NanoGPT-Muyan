# Preparing the training data

[中文](README.md) · [Project home](../README.en.md)

The [first exercise](../01_transformer/01_tokenizer_and_dataset/README.en.md) uses only digits and a vertical bar. All you need is Python 3.12. There's nothing to download.

| Task | Start with | What to hold out |
| --- | --- | --- |
| Copy two digits | Generate all 90 ordered pairs of distinct digits from 0 to 9. Keep leading zeros. | Reserve the 20 pairs whose digits differ by 4 or 6 for testing. Train on the other 70. Both 37 and 73 belong in the test set. |
| Continue a story | Write a few short passages or sample a few stories from [TinyStories](https://huggingface.co/datasets/roneneldan/TinyStories). | Remove duplicates and split whole stories into training and validation sets before tokenizing or chunking them. |
| Answer arithmetic questions | Generate expressions and check the answers with a program. | Split the expressions before writing prompts. Keep “What is 12 plus 5?” and “Find the sum of 12 and 5” in the same split. |

Keep source files in `data/raw/` and processed files in `data/processed/`. Git ignores both directories. Record the source, version, sample count, split rule, and random seed so others can recreate the dataset.
