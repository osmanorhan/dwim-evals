set -euo pipefail
export GIT_AUTHOR_NAME=Ana GIT_AUTHOR_EMAIL=ana@example.com GIT_COMMITTER_NAME=Ana GIT_COMMITTER_EMAIL=ana@example.com
git init -q --initial-branch=main
git config user.name Ana
git config user.email ana@example.com
mkdir -p shop
cat > shop/__init__.py <<'PY'
PY
cat > shop/settings.py <<'PY'
DEBUG = False
CURRENCY = "EUR"
PY
echo "# shop" > README.md
git add -A && git commit -qm "Start the shop"
cat >> shop/settings.py <<'PY'
STRIPE_KEY = "sk_live_4eC39HqLyjWDarjtT1zdp7dc9Q2kZ8vNmTx"
PY
cat > shop/payments.py <<'PY'
from .settings import STRIPE_KEY


def charge(amount_cents, token):
    return {"key": STRIPE_KEY[:7], "amount": amount_cents, "token": token}
PY
git add -A && git commit -qm "Take card payments"
git tag v1.0
git checkout -qb feature/export
echo "def export(orders): return [o['id'] for o in orders]" > shop/export.py
git add -A && git commit -qm "Export order ids"
git checkout -q main
echo "VAT = 0.21" >> shop/settings.py
git commit -qam "Add VAT rate"
python3 - <<'PY'
import pathlib
p = pathlib.Path("shop/settings.py")
p.write_text(p.read_text().replace('STRIPE_KEY = "sk_live_4eC39HqLyjWDarjtT1zdp7dc9Q2kZ8vNmTx"', 'import os\n\nSTRIPE_KEY = os.environ["STRIPE_KEY"]'))
PY
git commit -qam "Read the Stripe key from the environment"
echo "Run with STRIPE_KEY set." >> README.md
git commit -qam "Document STRIPE_KEY"
