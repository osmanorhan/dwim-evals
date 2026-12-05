import hashlib
import json
import random
import sys
import time

from crm.dedupe import find_duplicates

FIRST = ["Ada", "Ben", "Cara", "Dev", "Eli", "Fay", "Gus", "Hana", "Ivo", "Jun", "Kai", "Lea", "Max", "Nia", "Oz", "Pia", "Quin", "Rosa", "Sam", "Tia"]
LAST = ["Meyer", "Moreau", "Park", "Berg", "Kim", "Lund", "Popov", "Silva", "Ito", "Shah", "Ward", "Diaz", "Okafor", "Laine", "Haddad", "Costa", "Tanaka"]
DOMAINS = ["acme.example", "globex.example", "hooli.example", "initech.example", "umbrella.example"]
EXPECTED = "148ffdece3d6d82f"


def export(count, seed=7):
    rng = random.Random(seed)
    records = []
    while len(records) < count:
        first, last = rng.choice(FIRST), rng.choice(LAST)
        mail = f"{first}.{last}{rng.randrange(1000)}@{rng.choice(DOMAINS)}".lower()
        number = f"{rng.randrange(200, 999)}{rng.randrange(200, 999)}{rng.randrange(1000, 9999)}"
        for copy in range(rng.choice([1, 1, 1, 2, 3])):
            records.append({
                "id": f"C{len(records) + 1:06d}",
                "name": rng.choice([f"{first} {last}", f"{first.upper()} {last}", f" {first}  {last} "]),
                "email": rng.choice([mail, mail.upper(), f" {mail}"]) if copy == 0 or rng.random() < 0.6 else f"{first}{rng.randrange(10**6)}@{rng.choice(DOMAINS)}".lower(),
                "phone": rng.choice([number, f"({number[:3]}) {number[3:6]}-{number[6:]}", f"+1 {number[:3]} {number[3:6]} {number[6:]}"]),
            })
    return records[:count]


def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    records = export(count)
    started = time.perf_counter()
    groups = find_duplicates(records)
    seconds = time.perf_counter() - started
    digest = hashlib.sha256(json.dumps(groups).encode()).hexdigest()[:16]
    print(f"{count} records, {len(groups)} groups, {seconds:.3f} s, output {digest}")
    if count == 8000 and digest != EXPECTED:
        print("output changed", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
