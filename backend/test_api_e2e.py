"""
End-to-End API & RAG Pipeline Verification Script for BankAssist AI.

Supports:
  python backend/test_api_e2e.py --offline   (runs ingestion, PDF page metadata, deletion, PII checks, retrieval without Gemini network calls)
  python backend/test_api_e2e.py             (runs full suite including live Gemini generation on all endpoints)
"""

import argparse
import os
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi.testclient import TestClient
from app.main import app
from app.ingestion.embedder import embed_query
from app.retrieval.retriever import query_documents


def run_tests(offline: bool = False):
    client = TestClient(app)

    print("1. Testing GET /api/health ...")
    r = client.get("/api/health")
    assert r.status_code == 200, r.text
    health = r.json()
    assert health["status"] == "healthy"
    assert health["document_count"] >= 10
    assert health["collection_count"] > 0
    print(f"   PASS: {health}")

    print("2. Testing GET /api/documents ...")
    r = client.get("/api/documents")
    assert r.status_code == 200, r.text
    docs = r.json()
    assert len(docs["categories"]) == 10
    assert docs["total_documents"] >= 10
    print(f"   PASS: {docs['total_documents']} documents across {len(docs['active_categories'])} categories")

    print("3. Testing GET /api/dashboard ...")
    r = client.get("/api/dashboard")
    assert r.status_code == 200, r.text
    dash = r.json()
    assert dash["total_documents"] >= 10
    assert len(dash["available_categories"]) == 10
    print(f"   PASS: Dashboard returned {dash['total_chunks']} chunks")

    print("4. Testing PDF Upload via POST /api/ingest (with page number tracking) ...")
    pdf_path = Path(__file__).parent / "data" / "sample_pdfs" / "Sample_Privilege_Savings_Brochure.pdf"
    assert pdf_path.exists(), f"Missing sample PDF: {pdf_path}"
    with open(pdf_path, "rb") as f:
        r = client.post(
            "/api/ingest",
            files={"file": ("Sample_Privilege_Savings_Brochure.pdf", f, "application/pdf")},
            data={
                "banking_category": "Savings Accounts",
                "source": "Sample Privilege Savings Brochure",
            },
        )
    assert r.status_code == 200, r.text
    ingest_res = r.json()
    uploaded_id = ingest_res["document"]["id"]
    assert ingest_res["chunks_stored"] >= 2
    assert ingest_res["document"]["page_count"] == 2
    print(f"   PASS: Uploaded '{uploaded_id}' ({ingest_res['chunks_stored']} chunks, 2 pages)")

    print("5. Verifying PDF page_number metadata in ChromaDB retrieval ...")
    emb = embed_query("Privilege Savings Account Monthly Average Balance 25000 Platinum Debit Card")
    hits = query_documents(emb, top_k=5, where={"document_id": uploaded_id})
    assert len(hits) > 0
    assert all(isinstance(h["metadata"].get("page_number"), int) and h["metadata"]["page_number"] >= 1 for h in hits)
    print(f"   PASS: Retrieved chunks with page numbers {[h['metadata']['page_number'] for h in hits]}")

    print("6. Testing PII Guardrails on /api/customer/analyze and /api/customer/summarize ...")
    r = client.post(
        "/api/customer/analyze",
        json={
            "customer_type": "Salaried",
            "monthly_income": "60000",
            "requirement": "Card number 4111 2222 3333 4444 check",
            "existing_relationship": "None",
            "priority": "Low fees",
        },
    )
    assert r.status_code == 400, f"Expected 400 for PII, got {r.status_code}"
    r2 = client.post(
        "/api/customer/summarize",
        json={"notes": "Customer shared PAN ABCDE1234F and asked about savings account."},
    )
    assert r2.status_code == 400, f"Expected 400 for PAN PII, got {r2.status_code}"
    print("   PASS: PII rejection verified (400 Bad Request)")

    if not offline:
        print("7. Testing POST /api/chat (Normal + PDF citation) ...")
        r = client.post(
            "/api/chat",
            json={"question": "What is the Monthly Average Balance for Privilege Savings Account?"},
        )
        assert r.status_code == 200, r.text
        chat_res = r.json()
        assert "25,000" in chat_res["answer"] or "25000" in chat_res["answer"]
        assert any(s.get("page_number") in (1, 2) for s in chat_res["sources"])
        print(f"   PASS: Chat answered with {len(chat_res['sources'])} sources (including PDF page citations)")

        print("8. Testing POST /api/compare ...")
        r = client.post(
            "/api/compare",
            json={"product_a": "Fixed Deposits", "product_b": "Recurring Deposits"},
        )
        assert r.status_code == 200, r.text
        comp = r.json()
        assert len(comp.get("rows", [])) == 7
        print(f"   PASS: Comparison returned {len(comp['rows'])} parameter rows")

        print("9. Testing POST /api/sales/objection ...")
        r = client.post(
            "/api/sales/objection",
            json={"objection": "The charges seem too high.", "product_context": "Credit Cards"},
        )
        assert r.status_code == 200, r.text
        obj = r.json()
        assert obj.get("concern_understanding") and obj.get("suggested_response") and obj.get("follow_up_question")
        assert len(obj.get("disclosures_and_limitations", [])) >= 1
        print("   PASS: Ethical objection response generated with disclosures and follow-up")

        print("10. Testing POST /api/customer/analyze ...")
        r = client.post(
            "/api/customer/analyze",
            json={
                "customer_type": "Salaried individual",
                "monthly_income": "₹60,000",
                "requirement": "Saving money for future expenses",
                "existing_relationship": "No existing relationship with the bank",
                "priority": "Easy access to funds",
            },
        )
        assert r.status_code == 200, r.text
        ana = r.json()
        assert len(ana.get("relevant_categories", [])) >= 1
        assert len(ana.get("missing_information", [])) >= 1
        assert "not" in ana.get("disclaimer", "").lower()
        print(f"   PASS: Customer analysis identified categories: {ana['relevant_categories']}")

        print("11. Testing POST /api/customer/summarize ...")
        r = client.post(
            "/api/customer/summarize",
            json={
                "notes": (
                    "Customer is interested in opening a savings account. Currently maintains an "
                    "account with another bank. Wants to understand minimum balance requirements "
                    "and digital banking features. Requested a follow-up next week."
                )
            },
        )
        assert r.status_code == 200, r.text
        summ = r.json()
        assert summ.get("customer_requirement") and summ.get("follow_up_action") and summ.get("formatted_text")
        print("   PASS: Interaction summary generated with copy-ready formatted_text")

    print("12. Testing DELETE /api/documents/{id} (cleanup uploaded test PDF) ...")
    r = client.delete(f"/api/documents/{uploaded_id}")
    assert r.status_code == 200, r.text
    del_res = r.json()
    assert del_res["deleted_chunks"] >= 2
    r_missing = client.delete(f"/api/documents/{uploaded_id}")
    assert r_missing.status_code == 404
    print(f"   PASS: Deleted '{uploaded_id}' safely ({del_res['deleted_chunks']} chunks removed, 404 on repeat)")

    print("\nALL REQUESTED TESTS PASSED!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true", help="Skip live Gemini API calls")
    args = parser.parse_args()
    run_tests(offline=args.offline)
