"""
LLM Generator — Sends grounded prompts to the Gemini API via google.genai SDK.

Handles:
1. Conversational Banking Q&A
2. Structured Banking Product Comparison
3. Ethical Sales Objection Handling
4. Educational Customer Requirement Analysis
5. Customer Interaction Summarization
"""

import json
import re
from typing import Dict, List, Optional

from google import genai
from google.genai import types

from app.config import BANKING_CATEGORIES, LLM_API_KEY, LLM_MODEL


def _get_client() -> genai.Client:
    """Initialize and return the Google Gen AI client."""
    if not LLM_API_KEY or LLM_API_KEY == "your_gemini_api_key_here":
        raise ValueError(
            "GEMINI_API_KEY is not configured. "
            "Please set a valid key in backend/.env."
        )
    return genai.Client(api_key=LLM_API_KEY)


def _call_gemini(prompt: str, expect_json: bool = False) -> str:
    """Call the Gemini API with consistent error handling."""
    client = _get_client()
    try:
        config = (
            types.GenerateContentConfig(response_mime_type="application/json")
            if expect_json
            else None
        )
        response = client.models.generate_content(
            model=LLM_MODEL,
            contents=prompt,
            config=config,
        )
        return (response.text or "").strip()
    except Exception as exc:
        raise RuntimeError(f"LLM generation failed: {str(exc)}")


def _parse_json_response(raw_text: str) -> Dict:
    """Parse JSON safely from Gemini output, stripping optional markdown code fences."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        raise RuntimeError("Model response could not be parsed as structured JSON.")


def _build_context(chunks: List[Dict]) -> str:
    """Format retrieved chunks with document name, category, source, and page number."""
    if not chunks:
        return "No relevant context was found in the knowledge base."

    context_parts = []
    for i, chunk in enumerate(chunks, 1):
        meta = chunk["metadata"]
        doc_name = meta.get("document_name", "Unknown")
        category = meta.get("banking_category", meta.get("topic", "General"))
        source = meta.get("source", "Knowledge Base")
        page_num = meta.get("page_number")
        page_label = f", Page {page_num}" if page_num else ""
        context_parts.append(
            f"--- Source {i}: {doc_name} | Category: {category}{page_label} | Source: {source} ---\n"
            f"{chunk['text']}"
        )

    return "\n\n".join(context_parts)


def generate_answer(
    question: str,
    context_chunks: List[Dict],
    history: Optional[List[Dict]] = None,
) -> str:
    """Generate a strictly grounded banking knowledge answer using Gemini."""
    context_text = _build_context(context_chunks)

    history_block = ""
    if history:
        recent = history[-4:]
        lines = []
        for msg in recent:
            role = "Executive" if msg.get("role") == "user" else "BankAssist AI"
            lines.append(f"{role}: {msg.get('content', '')}")
        history_block = "RECENT CONVERSATION CONTEXT (for follow-up reference only):\n" + "\n".join(lines) + "\n\n"

    prompt = f"""You are BankAssist AI, a banking knowledge and sales copilot designed to help banking sales executives and relationship managers.

STRICT GROUNDING RULES:
1. Answer ONLY using the information explicitly present in the RETRIEVED CONTEXT below.
2. NEVER invent, guess, or extrapolate product features, interest rates, fees, charges, minimum balances, or eligibility criteria.
3. If the retrieved context does not contain enough information to answer the question, clearly state:
   "The knowledge base does not contain sufficient information to answer this fully." and explain briefly what is missing or what documents would help.
4. Cite the relevant document name (and page number if shown in the source header) naturally in your response.
5. Maintain an ethical, transparent, customer-centric tone. Always highlight key conditions, fees, or limitations mentioned in the source documents.
6. Use clear headings or bullet points where helpful.

{history_block}RETRIEVED CONTEXT:
{context_text}

QUESTION:
{question}

