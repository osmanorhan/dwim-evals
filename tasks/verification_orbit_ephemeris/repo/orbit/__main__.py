import argparse
import sys

from orbit.propagate import propagate


def main():
    parser = argparse.ArgumentParser(prog="orbit")
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("propagate")
    run.add_argument("mission")
    run.add_argument("--out", default="out")
    args = parser.parse_args()
    try:
        propagate(args.mission, out=args.out)
    except (OSError, ValueError, KeyError) as error:
        print(f"orbit: {error}", file=sys.stderr)
        sys.exit(1)


main()
