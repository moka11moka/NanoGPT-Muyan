"""Train and evaluate the miniature GPT with python -m training.train."""

import argparse
from datetime import datetime
import math
from pathlib import Path
import re
from time import perf_counter

import torch
from torch.nn import functional as F

from . import data, evaluation, runlog
from .model import GPT


def learning_rate(step, peak):
    # A fixed schedule means extending a run never changes the earlier updates.
    if step <= 20:
        return peak * step / 20
    progress = min(1.0, (step - 20) / (600 - 20))
    return peak * (0.1 + 0.45 * (1 + math.cos(math.pi * progress)))


def train_interval(model, optimizer, sampler, xy, config, start, end):
    """Time only updates (start, end]. Average loss over scored tokens."""
    x, y = xy
    model.train()
    loss_sum = norm_sum = n_targets = lr_sum = 0
    evaluation.synchronize(x.device)
    begin = perf_counter()
    for step in range(start + 1, end + 1):
        rows = torch.randint(len(x), (config["batch_size"],), generator=sampler).to(x.device)
        targets = y[rows].flatten()
        lr = learning_rate(step, config["lr"])
        optimizer.param_groups[0]["lr"] = lr
        optimizer.zero_grad(set_to_none=True)
        logits = model(x[rows]).flatten(0, 1)
        loss = F.cross_entropy(logits, targets, ignore_index=-100)
        loss.backward()
        norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
        optimizer.step()

        count = targets.ne(-100).sum()
        loss_sum = loss_sum + loss.detach() * count
        n_targets = n_targets + count
        norm_sum = norm_sum + norm
        lr_sum += lr

    evaluation.synchronize(x.device)
    elapsed = perf_counter() - begin
    steps = end - start
    return {
        "loss": (loss_sum / n_targets).item(),
        "grad_norm": norm_sum.item() / steps,
        "lr": lr_sum / steps,
        "train_tps": steps * config["batch_size"] * x.size(1) / elapsed,
        "step_ms": elapsed * 1000 / steps,
    }


def save(path, state):
    # A partial write must never replace a usable checkpoint.
    temp = path.with_suffix(".tmp")
    torch.save(state, temp)
    temp.replace(path)


