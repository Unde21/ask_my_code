"""Command line entry point of ask_my_code."""

import sys
import argparse
from pathlib import Path

import requests

from srcs.chunker import chunk_project
from srcs.embedder import embed
from srcs.index import index_exists, load_index, save_index
from srcs.search import search
from srcs.utils.display import (ArgumentParser, print_error, print_progress,
                                print_question, print_result, print_step,
                                print_success, print_warning)

INDEX_DIR = Path(".index")
QUESTION = "Où sont créés les threads ?"


def parse_args() -> argparse.Namespace:
    """Parse the command line arguments."""

    parser = ArgumentParser(
        description="Find the parts of a C project that best answer a "
                    "question.",
        epilog="example: uv run main.py ~/projects/cub3D "
               "--ignore minilibx-linux"
    )
    parser.add_argument("path",
                        help="C project directory, or a single .c or .h file",
                        default=None)
    parser.add_argument("--ignore", nargs="*", default=[], metavar="DIR",
                        help="names of the directories to skip, for example "
                             "minilibx-linux; only used when indexing")
    parser.add_argument("--reindex", action="store_true",
                        help="rebuild the saved index; needed after changing "
                             "the project, its code or --ignore")
    args = parser.parse_args()
    args.path = Path(args.path)
    if not args.path.exists():
        print_error(f"'{args.path}' not found.")
        sys.exit(1)
    return args


def main() -> None:
    """Load or build the index, then print the best chunks for QUESTION."""

    args = parse_args()
    try:
        if args.reindex or not index_exists(INDEX_DIR):
            print_step(f"Reading '{args.path}'")
            chunks = chunk_project(args.path, args.ignore)
            texts = [chunk["text"] for chunk in chunks]
            vectors = []
            print_progress(0, len(texts))
            for start in range(0, len(texts), 32):
                vectors.extend(embed(texts[start:start + 32]))
                print_progress(len(vectors), len(texts))
            print()
            save_index(INDEX_DIR, chunks, vectors)
            print_success(f"{len(chunks)} chunks saved in '{INDEX_DIR}'.")
        else:
            chunks, vectors = load_index(INDEX_DIR)
            print_success(f"{len(chunks)} chunks loaded from '{INDEX_DIR}'.")

        print_question(QUESTION)
        question_vector = embed([QUESTION])[0]
        results = search(question_vector, vectors, chunks)
        for rank, (score, chunk) in enumerate(results, 1):
            print_result(rank, score, chunk)
    except requests.ConnectionError:
        print_error("cannot reach Ollama, start it with "
                    "'brew services start ollama'.")
        sys.exit(1)
    except (ValueError, OSError) as error:
        print_error(str(error))
        sys.exit(1)
    except KeyboardInterrupt:
        print()
        print_warning("Interrupted by the user (Ctrl+C).")
        sys.exit(130)


if __name__ == "__main__":
    main()
