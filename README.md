# whychanged

Records why shared experiment settings changed, and who decided.

When someone changes a watched settings file (e.g. `configs/train.yaml`, `.env.example`), whychanged lists each changed setting, drafts a one-line reason from the commit messages with Claude, and asks the author to confirm it and fill in who decided. Weeks later, anyone can look up a setting's history or compare two branches.

## Setup

You need Python 3.10 or newer and git. On Windows, run everything below in Git Bash, not PowerShell or WSL.

```bash
git clone https://github.com/Yifu-17/nycu-ai-in-the-loop-115-1-G3 whychanged
cd whychanged
python -m venv .venv
source .venv/bin/activate        # Mac / Linux
source .venv/Scripts/activate    # Windows (Git Bash)
pip install -e .                 # installs the `whychanged` command
```

AI drafts need an Anthropic API key in the environment variable `ANTHROPIC_API_KEY`:

```bash
export ANTHROPIC_API_KEY=...     # optional, never write the key into a file
```

Without a key, or with `WHYCHANGED_OFFLINE=1`, the tool runs in offline mode and doesn't call any AI. For each changed setting it takes the first line in the commit messages or the note that names the setting as a whole word, for example `dropout` for `train.dropout` or `batch size` for `train.batch_size`. If no line names it, the draft is `unknown`. Offline drafts are a rough match, so check them before you accept. If the AI call fails, the tool also falls back to offline mode and prints a message. The screen always says which one wrote the draft.

## Use it

Run these inside your own repo:

```bash
whychanged ui                    # a local web page with buttons for every step
```

It opens http://localhost:8501 in your browser. The page only runs on your laptop. Stop it with Ctrl+C in the terminal.

or the same steps on the command line:

```bash
whychanged init --watch configs/train.yaml .env.example   # once per repo
whychanged log                   # on your branch, before you open the PR
whychanged history dropout
whychanged compare main exp/old-lr
```

`log` compares your current branch with `main`. For each changed setting it shows a draft reason, and you accept it (`a`), edit it (`e`) or skip it (`s`), then type who decided. Add `--markdown` to print a table for your PR description.

The log is a file in your repo, `.whychanged/log.jsonl`. Commit it with your branch, so your teammates get it when they pull:

```bash
git add .whychanged && git commit -m "whychanged: log reasons" && git push
```

## Try it on the demo repo (2 people)

`whychanged demo` builds a small fake research repo. It works on Mac, Linux and Windows. Alice changed dropout and batch size on `feat/head-dropout`, and an older branch `exp/old-lr` changed the learning rate.

```bash
whychanged demo ../demo-lab     # next to this repo, not inside it
cd ../demo-lab

# Person A, on feat/head-dropout
whychanged init --watch configs/train.yaml .env.example
whychanged log --markdown        # or: whychanged ui, then the "Log a change" tab
git add .whychanged && git commit -m "whychanged: log reasons"

# Person B, weeks later (in a real team: git pull first)
whychanged history dropout
whychanged compare feat/head-dropout exp/old-lr
```

## Commands

| Command | What it does |
|---|---|
| `ui` | Open the web page: choose files, draft and confirm reasons, history, compare |
| `demo [FOLDER]` | Build the fake demo repo, default `demo-lab` |
| `init --watch FILE...` | Choose which settings files to watch (saved in `.whychanged/config.yaml`) |
| `log [--base main] [--head HEAD] [--note-file F] [--yes] [--markdown]` | Draft reasons for changed settings, ask the author, save to `.whychanged/log.jsonl` |
| `history KEY` | Every logged change of one setting (`train.lr` or just `lr`) |
| `compare A B` | Settings that differ between two branches, with the logged reasons |

Every command also takes `--repo PATH` if you aren't inside the repo, and `python -m whychanged ...` works without installing.

## How it works

```
git diff ─> diff_parser ─> context ─> drafter (Claude) ─> confirm ─> store ─> history / compare
            which keys     commit msgs  one-line reason    author     log.jsonl
            changed        + PR note    or "unknown"       decides
```

- `diff_parser` and `context` are plain code. The AI never decides what changed.
- `drafter` uses the system prompt in [prompts/drafter_system.md](prompts/drafter_system.md). If the AI's quoted evidence is not in the input, the draft becomes "unknown".
- "Decided by" is always typed by a person.

## Tests

```bash
pip install -r requirements.txt         # adds pytest
python -m pytest                        # unit + end-to-end + web page, offline
python tests/run_prompt_tests.py        # prompt test suite, calls the API (15 cases)
```
