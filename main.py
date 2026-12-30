"""Command line entry point of ask_my_code."""

import sys
import argparse
from pathlib import Path
from srcs.chunker import (chunk_project)
from srcs.utils.load import load_file
from srcs.utils.display import (ArgumentParser, print_success,
                                print_error, print_warning)


def parse_args() -> argparse.Namespace:
    """Parse the command line arguments."""

    parser = ArgumentParser(
        description="Split the C source files of a project into "
                    "overlapping chunks.",
        epilog="example: uv run main.py ~/projects/cub3D"
    )
    parser.add_argument("path",
                        help="C project directory, or a single .c or .h file",
                        default=None)
    args = parser.parse_args()
    args.path = Path(args.path)
    if not args.path.exists():
        print_error(f"'{args.path}' not found.")
        sys.exit(1)
    return args


def main():
    """Chunk the given project and print the line range of each chunk."""

    args = parse_args()
    try:
        chunks = chunk_project(args.path)
        for chunk in chunks:
            print(f"{Path(chunk['file']).name}: "
                  f"{chunk['start_line']} -> {chunk['end_line']}")
        print_success(f"Project '{args.path}' read completed.")
    except (ValueError, OSError) as error:
        print_error(str(error))
        sys.exit(1)
    except KeyboardInterrupt:
        print_warning("Interrupted by the user (Ctrl+C): "
                      "chunk file stopped.")
        sys.exit(130)


if __name__ == "__main__":
    main()