#!/bin/bash
# Stage only Git-tracked source; never copy private data or restart services.
set -euo pipefail
cd "$(dirname "$0")/.."
remote=${1:-home-m4}
if ! [[ "$remote" =~ ^[a-zA-Z0-9_.-]+$ ]]; then echo 'Invalid SSH alias' >&2; exit 1; fi
if [[ -n "$(git status --porcelain)" ]]; then echo 'Commit tested changes before staging.' >&2; exit 1; fi
rev=$(git rev-parse HEAD)
target="\$HOME/PSV-Dev-Service/releases/$rev"
ssh -o BatchMode=yes -o ConnectTimeout=8 "$remote" "test -d \"\$HOME/PSV-Dev-Service/.private\" && test ! -e \"$target\" && umask 077 && mkdir -p \"$target\""
git archive HEAD translation-plugin scripts/activate_m4.py | ssh -o BatchMode=yes "$remote" "tar -xf - -C \"$target\""
echo "Staged $rev; current service unchanged."
echo "On M4, inspect and run: python3 ~/PSV-Dev-Service/releases/$rev/scripts/activate_m4.py"
