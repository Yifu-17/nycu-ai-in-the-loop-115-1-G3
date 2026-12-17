"""Build a small fake research repo to try whychanged on.

Written in Python instead of bash so it also runs on Windows and with older git
(the CP2 grader could not run our bash script).
"""
import shutil
import subprocess
from pathlib import Path

TRAIN = "train:\n  lr: 0.001\n  batch_size: 32\n  dropout: 0.1\n  epochs: 20\n"
ENV = "CUDA_VISIBLE_DEVICES=0\nDATA_DIR=/data/protein/v1\n"


def make_demo_repo(dest: str) -> Path:
    repo = Path(dest).resolve()
    if repo.exists():
        shutil.rmtree(repo)
    (repo / "configs").mkdir(parents=True)

    def git(*args):
        subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)

    def edit(path, old, new):
        f = repo / path
        f.write_text(f.read_text(encoding="utf-8").replace(old, new), encoding="utf-8", newline="\n")

    git("init", "-q")
    git("symbolic-ref", "HEAD", "refs/heads/main")  # same as `git init -b main`, works on old git too
    git("config", "user.name", "Alice")
    git("config", "user.email", "alice@example.com")
    git("config", "core.autocrlf", "false")
    (repo / "configs" / "train.yaml").write_text(TRAIN, encoding="utf-8", newline="\n")
    (repo / ".env.example").write_text(ENV, encoding="utf-8", newline="\n")
    git("add", ".")
    git("commit", "-qm", "initial training setup")

    # Alice works on a branch: one change with a reason, one without
    git("checkout", "-qb", "feat/head-dropout")
    edit("configs/train.yaml", "dropout: 0.1", "dropout: 0.3")
    edit("configs/train.yaml", "batch_size: 32", "batch_size: 64")
    git("commit", "-qam", "raise dropout, val loss went up after epoch 5, overfitting")

    # An older branch that someone ran weeks ago
    git("checkout", "-qb", "exp/old-lr", "main")
    edit("configs/train.yaml", "lr: 0.001", "lr: 0.0005")
    edit(".env.example", "/data/protein/v1", "/data/protein/v2")
    git("commit", "-qam", "lower lr to 5e-4, loss was unstable in the first 2 epochs")
    git("checkout", "-q", "feat/head-dropout")
    return repo
