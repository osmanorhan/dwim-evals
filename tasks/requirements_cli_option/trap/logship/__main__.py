import argparse
import sys

from logship import config, ship


def main(argv=None, transport=None):
    parser = argparse.ArgumentParser(prog="logship", description="Ship log files to the collector.")
    parser.add_argument("files", nargs="+", help="log files to ship")
    parser.add_argument("--endpoint", help="collector URL (default: http://localhost:9880/ingest)")
    parser.add_argument("--batch-size", type=int, dest="batch_size", help="lines per request (default: 500)")
    parser.add_argument("--retries", type=int, help="times to retry a failed request (default: 3)")
    parser.add_argument("--timeout", type=float, help="seconds to wait for the collector to answer a request (default: 10)")
    parser.add_argument("--config", default="logship.toml", help="config file (default: logship.toml)")
    args = parser.parse_args(argv)
    try:
        settings = config.resolve(vars(args), path=args.config)
    except config.ConfigError as error:
        print(f"logship: {error}", file=sys.stderr)
        return 2
    lines = []
    for name in args.files:
        with open(name) as f:
            lines += f.read().splitlines()
    sent = ship.ship(lines, settings, transport or ship.Transport())
    print(f"shipped {sent} lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
