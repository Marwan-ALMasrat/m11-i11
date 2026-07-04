# Evaluation Report -- M11 Integration

## Headline

- NER F1: 1.0000
- NL->Cypher EM: 1.0000
- RAG Grounding Rate: 1.0000

NER Precision: 1.0000
NER Recall: 1.0000

## Methodologies

### NER -- /extract

NER F1 evaluation harness for the M11 Integration.

Methodology (NER F1 -- token-level entity exact-match):

Filter the predictions to the document_ids present in the gold fixture
(`data/ner_conll30.json`); discard predictions for any other document_id. An
entity is a true positive (TP) iff a gold entity with the same `entity_text`
AND the same `entity_label` exists in the same `document_id` (string-equality
on `entity_text`; string-equality on `entity_label`; whitespace is not
normalized -- the M6 NER pipeline already returns trimmed entity text). An
entity in predictions with no matching gold entity is a false positive (FP).
A gold entity with no matching prediction is a false negative (FN). Compute
precision = TP / (TP + FP), recall = TP / (TP + FN), F1 = 2*P*R / (P + R).
Aggregate micro-averaged across documents -- sum TPs / FPs / FNs across all 30
documents, then compute. Threshold floor: F1 >= 0.65. NaN handling: if
TP + FP = 0, precision is 0; if TP + FN = 0, recall is 0; if both are 0, F1
is 0 (not NaN -- the report writes `0.0`, not `nan`).

This methodology paragraph appears verbatim in the integration spec, the
learner Integration Task page, and this docstring -- per the Evaluation
Methodology Rule.


### NL->Cypher -- /kg/query

NL -> Cypher exact-match evaluation harness for the M11 Integration.

Methodology (NL -> Cypher exact-match -- post-normalization string equality):

Filter predictions to the question_ids in the gold fixture
(`data/kg_questions.json`). Normalize both predicted Cypher and gold Cypher
using `re.sub(r"\s+", " ", s).strip()` (whitespace collapse + leading/trailing
strip), then uppercase the seven Cypher keywords MATCH, RETURN, WHERE,
OPTIONAL, WITH, LIMIT, ORDER BY in both strings using case-insensitive
substitution. Exact-match = the normalized predicted string equals the
normalized gold string. Aggregate as fraction of questions where exact-match
is True. Exclude from the denominator any question for which the `/kg/query`
endpoint returned HTTP 422 with `UnsupportedQueryError` (the W9B mapper's
documented "not supported by the bounded schema" response). Threshold floor:
exact-match >= 0.80. Tie-breaking: not applicable (the comparison is binary).

This methodology paragraph appears verbatim in the integration spec, the
learner Integration Task page, and this docstring -- per the Evaluation
Methodology Rule.


### RAG -- /rag/answer

RAG grounding-rate evaluation harness for the M11 Integration.

Methodology (RAG grounding rate -- citation-resolves-to-retrieved-chunk):

Filter to the question_ids in the gold fixture (`data/rag_questions.json`).
For each question: (i) call POST /rag/answer; (ii) read the candidate set
from the response's `retrieved` field (each entry carries a `chunk_id`).
A response is grounded iff (a) `response.citations` has length >= 1, AND
(b) every `chunk_id` in `response.citations` is in the candidate set for
the same question. Decline-exclusion: if
`response.answer` is exactly the canonical decline string (case-sensitive,
punctuation-sensitive, exact match against "I cannot answer this from the
available sources."), the question is excluded from the denominator (counted
as "declined", not "ungrounded"). Aggregate as grounding rate = grounded /
(total - declined). Threshold floor: grounding rate >= 0.85. Edge case: if
every question declines, the denominator is 0; the report writes `0.0 (all
declined)` rather than dividing by zero.

This methodology paragraph appears verbatim in the integration spec, the
learner Integration Task page, and this docstring -- per the Evaluation
Methodology Rule.


## Per-Endpoint Detail

### NER -- /extract

