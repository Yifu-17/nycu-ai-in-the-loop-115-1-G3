#!/usr/bin/env bash
# Build the repo for the outcome test: the demo repo, plus
#   - .whychanged/log.jsonl with the 4 changes already logged (what whychanged users read)
#   - chat.txt, a group chat export (what git-only users read, like a real LINE group)
# Usage: bash study/make_study_repo.sh /tmp/study-lab   (run from the repo root)
set -euo pipefail
DEST="${1:-/tmp/study-lab}"
HERE="$(cd "$(dirname "$0")" && pwd)"
bash demo/make_demo_repo.sh "$DEST" >/dev/null
cd "$DEST"
mkdir -p .whychanged
printf 'watch:\n- configs/train.yaml\n- .env.example\n' > .whychanged/config.yaml
cat > .whychanged/log.jsonl <<'LOG'
{"key": "train.dropout", "old": "0.1", "new": "0.3", "file": "configs/train.yaml", "branch": "feat/head-dropout", "commit": "a1b2c3d", "changed_by": "Alice", "decided_by": "Alice", "why": "Val loss went up after epoch 5, overfitting, so dropout was raised", "ai_draft": "Val loss went up after epoch 5, overfitting, so dropout was raised", "status": "confirmed", "created_at": "2026-10-20T10:12:00+00:00", "source": "ai"}
{"key": "train.batch_size", "old": "32", "new": "64", "file": "configs/train.yaml", "branch": "feat/head-dropout", "commit": "a1b2c3d", "changed_by": "Alice", "decided_by": "Bob", "why": "Moved to the A100 server, so 64 fits in memory", "ai_draft": "unknown", "status": "confirmed", "created_at": "2026-10-20T10:13:00+00:00", "source": "typed"}
{"key": "train.lr", "old": "0.001", "new": "0.0005", "file": "configs/train.yaml", "branch": "exp/old-lr", "commit": "e4f5a6b", "changed_by": "Alice", "decided_by": "Carol", "why": "Loss was unstable in the first 2 epochs, so lr was lowered to 5e-4", "ai_draft": "Loss was unstable in the first 2 epochs, so lr was lowered to 5e-4", "status": "confirmed", "created_at": "2026-10-02T15:40:00+00:00", "source": "ai"}
{"key": "DATA_DIR", "old": "/data/protein/v1", "new": "/data/protein/v2", "file": ".env.example", "branch": "exp/old-lr", "commit": "e4f5a6b", "changed_by": "Alice", "decided_by": "Prof. Lin", "why": "v1 had the same sequences in train and test, so we switched to v2", "ai_draft": "unknown", "status": "confirmed", "created_at": "2026-10-02T15:41:00+00:00", "source": "typed"}
LOG
cp "$HERE/chat.txt" chat.txt
git add .whychanged chat.txt
git commit -qm "whychanged: log reasons, add chat export"
echo "Study repo ready at $DEST (on branch feat/head-dropout)"
