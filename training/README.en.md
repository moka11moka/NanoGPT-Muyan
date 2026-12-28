# How did the model miss one more question as loss went down?

[Home](../README.en.md) · [中文](README.md)

On the same 100 validation questions, one run passed 97 at step 550 and 96 at step 575. Open the question review (逐题评测), select step 575 and choose the regression filter (由对变错).

| Prompt | Reference | Step 550 | Step 575 |
| --- | --- | --- | --- |
| `02+02=` | 4 | 4 | 8 |

Validation loss fell from 0.0421 to 0.0398. Loss measures how much probability the model gives each correct character when it sees the correct prefix. The pass rate measures whether it can generate a complete answer on its own. Improvements on other questions can outweigh a single regression.

These numbers come from one CPU run. A different environment, seed or configuration may produce different errors.

## Run the experiment

Open two terminals at the repository root in the same Python environment. We recommend Python 3.12. Skip installation if PyTorch 2.x is already available. The dashboard uses the Python standard library. The training script generates all data locally.

**Terminal 1**　Keep the monitor running. If the page does not open automatically, open `runs/dashboard.html` in your browser.

```bash
python -m training.dashboard --open
```

**Terminal 2**　Triple the peak learning rate for the second run. Keep initialization, sampling order, validation questions and training budget fixed. For a single experiment, just run the second training command after installation.

```bash
python -m pip install -r training/requirements.txt
python -m training.train --name baseline --lr 0.001 --eval-every 25
python -m training.train --name higher-lr --lr 0.003 --eval-every 25
```

Defaults are one CPU thread, 600 steps, batch size 64 and seed 42. Omit `--name` to generate a unique name. Training refuses to overwrite an existing run. Select `--device mps` or `--device cuda` if available.

Compare validation pass rates (验证通过率). Switch the horizontal axis to Tokens to compare equal training budgets. Click a curve to inspect the nearest evaluation for that run. Drag the slider to revisit earlier answers. Lines connect measured values.

## What does the model see?

The [dataset script](data.py) enumerates pairs of integers from 0 to 49. It groups unordered pairs, shuffles them with seed 2026 and then splits the groups. Both `12+05` and `05+12` belong to the same group. The dataset version is `addition-00-49-v1`.

| Split | Size | Use |
| --- | ---: | --- |
| Training | 2,109 | 1,075 groups, adding swapped operands for unequal pairs. Only these examples update the model |
| Validation | 100 | Evaluate at step zero, each evaluation interval and the final step. Select weights using this split |
| Test | 100 | Score a chosen checkpoint explicitly after model selection. Keep these questions out of tuning |

The prompt is `12+05=`. Targets are `17` and a newline. Each character is one token. The 13 entries are the ten digits, `+`, `=` and newline. Only the answer and newline contribute to loss. The prompt and padding are masked.

The randomly initialized [GPT](model.py) has two layers, four heads, width 64 and 102,272 parameters. AdamW uses gradient clipping at norm 1. After 20 linear warmup steps, cosine decay reaches 10% of the peak at step 600 and stays there. Changing the total step count preserves the earlier schedule.

## Reading the metrics

| Metric | Definition |
| --- | --- |
| Numeric accuracy | Generate up to three characters with greedy decoding once per question. Compare digits before the first newline by value. For a target of 7, `07` has the right value |
| Format accuracy | One or two digits, no extra leading zeros, terminated by a newline. Even an incorrect `8` followed by a newline can pass this check |
| Pass rate | Fraction of questions that pass both checks |
| Loss, perplexity, token accuracy | Condition on the correct prefix. Average cross-entropy over answer and newline tokens only. Exponentiate to get perplexity. Accuracy uses the most likely character at each scored position |
| Training throughput and step time | Divide processed positions, including prompts and padding, by training seconds per logging interval. Time sampling, forward, backward, clipping and optimizer updates. Exclude evaluation, logging and saves |
| Inference latency | Single request, fixed `12+05=` prompt, six input and three output tokens, no early stopping or KV cache. Warm up three times, then time 20 requests. Report median time to first token and P50/P95 total generation time. Exclude tokenization and network |
| Decode throughput | Divide the 40 tokens after the first tokens of those 20 requests by their total decoding time. Synchronize accelerators at timing boundaries |

Training logs appear every ten steps by default and at each evaluation. Evaluation runs every 50 steps by default, or 25 in the example. Evaluation and timing pause training, so running them more often increases wall time. This exercise measures short addition prompts. Its results do not establish general math ability or long-context serving speed.

## Select, test and resume

`best.pt` holds the lowest validation loss so far. `last.pt` holds the latest completed evaluation. Predictions survive for all evaluations, but only these two sets of weights are saved. Choose your checkpoint before inspecting the test set.

```bash
python -m training.train --name higher-lr --test best
python -m training.dashboard --export runs/report.html
```

The test result appears under 逐题评测 → 测试集 and 实验配置, separate from the validation curves. The standalone HTML includes configuration and individual predictions for all experiments in the directory. The live page checks local data every second. Stopping the monitor leaves training running.

Resume a separate experiment from its `last.pt`. The target below is 900 total steps. Reloading restores the model, optimizer, sampler and configuration, and trims any records written beyond the saved step.

```bash
python -m training.train --name baseline --resume --steps 900
python -m unittest discover -v
```

## Using the monitor in later lessons

Both commands accept `--runs-dir`. Each run has a `run.json` with configuration, status and restarts, a `metrics.jsonl` with one line per logged step, and separate `test-STEP.json` reports. The monitor reads only those records.

| Stage | Before training | During and after training |
| --- | --- | --- |
| Story pretraining | Deduplicate and split documents, verify causal masking and overfit a few sentences | Track validation loss and perplexity, compare completions on fixed prompts and check that reloading preserves predictions |
| Mid-training and SFT | Inspect target masks. Reserve both arithmetic and original text examples | Monitor pass rate, format accuracy and original validation loss to detect forgetting |
| Reinforcement learning | Test the grader with multiple answers, empty outputs and malformed responses | Separate training rewards from held-out pass rates. Track KL, all-pass and all-fail groups, rollout time and update time |

The runnable experiment covers addition. To use the monitor on a new task, follow [train.py](train.py) and pass training, validation and timing results to [RunLog](runlog.py). Supply task-specific [evaluation functions](evaluation.py) and register new metrics in the dashboard.
