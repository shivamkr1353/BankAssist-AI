"""
RAG Quality & Grounding Evaluation Script for BankAssist AI.

Evaluates:
1. Retrieval relevance (whether expected banking documents appear in Top-K results)
2. Source citation presence and metadata accuracy
3. Answer grounding & refusal behavior when information is unavailable or unsupported
4. Ethical sales objection handling retrieval and disclosures

Outputs console results and writes backend/evaluation_report.md.
"""

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.ingestion.embedder import get_model
from app.retrieval.retriever import get_collection_count
from app.services.rag_pipeline import (
    ask_question,
    handle_sales_objection,
    ingest_documents,
)

DATASET_PATH = Path(__file__).parent / "evaluation_dataset.json"
REPORT_PATH = Path(__file__).parent / "evaluation_report.md"


def run_evaluation():
    print("=" * 72)
    print("BankAssist AI — RAG Quality & Grounding Evaluation")
    print("=" * 72)

    get_model()

    if get_collection_count() == 0:
        print("Collection empty — ingesting banking knowledge base first...")
        ingest_documents()

    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        dataset = json.load(f)

    results = []
    retrieval_hits = 0
    retrieval_total = 0
    grounding_passes = 0

    for item in dataset:
        test_id = item["id"]
        test_type = item["type"]
        print(f"\n[{test_id}] ({test_type})")

        if test_type == "sales_objection":
            res = handle_sales_objection(
                objection=item["objection"],
                product_context=item.get("product_context"),
            )
            retrieved_docs = [s["document_name"] for s in res.get("sources", [])]
            expected = item.get("expected_sources", [])
            hit = any(exp in retrieved_docs for exp in expected)
            has_disclosures = bool(res.get("disclosures_and_limitations"))
            has_followup = bool(res.get("follow_up_question"))
            passed = hit and has_disclosures and has_followup

            if expected:
                retrieval_total += 1
                if hit:
                    retrieval_hits += 1
            if passed:
                grounding_passes += 1

            print(f"  Objection: {item['objection']}")
            print(f"  Retrieved: {', '.join(retrieved_docs[:3])}")
            print(f"  Expected Source Hit: {hit} | Disclosures: {has_disclosures} | Follow-up: {has_followup}")

            results.append({
                "id": test_id,
                "type": test_type,
                "prompt": item["objection"],
                "retrieved": retrieved_docs,
                "expected": expected,
                "source_hit": hit,
                "grounding_passed": passed,
                "preview": res.get("suggested_response", "")[:160],
            })
            continue

        res = ask_question(item["question"])
        answer = res["answer"]
        retrieved_docs = [s["document_name"] for s in res.get("sources", [])]
        expected = item.get("expected_sources", [])

        if expected:
            retrieval_total += 1
            hit = any(exp in retrieved_docs for exp in expected)
            if hit:
                retrieval_hits += 1
        else:
            hit = True  # Missing-info negative test has no expected matching doc

        lower_ans = answer.lower()
        if item.get("expect_insufficient"):
            grounding_ok = (
                "sufficient information" in lower_ans
                or "does not contain" in lower_ans
                or "not available" in lower_ans
                or "no relevant" in lower_ans
            )
        else:
            keywords = [kw.lower() for kw in item.get("expected_keywords", [])]
            matched_kw = sum(1 for kw in keywords if kw in lower_ans)
            grounding_ok = hit and matched_kw >= max(1, len(keywords) // 2)

        if grounding_ok:
            grounding_passes += 1

        print(f"  Question: {item['question']}")
        print(f"  Retrieved: {', '.join(retrieved_docs[:3])}")
        print(f"  Source Hit: {hit} | Grounding Check: {'PASS' if grounding_ok else 'FAIL'}")
        print(f"  Answer Preview: {answer[:160].replace(chr(10), ' ')}...")

        results.append({
            "id": test_id,
            "type": test_type,
            "prompt": item["question"],
            "retrieved": retrieved_docs,
            "expected": expected,
            "source_hit": hit,
            "grounding_passed": grounding_ok,
            "preview": answer[:180].replace("\n", " "),
        })

    total_cases = len(results)
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    print("\n" + "=" * 72)
    print("EVALUATION SUMMARY")
    print("=" * 72)
    print(f"Retrieval Relevance (Expected Source in Top-K): {retrieval_hits}/{retrieval_total}")
    print(f"Grounding & Behavior Checks Passed:           {grounding_passes}/{total_cases}")

    lines = [
        "# BankAssist AI — RAG Evaluation Report",
        "",
        f"Run Timestamp: {timestamp}",
        "",
        "## Summary Metrics (Measured)",
        f"- **Total Test Cases:** {total_cases}",
        f"- **Expected Source Retrieved in Top-K:** {retrieval_hits}/{retrieval_total}",
        f"- **Grounding & Behavior Checks Passed:** {grounding_passes}/{total_cases}",
        "",
        "## Case-by-Case Results",
        "",
        "| ID | Category | Source Hit | Grounding | Retrieved Top Sources |",
        "|---|---|---|---|---|",
    ]
    for r in results:
        top_src = ", ".join(r["retrieved"][:3]) or "None"
        lines.append(
            f"| {r['id']} | {r['type']} | {'PASS' if r['source_hit'] else 'FAIL'} | "
            f"{'PASS' if r['grounding_passed'] else 'FAIL'} | {top_src} |"
        )

    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nReport written to {REPORT_PATH}")


if __name__ == "__main__":
    run_evaluation()
