"""Colored terminal messages and command line error reporting."""

import sys
import argparse
from pathlib import Path
from typing import NoReturn, TextIO

COLOR = {
    "GREEN": "\033[32m",
    "RED": "\033[31m",
    "YELLOW": "\033[33m",
    "CYAN": "\033[36m",
    "BOLD": "\033[1m",
    "DIM": "\033[2m",
    "RESET": "\033[0m"
}

BAR_WIDTH = 30


def color(text: str, *codes: str, stream: TextIO = sys.stdout) -> str:
    """Wrap text in color codes, only if stream is a terminal."""

    if not stream.isatty():
        return text
    return f"{''.join(codes)}{text}{COLOR["RESET"]}"


def print_error(msg: str) -> None:
    """Print 'Error: msg' on stderr, with 'Error:' in bold red."""

    print(color("Error:", COLOR["RED"], COLOR["BOLD"], stream=sys.stderr),
          msg, file=sys.stderr)


def print_success(msg: str) -> None:
    """Print 'Success: msg' on stdout, with 'Success:' in bold green."""

    print(color("Success:", COLOR["GREEN"], COLOR["BOLD"]), msg)


def print_warning(msg: str) -> None:
    """Print 'Warning: msg' on stderr, with 'Warning:' in bold yellow."""

    print(color("Warning:", COLOR["YELLOW"], COLOR["BOLD"],
                stream=sys.stderr),
          msg, file=sys.stderr)


class ArgumentParser(argparse.ArgumentParser):
    """argparse parser that reports errors with print_error."""

    def error(self, msg: str) -> NoReturn:
        """Print the usage and a red 'Error:' message, then exit."""
        self.print_usage(sys.stderr)
        print_error(msg)
        sys.exit(2)


def print_step(msg: str) -> None:
    """Print 'msg' on stdout after a bold cyan arrow."""

    print(color("→", COLOR["CYAN"], COLOR["BOLD"]), msg)


def print_progress(i: int, total: int) -> None:
    """Redraw the embedding progress bar on the current line.

    Prints nothing if stdout is not a terminal.
    """

    if sys.stdout.isatty():
        filled = round(BAR_WIDTH * i / total)
        bar = (color("█" * filled, COLOR["GREEN"])
               + color("░" * (BAR_WIDTH - filled), COLOR["DIM"]))
        share = color(f"{100 * i / total:5.1f}%", COLOR["BOLD"])
        counter = color(f"{i}/{total}", COLOR["DIM"])
        print(f"\r\033[K  Embedding {bar} {share} {counter}",
              end="", flush=True)


def print_question(question: str) -> None:
    """Print the question in bold, between two blank lines."""

    print(f"\n{color('Question:', COLOR['CYAN'], COLOR['BOLD'])} "
          f"{color(question, COLOR['BOLD'])}\n")


def print_result(rank: int, score: float, chunk: dict) -> None:
    """Print one search result: rank, score, file and line range."""

    path = Path(chunk["file"])
    lines = f"{chunk['start_line']}-{chunk['end_line']}"
    print(f"  {color(f'{rank}.', COLOR['DIM'])} "
          f"{color(f'{score:.3f}', COLOR['GREEN'], COLOR['BOLD'])}  "
          f"{color(f'{path.parent}/', COLOR['DIM'])}"
          f"{color(f'{path.name}:{lines}', COLOR['BOLD'])}")
