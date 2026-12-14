"""Two people log on different branches, then both merge into main (what the demo video shows)."""
import subprocess

from whychanged import store
from whychanged.models import LogEntry


def git(repo, *args):
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


def entry(key, who):
    return LogEntry(key=key, old="1", new="2", file="f", branch="b", commit="c", changed_by=who,
                    decided_by=who, why="r", ai_draft="", status="confirmed", created_at="2026-12-14")


def test_logs_from_two_branches_merge_without_conflict(tmp_path):
    repo = tmp_path / "lab"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.name", "T")
    git(repo, "config", "user.email", "t@example.com")
    git(repo, "commit", "-q", "--allow-empty", "-m", "start")
    for branch, key, who in (("alice", "train.dropout", "Alice"), ("bob", "train.lr", "Bob")):
        git(repo, "checkout", "-qb", branch, "main")
        store.append([entry(key, who)], repo=str(repo))
        git(repo, "add", ".whychanged")
        git(repo, "commit", "-qm", f"log {key}")
    git(repo, "checkout", "-q", "main")
    git(repo, "merge", "-q", "--no-edit", "alice")
    git(repo, "merge", "-q", "--no-edit", "bob")  # check=True fails the test on a conflict
    assert {e.key for e in store.load(str(repo))} == {"train.dropout", "train.lr"}