ANSWER:"""

    return _call_gemini(prompt, expect_json=False)


def generate_product_comparison(
    product_a: str,
    product_b: str,
    chunks_a: List[Dict],
    chunks_b: List[Dict],
) -> Dict:
    """Generate a structured comparison table between two banking products from retrieved context."""
    context_a = _build_context(chunks_a)
    context_b = _build_context(chunks_b)

    prompt = f"""You are BankAssist AI. Compare the two banking products below using ONLY the retrieved context for each product.

CRITICAL RULES:
1. Compare across these exact 7 parameters:
   - "Product features"
   - "Eligibility"
   - "Minimum balance"
   - "Fees and charges"
   - "Interest rates"
   - "Documentation requirements"
   - "Important conditions"
2. NEVER invent financial figures, interest rates, fees, or eligibility rules.
3. If a parameter is NOT stated in the retrieved documents for one of the products, write exactly: "Not available in uploaded documents."
4. Keep each cell concise, accurate, and grounded.

PRODUCT A: {product_a}
RETRIEVED CONTEXT FOR PRODUCT A:
{context_a}

PRODUCT B: {product_b}
RETRIEVED CONTEXT FOR PRODUCT B:
{context_b}

Return a valid JSON object with this exact schema:
{{
  "product_a": "{product_a}",
  "product_b": "{product_b}",
  "summary": "2-3 sentence objective comparison summary based solely on the documents.",
  "rows": [
    {{
      "parameter": "Product features",
      "product_a_value": "...",
      "product_b_value": "..."
    }},
    {{
      "parameter": "Eligibility",
      "product_a_value": "...",
      "product_b_value": "..."
    }},
    {{
      "parameter": "Minimum balance",
      "product_a_value": "...",
      "product_b_value": "..."
    }},
    {{
      "parameter": "Fees and charges",
      "product_a_value": "...",
      "product_b_value": "..."
    }},
    {{
      "parameter": "Interest rates",
      "product_a_value": "...",
      "product_b_value": "..."
    }},
    {{
      "parameter": "Documentation requirements",
      "product_a_value": "...",
      "product_b_value": "..."
    }},
    {{
      "parameter": "Important conditions",
      "product_a_value": "...",
      "product_b_value": "..."
    }}
  ]
}}"""

    raw = _call_gemini(prompt, expect_json=True)
    return _parse_json_response(raw)


def generate_objection_response(
    objection: str,
    product_context: Optional[str],
    context_chunks: List[Dict],
) -> Dict:
    """Generate an ethical, document-grounded sales objection handling guide."""
    context_text = _build_context(context_chunks)
    product_line = f"Product / Category Focus: {product_context}" if product_context else "Product / Category Focus: General Banking"

    prompt = f"""You are BankAssist AI, an ethical banking sales copilot helping a banking sales executive respond to a customer objection.

ETHICAL & GROUNDING RULES:
1. Base all product benefits, charges, and limitations ONLY on the RETRIEVED CONTEXT below.
2. If the context lacks specific details for a claim, do NOT invent rates or features — state that details should be verified in official product schedules.
3. Responses MUST be ethical, respectful, and customer-centric:
   - Never use pressure tactics, urgency tricks, or misleading claims.
   - Never hide charges, lock-ins, or limitations.
   - Recommend understanding the customer's actual requirements before pitching any product.

{product_line}
CUSTOMER OBJECTION: "{objection}"

RETRIEVED CONTEXT:
{context_text}

Return a valid JSON object with this exact schema:
{{
  "concern_understanding": "Empathetic explanation of the customer's underlying concern.",
  "suggested_response": "Respectful, consultative script/response for the sales executive that starts by acknowledging the concern and seeking to understand their needs.",
  "supported_benefits": [
    "Benefit 1 grounded in retrieved documents",
    "Benefit 2 grounded in retrieved documents"
  ],
  "disclosures_and_limitations": [
    "Important charge, condition, or limitation that must be disclosed honestly"
  ],
  "follow_up_question": "One open-ended, needs-discovery follow-up question to understand the customer's goals.",
  "ethical_note": "Brief reminder on ethical, needs-first advisory."
}}"""

    raw = _call_gemini(prompt, expect_json=True)
    return _parse_json_response(raw)


def generate_customer_analysis(profile: Dict, context_chunks: List[Dict]) -> Dict:
    """Generate an educational product-discovery analysis for a synthetic customer profile."""
    context_text = _build_context(context_chunks)
    categories_str = ", ".join(BANKING_CATEGORIES)

    prompt = f"""You are BankAssist AI acting as an educational product-discovery assistant for a banking sales executive.

