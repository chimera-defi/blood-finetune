#!/bin/bash
# Untrained models over the API, one process at a time so there are never more than two calls at once.
set -uo pipefail
cd "$(dirname "$0")"
for m in deepseek-flash inkling-2-small glm-5.3-flash; do python3 -u toolbench.py "$m" --tools droprec; done
exec python3 -u lcb.py eval inkling-2-small --guide --n 100
