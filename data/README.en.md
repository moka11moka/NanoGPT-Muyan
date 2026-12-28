# Preparing the training data

[中文](README.md) · [Project home](../README.en.md)

The [first exercise](../01_transformer/01_tokenizer_and_dataset/README.en.md) uses just `hello world` to check tokenization and decoding. Save unseen text for evaluating a trained model.

| Task | Start with | What to check |
| --- | --- | --- |
| Character tokenization | Give the eight distinct characters in `hello world` IDs in order of first appearance. | Reuse that vocabulary for `hello`, `world` and `hello  world`. The last example has two spaces. Both should survive decoding. |
| Continue a story | Write a few short passages or sample a few stories from [TinyStories](https://huggingface.co/datasets/roneneldan/TinyStories). | Remove duplicates and split whole stories into training and validation sets before tokenizing or chunking them. |
| Answer arithmetic questions | Generate expressions and check the answers with a program. | Split the expressions before writing prompts. Keep “What is 12 plus 5?” and “Find the sum of 12 and 5” in the same split. |

Keep source files in `data/raw/` and processed files in `data/processed/`. Git ignores both directories. Record the source, version, sample count, split rule, and random seed so others can recreate the dataset.
