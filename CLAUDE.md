# whychanged: notes for anyone coding in this repo

whychanged records why shared experiment settings changed and who decided. See README.md for what it does and how to run it.

## Setup and tests

```bash
python -m venv .venv && source .venv/bin/activate   # Windows Git Bash: source .venv/Scripts/activate
pip install -r requirements.txt
python -m pytest        # offline, no API key needed
```

`python tests/run_prompt_tests.py` calls the real API (needs `ANTHROPIC_API_KEY`) and costs money. Run it only when the prompt or the drafter changes.

## Where things are

- `whychanged/`: one module per step: diff_parser, context, drafter, confirm, store, history, compare. The data passed between them is in `models.py`.
- `prompts/drafter_system.md`: the system prompt for the AI drafter. This file (CLAUDE.md) is not the product prompt.
- `tests/prompt_cases.yaml` and `tests/results/`: prompt test cases and past runs.
- `DECISIONS.md`: every significant decision. Add an entry when you make one.

## Rules

- Plain code decides which settings changed and who committed them. The AI only drafts the reason.
- "Decided by" is always typed by a person.
- A change to the prompt or the drafter comes with prompt test results from before and after, in the same PR.
- Never write an API key into a file. Use the `ANTHROPIC_API_KEY` environment variable.