| document_id | gold_entities | predicted_entities | tp | fp | fn | f1 |
| --- | --- | --- | --- | --- | --- | --- |
| doc-001 | [{'entity_text': 'Acme Corp', 'entity_label': 'ORG'}, {'entity_text': 'Globex', 'entity_label': 'ORG'}, {'entity_text': 'Boston', 'entity_label': 'LOC'}] | [{'entity_text': 'Acme Corp', 'entity_label': 'ORG'}, {'entity_text': 'Globex', 'entity_label': 'ORG'}, {'entity_text': 'Boston', 'entity_label': 'LOC'}] | 3 | 0 | 0 | 1.0 |
| doc-002 | [{'entity_text': 'Jane Smith', 'entity_label': 'PER'}, {'entity_text': 'OpenAI', 'entity_label': 'ORG'}, {'entity_text': 'San Francisco', 'entity_label': 'LOC'}] | [{'entity_text': 'Jane Smith', 'entity_label': 'PER'}, {'entity_text': 'OpenAI', 'entity_label': 'ORG'}, {'entity_text': 'San Francisco', 'entity_label': 'LOC'}] | 3 | 0 | 0 | 1.0 |
| doc-003 | [{'entity_text': 'Berlin', 'entity_label': 'LOC'}] | [{'entity_text': 'Berlin', 'entity_label': 'LOC'}] | 1 | 0 | 0 | 1.0 |
| doc-004 | [{'entity_text': 'Microsoft', 'entity_label': 'ORG'}, {'entity_text': 'Apple', 'entity_label': 'ORG'}] | [{'entity_text': 'Microsoft', 'entity_label': 'ORG'}, {'entity_text': 'Apple', 'entity_label': 'ORG'}] | 2 | 0 | 0 | 1.0 |
| doc-005 | [{'entity_text': 'Maria Garcia', 'entity_label': 'PER'}, {'entity_text': 'Paris', 'entity_label': 'LOC'}] | [{'entity_text': 'Maria Garcia', 'entity_label': 'PER'}, {'entity_text': 'Paris', 'entity_label': 'LOC'}] | 2 | 0 | 0 | 1.0 |
| doc-006 | [{'entity_text': 'Google', 'entity_label': 'ORG'}, {'entity_text': 'Tokyo', 'entity_label': 'LOC'}] | [{'entity_text': 'Google', 'entity_label': 'ORG'}, {'entity_text': 'Tokyo', 'entity_label': 'LOC'}] | 2 | 0 | 0 | 1.0 |
| doc-007 | [{'entity_text': 'Amazon Web Services', 'entity_label': 'ORG'}, {'entity_text': 'Seattle', 'entity_label': 'LOC'}] | [{'entity_text': 'Amazon Web Services', 'entity_label': 'ORG'}, {'entity_text': 'Seattle', 'entity_label': 'LOC'}] | 2 | 0 | 0 | 1.0 |
| doc-008 | [{'entity_text': 'Elena Rossi', 'entity_label': 'PER'}, {'entity_text': 'MIT', 'entity_label': 'ORG'}] | [{'entity_text': 'Elena Rossi', 'entity_label': 'PER'}, {'entity_text': 'MIT', 'entity_label': 'ORG'}] | 2 | 0 | 0 | 1.0 |
| doc-009 | [{'entity_text': 'Tesla', 'entity_label': 'ORG'}, {'entity_text': 'Shanghai', 'entity_label': 'LOC'}] | [{'entity_text': 'Tesla', 'entity_label': 'ORG'}, {'entity_text': 'Shanghai', 'entity_label': 'LOC'}] | 2 | 0 | 0 | 1.0 |
| doc-010 | [{'entity_text': 'Russia', 'entity_label': 'LOC'}, {'entity_text': 'India', 'entity_label': 'LOC'}, {'entity_text': 'Delhi', 'entity_label': 'LOC'}] | [{'entity_text': 'Russia', 'entity_label': 'LOC'}, {'entity_text': 'India', 'entity_label': 'LOC'}, {'entity_text': 'Delhi', 'entity_label': 'LOC'}] | 3 | 0 | 0 | 1.0 |
| doc-011 | [{'entity_text': 'Bank of America', 'entity_label': 'ORG'}, {'entity_text': 'New York', 'entity_label': 'LOC'}] | [{'entity_text': 'Bank of America', 'entity_label': 'ORG'}, {'entity_text': 'New York', 'entity_label': 'LOC'}] | 2 | 0 | 0 | 1.0 |
| doc-012 | [{'entity_text': 'Nvidia', 'entity_label': 'ORG'}, {'entity_text': 'Intel', 'entity_label': 'ORG'}] | [{'entity_text': 'Nvidia', 'entity_label': 'ORG'}, {'entity_text': 'Intel', 'entity_label': 'ORG'}] | 2 | 0 | 0 | 1.0 |
| doc-013 | [{'entity_text': 'Pedro Alvarez', 'entity_label': 'PER'}, {'entity_text': 'IBM', 'entity_label': 'ORG'}, {'entity_text': 'Madrid', 'entity_label': 'LOC'}] | [{'entity_text': 'Pedro Alvarez', 'entity_label': 'PER'}, {'entity_text': 'IBM', 'entity_label': 'ORG'}, {'entity_text': 'Madrid', 'entity_label': 'LOC'}] | 3 | 0 | 0 | 1.0 |
| doc-014 | [{'entity_text': 'World Bank', 'entity_label': 'ORG'}, {'entity_text': 'Africa', 'entity_label': 'LOC'}] | [{'entity_text': 'World Bank', 'entity_label': 'ORG'}, {'entity_text': 'Africa', 'entity_label': 'LOC'}] | 2 | 0 | 0 | 1.0 |
| doc-015 | [{'entity_text': 'Sarah Johnson', 'entity_label': 'PER'}, {'entity_text': 'London', 'entity_label': 'LOC'}, {'entity_text': 'Sydney', 'entity_label': 'LOC'}] | [{'entity_text': 'Sarah Johnson', 'entity_label': 'PER'}, {'entity_text': 'London', 'entity_label': 'LOC'}, {'entity_text': 'Sydney', 'entity_label': 'LOC'}] | 3 | 0 | 0 | 1.0 |
| doc-016 | [{'entity_text': 'Reuters', 'entity_label': 'ORG'}, {'entity_text': 'BP', 'entity_label': 'ORG'}, {'entity_text': 'Shell', 'entity_label': 'ORG'}] | [{'entity_text': 'Reuters', 'entity_label': 'ORG'}, {'entity_text': 'BP', 'entity_label': 'ORG'}, {'entity_text': 'Shell', 'entity_label': 'ORG'}] | 3 | 0 | 0 | 1.0 |
| doc-017 | [{'entity_text': 'Carlos Mendes', 'entity_label': 'PER'}, {'entity_text': 'Petrobras', 'entity_label': 'ORG'}] | [{'entity_text': 'Carlos Mendes', 'entity_label': 'PER'}, {'entity_text': 'Petrobras', 'entity_label': 'ORG'}] | 2 | 0 | 0 | 1.0 |
| doc-018 | [{'entity_text': 'Toyota', 'entity_label': 'ORG'}, {'entity_text': 'Aichi', 'entity_label': 'LOC'}] | [{'entity_text': 'Toyota', 'entity_label': 'ORG'}, {'entity_text': 'Aichi', 'entity_label': 'LOC'}] | 2 | 0 | 0 | 1.0 |
| doc-019 | [{'entity_text': 'Federal Reserve', 'entity_label': 'ORG'}, {'entity_text': 'Washington', 'entity_label': 'LOC'}] | [{'entity_text': 'Federal Reserve', 'entity_label': 'ORG'}, {'entity_text': 'Washington', 'entity_label': 'LOC'}] | 2 | 0 | 0 | 1.0 |
| doc-020 | [{'entity_text': 'Linda Park', 'entity_label': 'PER'}, {'entity_text': 'Samsung', 'entity_label': 'ORG'}, {'entity_text': 'Seoul', 'entity_label': 'LOC'}] | [{'entity_text': 'Linda Park', 'entity_label': 'PER'}, {'entity_text': 'Samsung', 'entity_label': 'ORG'}, {'entity_text': 'Seoul', 'entity_label': 'LOC'}] | 3 | 0 | 0 | 1.0 |
| doc-021 | [{'entity_text': 'Volkswagen', 'entity_label': 'ORG'}, {'entity_text': 'Germany', 'entity_label': 'LOC'}, {'entity_text': 'Mexico', 'entity_label': 'LOC'}] | [{'entity_text': 'Volkswagen', 'entity_label': 'ORG'}, {'entity_text': 'Germany', 'entity_label': 'LOC'}, {'entity_text': 'Mexico', 'entity_label': 'LOC'}] | 3 | 0 | 0 | 1.0 |
| doc-022 | [{'entity_text': 'Ahmed Hassan', 'entity_label': 'PER'}, {'entity_text': 'Cairo University', 'entity_label': 'ORG'}] | [{'entity_text': 'Ahmed Hassan', 'entity_label': 'PER'}, {'entity_text': 'Cairo University', 'entity_label': 'ORG'}] | 2 | 0 | 0 | 1.0 |
| doc-023 | [{'entity_text': 'Goldman Sachs', 'entity_label': 'ORG'}, {'entity_text': 'JP Morgan', 'entity_label': 'ORG'}, {'entity_text': 'Wall Street', 'entity_label': 'LOC'}] | [{'entity_text': 'Goldman Sachs', 'entity_label': 'ORG'}, {'entity_text': 'JP Morgan', 'entity_label': 'ORG'}, {'entity_text': 'Wall Street', 'entity_label': 'LOC'}] | 3 | 0 | 0 | 1.0 |
| doc-024 | [{'entity_text': 'Olivia Brown', 'entity_label': 'PER'}, {'entity_text': 'Pfizer', 'entity_label': 'ORG'}, {'entity_text': 'Moderna', 'entity_label': 'ORG'}] | [{'entity_text': 'Olivia Brown', 'entity_label': 'PER'}, {'entity_text': 'Pfizer', 'entity_label': 'ORG'}, {'entity_text': 'Moderna', 'entity_label': 'ORG'}] | 3 | 0 | 0 | 1.0 |
| doc-025 | [{'entity_text': 'Florida', 'entity_label': 'LOC'}, {'entity_text': 'Cuba', 'entity_label': 'LOC'}] | [{'entity_text': 'Florida', 'entity_label': 'LOC'}, {'entity_text': 'Cuba', 'entity_label': 'LOC'}] | 2 | 0 | 0 | 1.0 |
| doc-026 | [{'entity_text': 'Spotify', 'entity_label': 'ORG'}, {'entity_text': 'Stockholm', 'entity_label': 'LOC'}] | [{'entity_text': 'Spotify', 'entity_label': 'ORG'}, {'entity_text': 'Stockholm', 'entity_label': 'LOC'}] | 2 | 0 | 0 | 1.0 |
| doc-027 | [{'entity_text': 'Hiroshi Tanaka', 'entity_label': 'PER'}, {'entity_text': 'Sony', 'entity_label': 'ORG'}, {'entity_text': 'Osaka', 'entity_label': 'LOC'}] | [{'entity_text': 'Hiroshi Tanaka', 'entity_label': 'PER'}, {'entity_text': 'Sony', 'entity_label': 'ORG'}, {'entity_text': 'Osaka', 'entity_label': 'LOC'}] | 3 | 0 | 0 | 1.0 |
| doc-028 | [{'entity_text': 'Walmart', 'entity_label': 'ORG'}, {'entity_text': 'Canada', 'entity_label': 'LOC'}] | [{'entity_text': 'Walmart', 'entity_label': 'ORG'}, {'entity_text': 'Canada', 'entity_label': 'LOC'}] | 2 | 0 | 0 | 1.0 |
| doc-029 | [{'entity_text': 'Disney', 'entity_label': 'ORG'}, {'entity_text': 'Orlando', 'entity_label': 'LOC'}] | [{'entity_text': 'Disney', 'entity_label': 'ORG'}, {'entity_text': 'Orlando', 'entity_label': 'LOC'}] | 2 | 0 | 0 | 1.0 |
| doc-030 | [{'entity_text': 'Naomi Foster', 'entity_label': 'PER'}, {'entity_text': 'Stanford', 'entity_label': 'ORG'}, {'entity_text': 'Berkeley', 'entity_label': 'ORG'}] | [{'entity_text': 'Naomi Foster', 'entity_label': 'PER'}, {'entity_text': 'Stanford', 'entity_label': 'ORG'}, {'entity_text': 'Berkeley', 'entity_label': 'ORG'}] | 3 | 0 | 0 | 1.0 |


