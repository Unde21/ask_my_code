"""Read source files from disk."""

from pathlib import Path
from srcs.utils.display import (print_error)
import sys


def load_file(path: Path) -> list[str]:
    """Read a text file and return its lines, with their line endings.

    Exits with status 1 if the file cannot be read.
    """

    # path = Path(filepath)

    try:
        with open(path, "r") as f:
            line = f.readline()
            content = []
            while line != '':
                content.append(line)
                line = f.readline()
            return content
    except (PermissionError, FileNotFoundError,
            IsADirectoryError) as error:
        print_error(f"cannot read '{error.filename}': "
                    f"{(error.strerror or str(error)).lower()}.")
        sys.exit(1)