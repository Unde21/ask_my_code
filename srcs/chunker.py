"""Split C source files into overlapping chunks of lines."""

from pathlib import Path
from srcs.utils.display import (print_error, print_warning)
from srcs.utils.load import load_file
import sys

FILE_EXTENSIONS = [".h", ".c"]


def chunk_file(lines: list[str], path: Path, size: int = 30,
               overlap: int = 5) -> list[dict]:
    """Split the lines of one file into overlapping chunks.

    Args:
        lines: Lines of the file, with their line endings.
        path: Path of the file, stored in each chunk as its source.
        size: Maximum number of lines per chunk.
        overlap: Number of lines shared by two consecutive chunks.

    Returns:
        One dict per chunk with the keys text, file, start_line and
        end_line. Line numbers start at 1 and end_line is included.

    Raises:
        ValueError: If overlap is not smaller than size.
    """

    if overlap >= size:
        raise ValueError(f"overlap({overlap}), must be < size({size}).")
    chunk = []
    for start in range(0, len(lines), size - overlap):
        end = min(start + size, len(lines))
        chunk.append({
            "text": "".join(lines[start:end]),
            "file": str(path),
            "start_line": start + 1,
            "end_line": end
        })
        if end == len(lines):
            break
    return chunk


def chunk_project(path: Path) -> list[dict]:
    """Chunk every C source file found in path.

    Args:
        path: Project directory, searched recursively, or a single file.

    Returns:
        The chunks of all the files, in one flat list.

    Exits with status 1 if there is nothing to chunk.
    """

    all_chunk = []
    if path.is_file():
        files = [path]
    else:
        files = path.rglob("*")

    for child in files:
        if child.is_file() and child.suffix.lower() in FILE_EXTENSIONS:
            lines = load_file(child)
            chunk = chunk_file(lines, child)
            all_chunk.extend(chunk)
    if len(all_chunk) == 0:
        print_warning(f"no file found in '{path}' with extension "
                      f"({''.join(FILE_EXTENSIONS)}).")
        sys.exit(1)
    return all_chunk