CRITICAL SAFETY & GROUNDING RULES:
1. This is an educational product-discovery assistant, NOT an automated credit approval, underwriting, or financial eligibility engine.
2. NEVER guarantee approval or claim a customer definitively qualifies for any loan, credit card, or credit limit.
3. Base all product facts, indicative requirements, and conditions strictly on the RETRIEVED CONTEXT below. Do NOT invent rates or fees.
4. Valid banking categories: {categories_str}

SYNTHETIC CUSTOMER SCENARIO:
- Customer Type: {profile.get('customer_type')}
- Monthly Income: {profile.get('monthly_income') or 'Not specified'}
- Primary Requirement: {profile.get('requirement')}
- Existing Relationship: {profile.get('existing_relationship')}
- Priority: {profile.get('priority')}
- Additional Notes: {profile.get('additional_notes') or 'None'}

RETRIEVED PRODUCT KNOWLEDGE:
{context_text}

Return a valid JSON object with this exact schema:
{{
  "requirement_summary": "Clear summary of what the customer is trying to achieve and their key priorities.",
  "relevant_categories": ["Category 1", "Category 2"],
  "product_recommendations": [
    {{
      "category": "Matching Banking Category",
      "product_name": "Product name from retrieved docs",
      "why_relevant": "Why this product aligns with the stated requirement and priority",
      "supporting_details": "Key facts (features, balance/rate/documents) grounded in retrieved context",
      "important_conditions": "Limitations, charges, or underwriting notes to clarify with the customer"
    }}
  ],
  "missing_information": [
    "Specific piece of information missing from the scenario that the executive should clarify"
  ],
  "suggested_questions": [
    "Consultative discovery question 1",
    "Consultative discovery question 2"
  ],
  "disclaimer": "Educational product-discovery guidance only. This tool does not perform credit underwriting or guarantee product/loan approval."
}}"""

    raw = _call_gemini(prompt, expect_json=True)
    return _parse_json_response(raw)


def generate_interaction_summary(notes: str, context_chunks: List[Dict]) -> Dict:
    """Structure raw sales executive interaction notes into a clean follow-up summary."""
    context_text = _build_context(context_chunks) if context_chunks else "No additional context needed."

    prompt = f"""You are BankAssist AI. Convert the raw customer interaction notes below into a structured, factual call/meeting summary for a banking sales executive.

RULES:
1. Capture facts accurately from the interaction notes. Do NOT invent customer commitments, account numbers, or promises not present in the notes.
2. Use retrieved product context only to frame accurate pending questions or next-step reminders (e.g., reminding to share official schedule of charges or KYC checklist).

INTERACTION NOTES:
{notes}

OPTIONAL PRODUCT REFERENCE CONTEXT:
{context_text}

Return a valid JSON object with this exact schema:
{{
  "customer_requirement": "Concise summary of the customer's stated requirement.",
  "products_discussed": ["Product 1", "Product 2"],
  "customer_concerns": ["Concern or question raised by the customer"],
  "information_provided": "Summary of information shared during the interaction (or 'Not specified in notes' if unclear).",
  "pending_questions": ["Open question or item needing clarification"],
  "suggested_next_steps": ["Actionable, ethical next step for the executive"],
  "follow_up_action": "Clear follow-up timeline and owner action."
}}"""

    raw = _call_gemini(prompt, expect_json=True)
    return _parse_json_response(raw)
