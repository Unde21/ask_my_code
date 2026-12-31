"""Save the chunks and their vectors on disk, and load them back."""

import json
import sys
from pathlib import Path

import numpy as np

from srcs.utils.display import print_error

CHUNKS_PATH = "chunks.json"
VECTORS_PATH = "vectors.npy"


def index_exists(directory: Path) -> bool:
    """Tell whether directory holds both files of the index."""

    return ((directory / CHUNKS_PATH).is_file()
            and (directory / VECTORS_PATH).is_file())


def save_index(directory: Path, chunks: list[dict],
               vectors: list[list[float]]) -> None:
    """Write the chunks and their vectors in directory.

    Args:
        directory: Index directory, created if it does not exist.
        chunks: Chunks of the project.
        vectors: Vectors of the chunks, in the same order.

    Exits with status 1 if a file cannot be written.
    """

    try:
        directory.mkdir(parents=True, exist_ok=True)
        with open(directory / CHUNKS_PATH, "w", encoding="utf-8") as f:
            json.dump(chunks, f, indent=4)
        np.save(directory / VECTORS_PATH, vectors)
    except OSError as error:
        print_error(f"cannot write '{error.filename or directory}': "
                    f"{(error.strerror or str(error)).lower()}.")
        sys.exit(1)


def load_index(directory: Path) -> tuple[list[dict], np.ndarray]:
    """Read the index saved in directory.

    Returns:
        The chunks and their vectors: vectors[i] belongs to chunks[i].

    Exits with status 1 if the index cannot be read or is corrupted.
    """

    try:
        with open(directory / CHUNKS_PATH, "r", encoding="utf-8") as f:
            chunks = json.load(f)
        vectors = np.load(directory / VECTORS_PATH)
    except OSError as error:
        print_error(f"cannot read '{error.filename or directory}': "
                    f"{(error.strerror or str(error)).lower()}.")
        sys.exit(1)
    except (ValueError, EOFError):
        print_error(f"the index in '{directory}' is corrupted, "
                    "run again with --reindex.")
        sys.exit(1)
    return chunks, vectors
