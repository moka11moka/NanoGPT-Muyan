# Preparing the training data

[中文](README.md) · [Project home](../README.en.md)

## Lesson 1 · Train a tokenizer on two books

`hello world` gives us eight distinct characters. To find out which pieces often occur together in Chinese and English, the [first notebook](../01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.en.ipynb) learns merge rules from two public-domain books.

Run the notebook from its own directory. The first training run downloads missing files from Project Gutenberg. You can also download the UTF-8 text files yourself and put them in the locations below.

| Book | Path relative to the notebook |
| --- | --- |
| [西遊記 (Journey to the West)](https://www.gutenberg.org/cache/epub/23962/pg23962.txt) | `outputs/books/pg23962.txt` |
| [Alice’s Adventures in Wonderland](https://www.gutenberg.org/cache/epub/11/pg11.txt) | `outputs/books/pg11.txt` |

Clean the text and remove duplicate paragraphs by exact match. For each paragraph, take the SHA-256 digest of its UTF-8 bytes and read it as an integer. Reserve the paragraph for validation if that integer is divisible by 10. Use the rest for training. An identical paragraph always goes into the same split.

**Is a larger vocabulary always better?** Train 4K, 8K and 16K vocabularies on the same training paragraphs. Compare token counts on the same validation text and count the extra embedding parameters. The [class report](../01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/vocab_report.json) lists source checksums, paragraph counts and the three sets of results.

Your run writes the 8K tokenizer and report to `outputs/tokenizer.json` and `outputs/vocab_report.json`. In [part 2](../01_transformer/01_tokenizer_and_dataset/02_next_token_dataset/README.en.md), load the [bundled tokenizer.json](../01_transformer/01_tokenizer_and_dataset/01_character_tokenizer/tokenizer.json) from the part 1 directory so everyone can check the same IDs. You can start part 2 without downloading either book.

## Lesson 14 · Prepare a corpus for pretraining

In lesson 1 you built a batch from two short texts. When you scale up to a collection of stories, how can you keep validation examples out of the training set?

| Task | Start with | What to check |
| --- | --- | --- |
| Continue a story | Write a few short passages or sample a few stories from [TinyStories](https://huggingface.co/datasets/roneneldan/TinyStories). | Remove duplicates and split whole stories into training and validation sets before tokenizing or chunking them. |
| Answer arithmetic questions | Generate expressions and check the answers with a program. | Split the expressions before writing prompts. Keep “What is 12 plus 5?” and “Find the sum of 12 and 5” in the same split. |

Keep pretraining sources in `data/raw/` and processed files in `data/processed/`. Git ignores both directories and the `outputs/` folder from lesson 1. Record the sources, versions, proportions, sample counts, split rules and random seed so others can reproduce the experiment.

[Back to pretraining and inference](../02_pretraining_and_inference/README.en.md)
