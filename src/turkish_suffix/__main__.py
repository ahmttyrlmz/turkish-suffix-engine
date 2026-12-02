"""Command line interface: python -m turkish_suffix kitap plural locative --explain"""

import argparse
import sys

from .engine import SUFFIXES, analyze


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="turkish-suffix",
        description="Inflect a Turkish word by adding suffixes in order.",
    )
    parser.add_argument("word", nargs="?", help="the word to inflect, e.g. kitap")
    parser.add_argument("suffixes", nargs="*", help="suffix names in order, e.g. plural locative")
    parser.add_argument("--proper", action="store_true", help="treat the word as a proper noun")
    parser.add_argument("--explain", action="store_true", help="show each step and the rules applied")
    parser.add_argument("--list", action="store_true", help="list the available suffixes")
    args = parser.parse_args(argv)

    if args.list or not args.word:
        width = max(len(name) for name in SUFFIXES)
        for suffix in SUFFIXES.values():
            print(f"{suffix.name:<{width}}  -{suffix.template:<7} {suffix.description}")
        return 0

    try:
        inflection = analyze(args.word, args.suffixes, proper=args.proper)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    print(inflection.explain() if args.explain else inflection.result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
