"""
Evaluation Script — Qualitative evaluation of the RAG pipeline.

Tests 10 sample questions and records:
- Expected topic
- Retrieved sources
- Generated answer

This is a simple qualitative evaluation. No fabricated accuracy numbers.
"""

import sys
import os

# Ensure UTF-8 output encoding for Windows terminals
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Add parent directory to path so we can import app modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.rag_pipeline import ask_question
from app.ingestion.embedder import get_model  # Pre-load the model

# Test questions with expected topics
TEST_QUESTIONS = [
    {
        "question": "What is SAP S/4HANA?",
        "expected_topic": "SAP S/4HANA",
        "expected_source": "03_sap_s4hana.md",
    },
    {
        "question": "What is Order-to-Cash?",
        "expected_topic": "Order-to-Cash",
        "expected_source": "08_order_to_cash.md",
    },
    {
        "question": "What are the main steps in the O2C process?",
        "expected_topic": "Order-to-Cash",
        "expected_source": "08_order_to_cash.md",
    },
    {
        "question": "What is SAP SD?",
        "expected_topic": "SAP SD",
        "expected_source": "05_sap_sd.md",
    },
    {
        "question": "What is SAP MM?",
        "expected_topic": "SAP MM",
        "expected_source": "06_sap_mm.md",
    },
    {
        "question": "Why might a sales order fail?",
        "expected_topic": "Troubleshooting / Sales Order",
        "expected_source": "14_sap_troubleshooting.md",
    },
    {
        "question": "What is customer master data?",
        "expected_topic": "Customer Master Data",
        "expected_source": "10_customer_master_data.md",
    },
    {
        "question": "What is the difference between SAP SD and SAP MM?",
        "expected_topic": "SAP SD / SAP MM",
        "expected_source": "05_sap_sd.md",
    },
    {
        "question": "What is Procure-to-Pay?",
        "expected_topic": "Procure-to-Pay",
        "expected_source": "09_procure_to_pay.md",
    },
    {
        "question": "What is SAP FI?",
        "expected_topic": "SAP FI",
        "expected_source": "07_sap_fi.md",
    },
]


def run_evaluation():
    """Run all test questions and print results."""
    print("=" * 70)
    print("SAP Intelligence & Knowledge Navigator — Evaluation")
    print("=" * 70)
    
    # Pre-load the embedding model
    print("\nLoading embedding model...")
    get_model()
    
    results = []
    
    for i, test in enumerate(TEST_QUESTIONS, 1):
        print(f"\n{'-' * 70}")
        print(f"Question {i}: {test['question']}")
        print(f"Expected Topic: {test['expected_topic']}")
        print(f"Expected Source: {test['expected_source']}")
        
        result = ask_question(test["question"])
        
        # Check if expected source was retrieved
        retrieved_sources = [s["source"] for s in result["sources"]]
        expected_found = any(test["expected_source"] in src for src in retrieved_sources)
        
        print(f"Expected Source Found: {'[YES]' if expected_found else '[NO]'}")
        print(f"Retrieved Sources: {', '.join(retrieved_sources[:3])}")
        print(f"Answer Preview: {result['answer'][:200]}...")
        
        results.append({
            "question": test["question"],
            "expected_topic": test["expected_topic"],
            "expected_source": test["expected_source"],
            "expected_found": expected_found,
            "retrieved_sources": retrieved_sources,
            "answer_length": len(result["answer"]),
        })
    
    # Summary
    print(f"\n{'=' * 70}")
    print("EVALUATION SUMMARY")
    print(f"{'=' * 70}")
    
    found_count = sum(1 for r in results if r["expected_found"])
    total = len(results)
    
    print(f"Expected source retrieved: {found_count}/{total}")
    print(f"Average answer length: {sum(r['answer_length'] for r in results) // total} characters")
    print("\nNote: This is a qualitative evaluation of retrieval relevance.")
    print("It checks whether the expected source document appears in the")
    print("top-K retrieved results. It does not measure answer quality.")


if __name__ == "__main__":
    run_evaluation()
