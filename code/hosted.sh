#!/bin/bash
# Untrained models in the tool bench over the API, one process at a time so there are never more than two calls at once.
# First with thinking off, like the trained models; then DeepSeek once per tool with thinking on, its best setting.
set -uo pipefail
cd "$(dirname "$0")"
for m in inkling-2-small deepseek-flash glm-5.3-flash; do python3 -u toolbench.py "$m"; done
python3 -u toolbench.py deepseek-flash --effort low --n 1
exec python3 -u lcb.py eval inkling-2-small --guide --n 100
