"""Learner-written tests for lib scorer modules (Step 6).

Coverage required:
  1. NER scorer: F1=1.0 on perfect match, F1≈0.0 on disjoint predictions.
  2. Cypher normalizer: whitespace collapse + keyword uppercase.
  3. Grounding scorer: decline-exclusion denominator = 10 given 10 answered + 5 declined.
"""


def test_ner_scorer_perfect_match():
    """compute_micro_f1 returns F1=1.0 when predictions exactly match gold."""
    import lib.ner_scorer as ner_scorer

    pred = {
        "d1": [
            {"entity_text": "Acme Corp", "entity_label": "ORG"},
            {"entity_text": "Boston", "entity_label": "LOC"},
        ],
        "d2": [
            {"entity_text": "Jane Smith", "entity_label": "PER"},
        ],
    }
    gold = {
        "d1": [
            {"entity_text": "Acme Corp", "entity_label": "ORG"},
            {"entity_text": "Boston", "entity_label": "LOC"},
        ],
        "d2": [
            {"entity_text": "Jane Smith", "entity_label": "PER"},
        ],
    }
    p, r, f1 = ner_scorer.compute_micro_f1(pred, gold)
    assert abs(f1 - 1.0) < 1e-6, f"Expected F1=1.0 on perfect match, got {f1}"
    assert abs(p - 1.0) < 1e-6
    assert abs(r - 1.0) < 1e-6


def test_ner_scorer_disjoint_predictions():
    """compute_micro_f1 returns F1≈0.0 when predictions are disjoint from gold."""
    import lib.ner_scorer as ner_scorer

    pred = {
        "d1": [
            {"entity_text": "Wrong Entity", "entity_label": "ORG"},
        ],
    }
    gold = {
        "d1": [
            {"entity_text": "Acme Corp", "entity_label": "ORG"},
        ],
    }
    p, r, f1 = ner_scorer.compute_micro_f1(pred, gold)
    assert f1 < 0.1, f"Expected F1≈0.0 on disjoint predictions, got {f1}"
    assert abs(r - 0.0) < 1e-6, f"Expected recall=0.0, got {r}"


def test_cypher_normalizer_whitespace_and_keywords():
    """normalize_cypher collapses whitespace and uppercases all keywords."""
    import lib.cypher_normalizer as cypher_normalizer

    raw = "match   (r:Restaurant)\n  where r.city = 'X'  return  r.name  order by r.rating  limit 5"
    out = cypher_normalizer.normalize_cypher(raw)

    # No double spaces after normalization
    assert "  " not in out, "Expected no double spaces after normalization"
    # All keywords uppercased
    for kw in ("MATCH", "WHERE", "RETURN", "ORDER BY", "LIMIT"):
        assert kw in out, f"Expected keyword {kw!r} in normalized output, got: {out!r}"

    # Two different-case spellings normalize to equal
    a = "match (r) return r.name"
    b = "MATCH (r) RETURN r.name"
    assert cypher_normalizer.normalize_cypher(a) == cypher_normalizer.normalize_cypher(b)


def test_grounding_scorer_decline_exclusion_denominator():
    """is_decline correctly excludes declines: 10 answered + 5 declined → denom=10."""
    import lib.grounding_scorer as grounding_scorer

    decline_str = "I cannot answer this from the available sources."
    answered = [{"answer": "Acme Bistro serves Italian food."}] * 10
    declined = [{"answer": decline_str}] * 5
    population = answered + declined

    denom = sum(1 for r in population if not grounding_scorer.is_decline(r))
    assert denom == 10, (
        f"Expected denominator=10 (10 answered, 5 declined excluded); got {denom}"
    )


def test_grounding_scorer_is_grounded_conditions():
    """is_grounded enforces both conditions: citations >= 1 and all chunk_ids in candidates."""
    import lib.grounding_scorer as grounding_scorer

    candidates = {"chunk-1", "chunk-2", "chunk-3"}

    grounded = {
        "answer": "Acme Bistro serves Italian.",
        "citations": [{"chunk_id": "chunk-1"}, {"chunk_id": "chunk-2"}],
    }
    assert grounding_scorer.is_grounded(grounded, candidates) is True

    ungrounded = {
        "answer": "Acme Bistro serves Italian.",
        "citations": [{"chunk_id": "chunk-1"}, {"chunk_id": "ghost-chunk"}],
    }
    assert grounding_scorer.is_grounded(ungrounded, candidates) is False

    empty_citations = {"answer": "Acme Bistro serves Italian.", "citations": []}
    assert grounding_scorer.is_grounded(empty_citations, candidates) is False