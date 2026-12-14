"""Show the AI draft to the author and turn it into a log entry.

The author can accept the draft, type a new reason, or skip.
"Decided by" is always typed by a person; the AI never fills it.
"""
from datetime import datetime, timezone
from typing import Callable, Optional

from .models import ChangeContext, Draft, LogEntry, SettingChange


LABELS = {
    "ai": "AI draft",
    "offline": "Offline match (no AI)",
    "error": "AI refused, no draft",
}


def label(draft: Draft) -> str:
    return LABELS.get(draft.source, "Draft")


def unknown_hint(change: SettingChange) -> str:
    name = change.key.split(".")[-1]
    return f"No commit message or note gives a reason for {name}, so please type one."


def reason_source(draft: Draft, why: str) -> str:
    """Where the saved reason came from: the draft as is, typed by the author, or none yet."""
    if why == "unknown":
        return "none"
    if why == draft.reason:
        return "ai" if draft.source == "ai" else "offline"
    return "typed"


def make_entry(change: SettingChange, ctx: ChangeContext, draft: Draft,
               why: str, decided_by: str, status: str) -> LogEntry:
    return LogEntry(
        key=change.key, old=change.old, new=change.new, file=change.file,
        branch=ctx.branch, commit=ctx.commit, changed_by=ctx.changed_by,
        decided_by=decided_by, why=why, ai_draft=draft.reason, status=status,
        created_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        source=reason_source(draft, why),
    )


def choose(input_fn: Callable[[str], str]) -> str:
    """Ask until the author types a, e or s. Enter or a typo no longer accepts."""
    while True:
        try:
            choice = input_fn("  [a]ccept / [e]dit / [s]kip > ").strip().lower()
        except EOFError:  # piped run without --yes: skip instead of a traceback
            print("  no input, skipped. Use --yes to save drafts without asking.")
            return "s"
        if choice[:1] in ("a", "e", "s"):
            return choice[0]
        print("  please type a, e or s")


def ask(change: SettingChange, ctx: ChangeContext, draft: Draft,
        input_fn: Callable[[str], str] = input) -> Optional[LogEntry]:
    print(f"\n{change.key}: {change.old} -> {change.new}  ({change.file})")
    print(f"  {label(draft)}: {draft.reason}")
    if draft.evidence:
        print(f"  based on: \"{draft.evidence}\"")
    if draft.reason == "unknown":
        print(f"  {unknown_hint(change)}")
    choice = choose(input_fn)
    if choice == "s":
        return None
    why = draft.reason
    if choice == "e" or why == "unknown":
        typed = input_fn("  why did this change? > ").strip()
        why = typed or why
    decided_by = input_fn("  who decided? > ").strip()
    status = "confirmed" if decided_by and why != "unknown" else "draft"
    return make_entry(change, ctx, draft, why, decided_by or "(not filled)", status)


def auto(change: SettingChange, ctx: ChangeContext, draft: Draft,
         decided_by: str = "") -> LogEntry:
    """Non-interactive: save the draft as-is with status draft (for CI or scripts)."""
    return make_entry(change, ctx, draft, draft.reason, decided_by or "(not filled)", "draft")
