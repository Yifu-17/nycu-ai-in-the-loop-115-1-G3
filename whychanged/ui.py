"""A small local web page for whychanged, so nobody has to remember the commands.

  whychanged ui                  (or: streamlit run whychanged/ui.py -- --repo PATH)

It calls the same functions as the command line. Nothing is sent anywhere except
the AI draft call, which works exactly as in `whychanged log`.
"""
import argparse
import os
import sys
from pathlib import Path

import streamlit as st
import yaml

# streamlit runs this file as a script, so make the package importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from whychanged import compare, confirm, context, diff_parser, drafter, history, store  # noqa: E402
from whychanged.cli import CONFIG, SOURCE_NAMES, as_markdown  # noqa: E402
from whychanged.gitutil import git  # noqa: E402

SETTINGS_SUFFIXES = (".yaml", ".yml", ".json")


def start_repo() -> str:
    p = argparse.ArgumentParser()
    p.add_argument("--repo", default=os.environ.get("WHYCHANGED_REPO", "."))
    args, _ = p.parse_known_args()
    return str(Path(args.repo).resolve())


def settings_files(repo: str) -> list[str]:
    files = git("ls-files", cwd=repo).splitlines()
    return [f for f in files if f.lower().endswith(SETTINGS_SUFFIXES) or ".env" in f.rsplit("/", 1)[-1]]


def branches(repo: str) -> list[str]:
    return git("for-each-ref", "--format=%(refname:short)", "refs/heads", cwd=repo).split()


def current_branch(repo: str) -> str:
    return git("rev-parse", "--abbrev-ref", "HEAD", cwd=repo).strip()


def watched(repo: str) -> list[str]:
    path = Path(repo) / CONFIG
    return (yaml.safe_load(path.read_text()) or {}).get("watch", []) if path.exists() else []


def save_watched(repo: str, files: list[str]) -> None:
    path = Path(repo) / CONFIG
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump({"watch": files}, allow_unicode=True))


def log_tab(repo: str) -> None:
    st.subheader("1. Which files to watch")
    choice = st.multiselect("Settings files", settings_files(repo), default=watched(repo), key="watch")
    if st.button("Save watched files", key="save_watch"):
        save_watched(repo, choice)
        st.success(f"Watching {len(choice)} file(s).")

    st.subheader("2. Draft a reason for each changed setting")
    names = branches(repo)
    here = current_branch(repo)
    col1, col2 = st.columns(2)
    base = col1.selectbox("Compared with (base)", names, index=names.index("main") if "main" in names else 0, key="base")
    head = col2.selectbox("My branch", names, index=names.index(here) if here in names else 0, key="head")
    note = st.text_area("Optional: paste a PR description or chat message with the reason", key="note")
    if st.button("Find changes and draft reasons", key="find", type="primary"):
        if not watched(repo):
            st.warning("Choose and save the watched files first.")
            return
        changes = diff_parser.find_changes(base, head, watched(repo), cwd=repo)
        ctx = context.collect(base, head, note=note, cwd=repo)
        with st.spinner("Drafting..."):
            st.session_state["pending"] = [(c, drafter.draft_reason(c, ctx)) for c in changes]
        st.session_state["ctx"] = ctx
        st.session_state.pop("table", None)

    pending = st.session_state.get("pending")
    if pending is None:
        return
    if not pending:
        st.info("No watched settings changed between these branches.")
        return

    st.subheader("3. Check each reason and say who decided")
    for i, (change, draft) in enumerate(pending):
        with st.container(border=True):
            st.markdown(f"**`{change.key}`**: {change.old} → {change.new}  ({change.file})")
            st.caption(f"{confirm.label(draft)}: {draft.reason}")
            if draft.evidence:
                st.caption(f'based on: "{draft.evidence}"')
            if draft.reason == "unknown":
                st.warning(confirm.unknown_hint(change))
            st.text_input("Why did this change?", value="" if draft.reason == "unknown" else draft.reason, key=f"why{i}")
            st.text_input("Who decided?", key=f"who{i}")
            st.checkbox("Save this one", value=True, key=f"keep{i}")

    if st.button("Save to log", key="save", type="primary"):
        ctx = st.session_state["ctx"]
        entries = []
        for i, (change, draft) in enumerate(pending):
            if not st.session_state[f"keep{i}"]:
                continue
            why = st.session_state[f"why{i}"].strip() or "unknown"
            who = st.session_state[f"who{i}"].strip()
            status = "confirmed" if who and why != "unknown" else "draft"
            entries.append(confirm.make_entry(change, ctx, draft, why, who or "(not filled)", status))
        if entries:
            store.append(entries, repo=repo)
            st.session_state["table"] = as_markdown(entries)
        st.session_state["pending"] = None
        st.rerun()


def show_saved_table() -> None:
    if st.session_state.get("table") and st.session_state.get("pending") is None:
        st.success("Saved. Commit .whychanged/ with your branch so your teammates see it.")
        st.caption("Paste this table into your PR description:")
        st.code(st.session_state["table"], language="markdown")


def history_tab(repo: str) -> None:
    key = st.text_input("Setting, for example dropout or train.lr", key="hkey")
    if not key:
        return
    hits = history.history(store.load(repo), key.strip())
    if not hits:
        st.info(f"No log entries for {key}.")
    for e in hits:
        with st.container(border=True):
            st.markdown(f"**`{e.key}`**: {e.old} → {e.new}  ·  {e.created_at[:10]}  ·  {e.status}")
            st.write(f"Why: {e.why}  ({SOURCE_NAMES.get(e.source, 'source not recorded')})")
            st.write(f"Changed by {e.changed_by}, decided by {e.decided_by}")
            st.caption(f"{e.branch} @ {e.commit} ({e.file})")


def compare_tab(repo: str) -> None:
    names = branches(repo)
    col1, col2 = st.columns(2)
    a = col1.selectbox("Branch A", names, key="ca")
    b = col2.selectbox("Branch B", names, index=min(1, len(names) - 1), key="cb")
    files = watched(repo)
    if not files:
        st.warning("No watched files yet. Choose them in the Log tab.")
        return
    rows = compare.compare(a, b, files, store.load(repo), cwd=repo)
    if not rows:
        st.info(f"No watched settings differ between {a} and {b}.")

    def why(e):
        return f"{e.why} (decided by {e.decided_by})" if e else "no log entry"

    for r in rows:
        with st.container(border=True):
            st.markdown(f"**`{r['key']}`**  ({r['file']})")
            st.write(f"{a}: **{r['a']}**  ·  {why(r['why_a'])}")
            st.write(f"{b}: **{r['b']}**  ·  {why(r['why_b'])}")
    st.caption(f"Compared: {', '.join(files)}")


def main() -> None:
    st.set_page_config(page_title="whychanged", layout="centered")
    st.title("whychanged")
    st.caption("Why did this setting change, and who decided?")
    repo = st.sidebar.text_input("Repo folder", value=start_repo(), key="repo")
    if not (Path(repo) / ".git").exists():
        st.error(f"{repo} is not a git repo.")
        return
    st.sidebar.caption("AI drafts: " + ("off (offline match)" if os.environ.get("WHYCHANGED_OFFLINE") == "1"
                                        or not os.environ.get("ANTHROPIC_API_KEY") else "on"))
    log, hist, comp = st.tabs(["Log a change", "History", "Compare branches"])
    with log:
        log_tab(repo)
        show_saved_table()
    with hist:
        history_tab(repo)
    with comp:
        compare_tab(repo)


main()
