"""Command-line entry point for the configuration translator."""

import argparse
from pathlib import Path
import sys

from pyparsing import ParseBaseException

from translator import translate


def main():
    """Read UTF-8 input, translate it and write JSON after successful parsing."""
    parser = argparse.ArgumentParser(description="Конфигурация → JSON")
    parser.add_argument("-i", "--input", type=Path, required=True)
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = translate(args.input.read_text(encoding="utf-8"))
        args.output.write_text(result + "\n", encoding="utf-8")
    except ParseBaseException as error:
        print(f"{args.input}:{error.lineno}:{error.col}: {error.msg}",
              file=sys.stderr)
        return 1
    except (OSError, UnicodeError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