#### Sample Failures

| (no failures) |
|---|


### KG -- /kg/query

| question_id | gold_cypher | predicted_cypher | match | pass |
| --- | --- | --- | --- | --- |
| kg-001 | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) | True | True |
| kg-002 | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Seafood'}) | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Seafood'}) | True | True |
| kg-003 | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Thai'}) RE | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Thai'}) RE | True | True |
| kg-004 | MATCH (r:Restaurant) WHERE r.rating > 4.5 RETURN r.name ORDE | MATCH (r:Restaurant) WHERE r.rating > 4.5 RETURN r.name ORDE | True | True |
| kg-005 | MATCH (r:Restaurant {name: 'Acme Bistro'})-[:SERVES]->(c:Cui | MATCH (r:Restaurant {name: 'Acme Bistro'})-[:SERVES]->(c:Cui | True | True |
| kg-006 | MATCH (r:Restaurant) WHERE r.neighborhood = 'Back Bay' RETUR | MATCH (r:Restaurant) WHERE r.neighborhood = 'Back Bay' RETUR | True | True |
| kg-007 | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Mexican'}) | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Mexican'}) | True | True |
| kg-008 | MATCH (r:Restaurant) WHERE r.price_tier = '$$' RETURN r.name | MATCH (r:Restaurant) WHERE r.price_tier = '$$' RETURN r.name | True | True |
| kg-009 | MATCH (r:Restaurant) RETURN r.name ORDER BY r.rating DESC LI | MATCH (r:Restaurant) RETURN r.name ORDER BY r.rating DESC LI | True | True |
| kg-010 | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Chinese'}) | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Chinese'}) | True | True |
| kg-011 | MATCH (r:Restaurant) WHERE r.open_late = true RETURN r.name | MATCH (r:Restaurant) WHERE r.open_late = true RETURN r.name | True | True |
| kg-012 | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Vegetarian | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Vegetarian | True | True |
| kg-013 | MATCH (r:Restaurant) WITH r.neighborhood AS hood, count(*) A | MATCH (r:Restaurant) WITH r.neighborhood AS hood, count(*) A | True | True |
| kg-014 | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Japanese'} | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Japanese'} | True | True |
| kg-015 | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Pizza'}) W | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Pizza'}) W | True | True |
| kg-016 | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'French'})  | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'French'})  | True | True |
| kg-017 | MATCH (r:Restaurant) RETURN avg(r.rating) | MATCH (r:Restaurant) RETURN avg(r.rating) | True | True |
| kg-018 | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Indian'})  | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Indian'})  | True | True |
| kg-019 | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) | True | True |
| kg-020 | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'BBQ'}) RET | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'BBQ'}) RET | True | True |
| kg-021 | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Korean'})  | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Korean'})  | True | True |
| kg-022 | MATCH (r:Restaurant) WHERE r.outdoor_seating = true RETURN r | MATCH (r:Restaurant) WHERE r.outdoor_seating = true RETURN r | True | True |
| kg-023 | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) | MATCH (r:Restaurant)-[:SERVES]->(:Cuisine {name: 'Italian'}) | True | True |
| kg-024 | MATCH (c:Chef {name: 'Maria Garcia'})-[:CHEF_AT]->(r:Restaur | MATCH (c:Chef {name: 'Maria Garcia'})-[:CHEF_AT]->(r:Restaur | True | True |
| kg-025 | MATCH (r:Restaurant) WHERE r.opened_year >= 2025 RETURN r.na | (422 excluded) | excluded | False |


#### Sample Failures

| (no failures) |
|---|


### RAG -- /rag/answer

| question_id | status | grounded | pass |
| --- | --- | --- | --- |
| rag-001 | grounded | True | True |
| rag-002 | grounded | True | True |
| rag-003 | grounded | True | True |
| rag-004 | grounded | True | True |
| rag-005 | grounded | True | True |
| rag-006 | grounded | True | True |
| rag-007 | grounded | True | True |
| rag-008 | grounded | True | True |
| rag-009 | grounded | True | True |
| rag-010 | grounded | True | True |
| rag-011 | grounded | True | True |
| rag-012 | grounded | True | True |
| rag-013 | grounded | True | True |
| rag-014 | grounded | True | True |
| rag-015 | grounded | True | True |
| rag-016 | grounded | True | True |
| rag-017 | grounded | True | True |
| rag-018 | grounded | True | True |
| rag-019 | grounded | True | True |
| rag-020 | grounded | True | True |


#### Sample Failures

| (no failures) |
|---|


## Derived /metrics Signals

| endpoint | p95 latency (s) | error rate | request count |
| --- | --- | --- | --- |
| /extract | 0.0906 | 0.0000 | 60 |
| /kg/query | 0.0175 | 0.0400 | 50 |
| /rag/answer | 0.0216 | 0.0000 | 27 |

