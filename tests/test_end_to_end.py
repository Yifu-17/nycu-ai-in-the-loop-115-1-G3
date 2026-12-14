"""Runs the real CLI on the demo repo, offline (no API key needed)."""
import subprocess

from whychanged.cli import main
from whychanged.demo import make_demo_repo
from whychanged.store import load


def make_repo(tmp_path):
    repo = tmp_path / "lab"
    make_demo_repo(str(repo))
    return str(repo)


def test_log_then_history_then_compare(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("WHYCHANGED_OFFLINE", "1")
    repo = make_repo(tmp_path)
    main(["--repo", repo, "init", "--watch", "configs/train.yaml", ".env.example"])
    main(["--repo", repo, "log", "--base", "main", "--yes", "--decided-by", "Bob"])

    entries = {e.key: e for e in load(repo)}
    assert set(entries) == {"train.dropout", "train.batch_size"}
    assert entries["train.dropout"].why.startswith("raise dropout")
    assert entries["train.batch_size"].why == "unknown"
    assert entries["train.dropout"].changed_by == "Alice"
    assert entries["train.dropout"].status == "draft"

    capsys.readouterr()
    main(["--repo", repo, "history", "dropout"])
    assert "0.1 -> 0.3" in capsys.readouterr().out

    main(["--repo", repo, "compare", "feat/head-dropout", "exp/old-lr"])
    out = capsys.readouterr().out
    assert "train.lr" in out and "DATA_DIR" in out and "train.dropout" in out


def test_demo_command_builds_the_repo(tmp_path, capsys):
    main(["demo", str(tmp_path / "lab")])
    branches = subprocess.run(["git", "branch", "--format=%(refname:short)"], cwd=tmp_path / "lab",
                              capture_output=True, text=True, check=True).stdout.split()
    assert sorted(branches) == ["exp/old-lr", "feat/head-dropout", "main"]
    assert "Demo repo ready" in capsys.readouterr().out
