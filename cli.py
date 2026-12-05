"""python cli.py examples/hello.nex [--tokens] [--ast]"""
import argparse
import json
import sys

from interpreter import run


def main():
    ap = argparse.ArgumentParser(description="Run a Nexora (.nex) program")
    ap.add_argument("file")
    ap.add_argument("--tokens", action="store_true")
    ap.add_argument("--ast", action="store_true")
    args = ap.parse_args()

    with open(args.file, encoding="utf-8") as fh:
        result = run(fh.read())

    if args.tokens:
        for t in result["tokens"]:
            print(f"{t['line']:>3}:{t['column']:<3} {t['type']:<8} {t['lexeme']}")
    if args.ast and result["ast"]:
        print(json.dumps(result["ast"], indent=2))
    for line in result["output"]:
        print(line)
    for e in result["errors"]:
        print(f"{e['stage']} error at line {e['line']}, column {e['column']}: {e['message']}",
              file=sys.stderr)
    sys.exit(0 if result["success"] else 1)


if __name__ == "__main__":
    main()