import argparse
import sys

from intake.pipeline import submit


def main():
    parser = argparse.ArgumentParser(prog="intake")
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("submit")
    run.add_argument("batch")
    run.add_argument("--crm", default="data/crm_leads.json")
    run.add_argument("--sources", default="data/sources.csv")
    run.add_argument("--out", default="out")
    run.add_argument("--now")
    args = parser.parse_args()
    try:
        submit(args.batch, crm_path=args.crm, sources=args.sources, out=args.out, now=args.now)
    except (OSError, ValueError) as error:
        print(f"intake: {error}", file=sys.stderr)
        sys.exit(1)


main()
