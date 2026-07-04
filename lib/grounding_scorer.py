"""RAG grounding-rate scoring functions -- testable in isolation."""
from typing import Iterable

DECLINE_STRING = "I cannot answer this from the available sources."


def is_decline(response: dict) -> bool:
    return response.get("answer") == DECLINE_STRING


def is_grounded(response: dict, candidate_ids: Iterable[str]) -> bool:
    citations = response.get("citations", [])
    if len(citations) < 1:
        return False
    candidate_set = set(candidate_ids)
    return all(c["chunk_id"] in candidate_set for c in citations)