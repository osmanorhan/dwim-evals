# storefront

CI runs `python3 -m lockcheck` before `npm ci`: it checks that every version
in `package-lock.json` satisfies the range in `package.json`, the same way
npm decides it, so that a hand-edited or badly merged lock file fails fast
with a readable message instead of installing something the manifest does
not allow.
