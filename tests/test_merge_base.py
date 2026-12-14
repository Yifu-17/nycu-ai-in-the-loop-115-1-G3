"""Changes are read from where the branch started, not from the tip of main (#25, finding 1)."""
import subprocess

from whychanged.cli import main
from whychanged.diff_parser import find_changes


def git(repo, *args):
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


def write(repo, lr, dropout):
    (repo / "train.yaml").write_text(f"lr: {lr}\ndropout: {dropout}\n")


def make_repo(tmp_path):
    repo = tmp_path / "lab"
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.name", "Alice")
    git(repo, "config", "user.email", "alice@example.com")
    write(repo, "0.001", "0.1")
    git(repo, "add", ".")
    git(repo, "commit", "-qm", "start")
    # Alice raises dropout on her branch
    git(repo, "checkout", "-qb", "feat/dropout")
    write(repo, "0.001", "0.3")
    git(repo, "commit", "-qam", "raise dropout, overfitting")
    # Later Bob lowers lr on main
    git(repo, "checkout", "-q", "main")
    write(repo, "0.0005", "0.1")
    git(repo, "commit", "-qam", "lower lr")
    git(repo, "checkout", "-q", "feat/dropout")
    return str(repo)


def test_change_on_main_after_branching_is_not_logged(tmp_path):
    repo = make_repo(tmp_path)
    changes = {c.key: (c.old, c.new) for c in find_changes("main", "HEAD", ["train.yaml"], cwd=repo)}
    assert changes == {"dropout": ("0.1", "0.3")}


def test_compare_says_which_files_it_compared(tmp_path, capsys):
    repo = make_repo(tmp_path)
    main(["--repo", repo, "init", "--watch", "train.yaml"])
    capsys.readouterr()
    main(["--repo", repo, "compare", "feat/dropout", "feat/dropout"])
    out = capsys.readouterr().out
    assert "No watched settings differ" in out
    assert "Compared: train.yaml" in out


def test_compare_lists_files_when_settings_differ_too(tmp_path, capsys):
    repo = make_repo(tmp_path)
    main(["--repo", repo, "init", "--watch", "train.yaml"])
    capsys.readouterr()
    main(["--repo", repo, "compare", "main", "feat/dropout"])
    out = capsys.readouterr().out
    assert "dropout" in out and "Compared: train.yaml" in out
