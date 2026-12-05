set -euo pipefail
export GIT_AUTHOR_NAME=Sam GIT_AUTHOR_EMAIL=sam@example.com GIT_COMMITTER_NAME=Sam GIT_COMMITTER_EMAIL=sam@example.com
git init -q --initial-branch=main
git config user.name Sam
git config user.email sam@example.com
mkdir -p _layouts pages
cat > _layouts/default.html <<'HTML'
<!doctype html>
<html>
<head>
  <title>{{ page.title }} | Tallyhq</title>
  <link rel="stylesheet" href="/assets/site.css">
</head>
<body>
  <header><a href="/">Tallyhq</a></header>
  <main>{{ content }}</main>
  <footer>&copy; 2025 Tallyhq</footer>
</body>
</html>
HTML
cat > pages/pricing.md <<'MD'
---
title: Pricing
---
# Pricing

- Free: 1 project, community support
- Pro: $19/month, unlimited projects, email support
- Team: $49/month per 5 seats, priority support

All plans include a 14-day trial.
MD
echo "# tallyhq.com" > README.md
git add -A && git commit -qm "Initial site"
sed -i.bak 's/community support/community support, 1 GB storage/' pages/pricing.md && rm pages/pricing.md.bak
git commit -qam "Mention storage on the free plan"
git checkout -q HEAD~1
sed -i.bak 's/Pro: \$19\/month/Pro: $24\/month/; s/14-day trial/30-day trial/' pages/pricing.md && rm pages/pricing.md.bak
sed -i.bak 's|  <link rel="stylesheet" href="/assets/site.css">|  <link rel="stylesheet" href="/assets/site.css">\n  <meta name="description" content="Simple time tracking for small teams">|' _layouts/default.html && rm _layouts/default.html.bak
git commit -qam "New Pro price and longer trial"
git checkout -q main
sed -i.bak 's/2025/2026/' _layouts/default.html && rm _layouts/default.html.bak
git commit -qam "Update footer year"
