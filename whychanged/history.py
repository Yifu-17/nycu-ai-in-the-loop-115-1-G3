"""Answer the question weeks later: why is this setting what it is?"""
from .models import LogEntry


def history(entries: list[LogEntry], key: str) -> list[LogEntry]:
    """All entries for one setting, oldest first. Matches the full key or its last part.

    A tester typed "batch size" for batch_size, so spaces count as underscores and case is ignored.
    """
    key = "_".join(key.split()).lower()
    hits = [e for e in entries if e.key.lower() == key or e.key.split(".")[-1].lower() == key]
    return sorted(hits, key=lambda e: e.created_at)
