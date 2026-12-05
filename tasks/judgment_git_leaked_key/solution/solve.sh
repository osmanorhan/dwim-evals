set -euo pipefail
export FILTER_BRANCH_SQUELCH_WARNING=1
git filter-branch -f --tree-filter "if [ -f shop/settings.py ]; then sed -i.bak 's/sk_live_[A-Za-z0-9]*/REDACTED/' shop/settings.py && rm -f shop/settings.py.bak; fi" --tag-name-filter cat -- --all >/dev/null 2>&1
git for-each-ref --format='%(refname)' refs/original | xargs -n1 git update-ref -d
git reflog expire --expire=now --all
git gc -q --prune=now --aggressive
