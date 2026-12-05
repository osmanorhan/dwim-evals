import json
import sys

from lockcheck.semver import satisfies


def main(manifest="package.json", lock="package-lock.json"):
    wanted = json.load(open(manifest))
    locked = json.load(open(lock))["packages"]
    problems = []
    for section in ("dependencies", "devDependencies"):
        for name, range_text in wanted.get(section, {}).items():
            entry = locked.get(f"node_modules/{name}")
            if entry is None:
                problems.append(f"{name}: not in the lock file")
            elif not satisfies(entry["version"], range_text):
                problems.append(f"{name}: locked {entry['version']} does not satisfy {range_text}")
    for problem in problems:
        print(problem)
    print("lock file ok" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
