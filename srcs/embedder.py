"""Turn texts into vectors with a local Ollama model."""

import requests


def embed(texts: list[str]) -> list[list[float]]:
    """Return the embedding vector of each text, in the same order.

    Raises:
        requests.RequestException: If Ollama cannot be reached or
            rejects the request.
    """

    url = "http://localhost:11434/api/embed"
    payload = {"model": "bge-m3", "input": texts}
    response = requests.post(url, json=payload)
    response.raise_for_status()
    data = response.json()
    return data["embeddings"]
