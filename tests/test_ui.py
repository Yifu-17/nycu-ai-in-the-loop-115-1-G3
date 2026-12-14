"""The web page runs the same log -> history -> compare flow as the command line."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

from whychanged.demo import make_demo_repo
from whychanged.store import load

ROOT = Path(__file__).resolve().parent.parent
UI = str(ROOT / "whychanged" / "ui.py")


def test_log_from_the_web_page(tmp_path, monkeypatch):
    repo = str(tmp_path / "lab")
    make_demo_repo(repo)
    monkeypatch.setenv("WHYCHANGED_OFFLINE", "1")
    monkeypatch.setenv("WHYCHANGED_REPO", repo)

    at = AppTest.from_file(UI, default_timeout=30).run()
    assert not at.exception
    at.multiselect(key="watch").set_value(["configs/train.yaml"])
    at.button(key="save_watch").click().run()
    at.button(key="find").click().run()
    keys = [t.value for t in at.text_input if t.key.startswith("why")]
    assert len(keys) == 2  # batch_size and dropout

    for t in at.text_input:
        if t.key.startswith("who"):
            t.input("Bob")
        if t.key.startswith("why") and not t.value:
            t.input("moved to the A100 server")
    at.button(key="save").click().run()
    assert not at.exception

    entries = {e.key: e for e in load(repo)}
    assert set(entries) == {"train.batch_size", "train.dropout"}
    assert entries["train.batch_size"].why == "moved to the A100 server"
    assert entries["train.batch_size"].source == "typed"
    assert entries["train.dropout"].decided_by == "Bob"
    assert "| `train.dropout` |" in at.code[0].value
