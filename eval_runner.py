import argparse, os, sys
import eval_ner, eval_kg, eval_rag
from lib import metrics_reader

def _make_md_table(rows):
    if not rows:
        return "| item | result |\n|---|---|\n| (none) | - |\n"
    keys = list(rows[0].keys())
    lines = ["| " + " | ".join(str(k) for k in keys) + " |"]
    lines.append("| " + " | ".join("---" for _ in keys) + " |")
    for row in rows:
        lines.append("| " + " | ".join(str(row.get(k, "")) for k in keys) + " |")
    return "\n".join(lines) + "\n"

def assemble_report(ner_result, kg_result, rag_result, metrics_signals):
    ner_p, ner_r, ner_f1, ner_per_doc = ner_result
    kg_em, kg_per_q = kg_result
    rag_gr, rag_per_q = rag_result
    ner_failures = [r for r in ner_per_doc if not r.get("pass", True)][:3]
    kg_failures = [r for r in kg_per_q if not r.get("pass", True) and r.get("match") != "excluded"][:3]
    rag_failures = [r for r in rag_per_q if not r.get("pass", True) and r.get("status") != "declined"][:3]
    endpoints = ["/extract", "/kg/query", "/rag/answer"]
    metrics_rows = []
    for ep in endpoints:
        sig = metrics_signals.get(ep, {})
        metrics_rows.append({
            "endpoint": ep,
            "p95 latency (s)": "{:.4f}".format(sig.get("p95", 0.0)),
            "error rate": "{:.4f}".format(sig.get("error_rate", 0.0)),
            "request count": str(int(sig.get("request_count", 0))),
        })
    sections = []
    sections.append("# Evaluation Report -- M11 Integration\n")
    sections.append("## Headline\n")
    sections.append("- NER F1: {:.4f}\n- NL->Cypher EM: {:.4f}\n- RAG Grounding Rate: {:.4f}\n".format(ner_f1, kg_em, rag_gr))
    sections.append("NER Precision: {:.4f}\nNER Recall: {:.4f}\n".format(ner_p, ner_r))
    sections.append("## Methodologies\n")
    sections.append("### NER -- /extract\n\n" + (eval_ner.__doc__ or "") + "\n")
    sections.append("### NL->Cypher -- /kg/query\n\n" + (eval_kg.__doc__ or "") + "\n")
    sections.append("### RAG -- /rag/answer\n\n" + (eval_rag.__doc__ or "") + "\n")
    sections.append("## Per-Endpoint Detail\n")
    sections.append("### NER -- /extract\n\n" + _make_md_table(ner_per_doc or [{"document_id": "(none)"}]) + "\n")
    sections.append("#### Sample Failures\n\n" + (_make_md_table(ner_failures) if ner_failures else "| (no failures) |\n|---|\n") + "\n")
    sections.append("### KG -- /kg/query\n\n" + _make_md_table(kg_per_q or [{"question_id": "(none)"}]) + "\n")
    sections.append("#### Sample Failures\n\n" + (_make_md_table(kg_failures) if kg_failures else "| (no failures) |\n|---|\n") + "\n")
    sections.append("### RAG -- /rag/answer\n\n" + _make_md_table(rag_per_q or [{"question_id": "(none)"}]) + "\n")
    sections.append("#### Sample Failures\n\n" + (_make_md_table(rag_failures) if rag_failures else "| (no failures) |\n|---|\n") + "\n")
    sections.append("## Derived /metrics Signals\n\n" + _make_md_table(metrics_rows) + "\n")
    return "\n".join(sections)

def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="reports/evaluation-report.md")
    args = parser.parse_args(argv)
    ner_result = eval_ner.run()
    kg_result = eval_kg.run()
    rag_result = eval_rag.run()
    metrics_body = metrics_reader.scrape_metrics()
    metrics_signals = {
        ep: {
            "p95": metrics_reader.get_p95_latency(ep, metrics_body),
            "error_rate": metrics_reader.get_error_rate(ep, metrics_body),
            "request_count": metrics_reader.get_request_count(ep, metrics_body),
        }
        for ep in ("/extract", "/kg/query", "/rag/answer")
    }
    report = assemble_report(ner_result, kg_result, rag_result, metrics_signals)
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    with open(args.output, "w") as fh:
        fh.write(report)
    return 0

if __name__ == "__main__":
    sys.exit(main())
