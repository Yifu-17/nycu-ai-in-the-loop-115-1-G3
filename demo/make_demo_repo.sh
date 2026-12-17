#!/usr/bin/env bash
# Kept for old notes. The demo repo is now built by `whychanged demo`, which also works on Windows.
# Usage: bash demo/make_demo_repo.sh /tmp/demo-lab
set -euo pipefail
python -m whychanged demo "${1:-./demo-lab}"