def train(model, config, splits, run_dir, checkpoint):
    optimizer = torch.optim.AdamW(model.parameters(), lr=config["lr"])
    sampler = torch.Generator().manual_seed(config["seed"])
    xy = data.batch(splits["train"], config["device"])
    best_loss, best_step = math.inf, None
    resume_step = None
    if checkpoint:
        optimizer.load_state_dict(checkpoint["optimizer"])
        sampler.set_state(checkpoint["sampler"])
        best_loss = checkpoint["best_loss"]
        best_step = checkpoint["best_step"]
        resume_step = checkpoint["step"]
        if config["steps"] <= resume_step:
            raise ValueError(f"--steps must be greater than the saved step ({resume_step})")

    with runlog.RunLog(run_dir, config, resume_step) as log:
        if checkpoint and resume_step == best_step:
            # Recover if interrupted between the two atomic replacements below.
            save(run_dir / "best.pt", checkpoint)
        previous = resume_step or 0
        first = 0 if resume_step is None else resume_step + 1
        for step in range(first, config["steps"] + 1):
            validate = step % config["eval_every"] == 0 or step == config["steps"]
            if not validate and step % config["log_every"]:
                continue
            metrics = val = bench = None
            if step:
                metrics = train_interval(model, optimizer, sampler, xy, config, previous, step)
            previous = step
            if validate:
                model.eval()
                val = evaluation.evaluate(model, splits["val"])
                bench = evaluation.benchmark(model)
            tokens = step * config["batch_size"] * data.BLOCK_SIZE
            log.record(step, tokens, train=metrics, val=val, bench=bench)
            if validate:
                if val["loss"] < best_loss:
                    best_loss, best_step = val["loss"], step
                state = {
                    "config": config, "step": step, "tokens": tokens,
                    "best_loss": best_loss, "best_step": best_step,
                    "model": model.state_dict(), "optimizer": optimizer.state_dict(),
                    "sampler": sampler.get_state(),
                }
                save(run_dir / "last.pt", state)
                if step == best_step:
                    save(run_dir / "best.pt", state)
                print(f"step {step:4d}  val loss {val['loss']:.4f}  "
                      f"joint {val['joint_acc']:.1%}  best step {best_step}", flush=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs-dir", type=Path, default=Path("runs"))
    parser.add_argument("--name")
    parser.add_argument("--steps", type=int, help="total training steps (default 600)")
    parser.add_argument("--eval-every", type=int, help="validation interval (default 50)")
    parser.add_argument("--log-every", type=int, help="training log interval (default 10)")
    parser.add_argument("--batch-size", type=int, help="examples per batch (default 64)")
    parser.add_argument("--lr", type=float, help="peak learning rate (default 0.003)")
    parser.add_argument("--seed", type=int, help="model and sampler seed (default 42)")
    parser.add_argument("--device", choices=("cpu", "cuda", "mps"), help="default cpu")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--resume", action="store_true", help="continue from last.pt")
    mode.add_argument("--test", choices=("best", "last"), help="score a checkpoint on the test set")
    args = parser.parse_args(argv)
    if (args.resume or args.test) and not args.name:
        parser.error("--resume and --test require --name")
    if args.name is not None and not re.fullmatch(r"[\w-]+", args.name):
        parser.error("--name must contain only letters, numbers, underscores and hyphens")
    name = args.name or datetime.now().strftime("run-%Y%m%d-%H%M%S-%f")
    run_dir = args.runs_dir / name
    if not (args.resume or args.test) and run_dir.exists():
        parser.error(f"{run_dir} already exists. Use a new --name or --resume.")
    torch.set_num_threads(1)
    splits = data.splits()
    defaults = dict(eval_every=50, log_every=10, batch_size=64, lr=0.003, seed=42, device="cpu")
    options = {k: getattr(args, k) for k in defaults if getattr(args, k) is not None}
    checkpoint = None
    if args.resume or args.test:
        if options or (args.test and args.steps is not None):
            parser.error("saved runs reuse their configuration; only --resume accepts --steps")
        path = run_dir / f"{args.test or 'last'}.pt"
        if not path.is_file():
            parser.error(f"checkpoint missing: {path}")
        checkpoint = torch.load(path, map_location="cpu", weights_only=True)
        config = checkpoint["config"]
        if config["data_version"] != data.DATA_VERSION:
            parser.error("checkpoint and dataset versions do not match")
    else:
        config = {
            **defaults, **options, "steps": 600, "width": 64, "heads": 4, "layers": 2,
            "block_size": data.BLOCK_SIZE, "vocab_size": data.VOCAB_SIZE,
            "data_version": data.DATA_VERSION, "torch_version": str(torch.__version__),
            **{f"{key}_size": len(value) for key, value in splits.items()},
        }
    if args.steps is not None:
        config["steps"] = args.steps
    for key in ("steps", "log_every", "eval_every", "batch_size", "lr"):
        if config[key] <= 0 or not math.isfinite(config[key]):
            parser.error(f"--{key.replace('_', '-')} must be positive and finite")

    if config["device"] == "cuda" and not torch.cuda.is_available():
        parser.error("CUDA is not available in this environment")
    if config["device"] == "mps" and not torch.backends.mps.is_available():
        parser.error("MPS is not available in this environment")
    torch.manual_seed(config["seed"])
    model = GPT(**{k: config[k] for k in ("vocab_size", "block_size", "width", "heads", "layers")})
    if checkpoint:
        model.load_state_dict(checkpoint["model"])
    model.to(config["device"])
    config["parameters"] = sum(p.numel() for p in model.parameters())
    print(f"Run: {run_dir}", flush=True)
    if args.test:
        model.eval()
        result = evaluation.evaluate(model, splits["test"])
        runlog.record_test(run_dir, checkpoint["step"], result)
        print(f"step {checkpoint['step']}  test loss {result['loss']:.4f}  "
              f"joint {result['joint_acc']:.1%}  n={result['count']}")
    else:
        train(model, config, splits, run_dir, checkpoint)


if __name__ == "__main__":
    main()
