"""Find the chunks whose meaning is closest to a question."""

import numpy as np


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """Return the cosine of the angle between two vectors.

    1 means same direction, so close meanings; 0 means unrelated.
    """

    return (np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def search(question_vector: list[float], vectors: list[list[float]],
           chunks: list[dict], k: int = 5) -> list[tuple[float, dict]]:
    """Return the k chunks closest to the question, best first.

    Args:
        question_vector: Vector of the question.
        vectors: Vectors of the chunks.
        chunks: Chunks, in the same order as vectors.
        k: Number of results to return.

    Returns:
        A list of (score, chunk) tuples, sorted by decreasing score.
    """

    results = []
    for vector, chunk in zip(vectors, chunks):
        cosinus = cosine_similarity(question_vector, vector)
        results.append((cosinus, chunk))
    results.sort(key=lambda result: result[0], reverse=True)
    return results[:k]
