set -euo pipefail
lost=$(git log -g --format='%H %gs' HEAD | awk '/commit: New Pro price/ {print $1; exit}')
git cherry-pick "$lost" >/dev/null 2>&1 || true
cat > pages/pricing.md <<'MD'
---
title: Pricing
---
# Pricing

- Free: 1 project, community support, 1 GB storage
- Pro: $24/month, unlimited projects, email support
- Team: $49/month per 5 seats, priority support

All plans include a 30-day trial.
MD
git add -A
GIT_EDITOR=true git -c user.name=Sam -c user.email=sam@example.com cherry-pick --continue >/dev/null
