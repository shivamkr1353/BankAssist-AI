"""
LLM Generator — Sends prompts to the Gemini API and returns generated answers.

The generator receives retrieved context chunks + the user's question,
constructs a grounded prompt, and calls the Gemini API via google.genai SDK.
"""

from google import genai
from typing import List, Dict
from app.config import LLM_API_KEY, LLM_MODEL


def _get_client() -> genai.Client:
    """Initialize and return the Google Gen AI client."""
    if not LLM_API_KEY:
        raise ValueError(
            "GEMINI_API_KEY is not set. "
            "Please set it in your .env file or environment. "
            "Get a key at: https://aistudio.google.com/app/apikey"
        )
    return genai.Client(api_key=LLM_API_KEY)


def generate_answer(question: str, context_chunks: List[Dict]) -> str:
    """
    Generate an answer using the Gemini API with retrieved context.
    
    This is the core of the RAG pipeline — the LLM receives ONLY
    the retrieved context and must base its answer on that context.
    
    Args:
        question: The user's question.
        context_chunks: List of retrieved chunks (each has 'text' and 'metadata').
    
    Returns:
        The generated answer string.
    """
    client = _get_client()
    
    # Build the context section from retrieved chunks
    context_text = _build_context(context_chunks)
    
    # Build the full prompt
    prompt = _build_prompt(question, context_text)
    
    # Call the Gemini API
    try:
        response = client.models.generate_content(
            model=LLM_MODEL,
            contents=prompt,
        )
        return response.text
    except Exception as e:
        raise RuntimeError(f"LLM generation failed: {str(e)}")


def _build_context(chunks: List[Dict]) -> str:
    """
    Format the retrieved chunks into a context string for the prompt.
    
    Each chunk is labelled with its source and topic so the LLM
    can reference where information came from.
    """
    if not chunks:
        return "No relevant context was found in the knowledge base."
    
    context_parts = []
    for i, chunk in enumerate(chunks, 1):
        source = chunk["metadata"].get("document_name", "Unknown")
        topic = chunk["metadata"].get("topic", "General")
        text = chunk["text"]
        context_parts.append(
            f"--- Source {i}: {source} (Topic: {topic}) ---\n{text}"
        )
    
    return "\n\n".join(context_parts)


def _build_prompt(question: str, context: str) -> str:
    """
    Construct the prompt that will be sent to the LLM.
    
    The prompt instructs the LLM to:
    1. Answer ONLY based on the provided context.
    2. Not invent or fabricate information.
    3. Clearly state when information is insufficient.
    4. Keep answers clear and understandable.
    """
    return f"""You are an SAP knowledge assistant. Your job is to answer questions about SAP systems, modules, business processes, and troubleshooting using ONLY the context provided below.

RULES:
1. Answer the question using ONLY the information in the provided context.
2. Do NOT invent or fabricate any information.
3. If the context does not contain enough information to answer the question, clearly state: "I don't have sufficient information in the knowledge base to fully answer this question."
4. Keep your answer clear, well-structured, and easy to understand.
5. When relevant, mention SAP transaction codes, module names, and business process names.
6. If the context mentions related processes or modules, briefly mention them.
7. Use bullet points or numbered lists for clarity when appropriate.

CONTEXT:
{context}

QUESTION:
{question}

ANSWER:"""

