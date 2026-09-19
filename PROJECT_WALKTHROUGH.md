# Project Walkthrough — 2-Minute Interview Explanation

Use this script when an interviewer asks: *"Tell me about a project you've worked on."*

---

## The Script

> I built an **SAP Intelligence & Knowledge Navigator** — a web-based assistant that answers SAP-related questions using a technique called **Retrieval-Augmented Generation**, or RAG.
>
> **The problem** I wanted to solve is that SAP has vast technical documentation across many modules like SD, MM, and FI, plus business processes like Order-to-Cash and Procure-to-Pay. Finding specific answers quickly can be challenging, especially for consultants dealing with troubleshooting.
>
> **How it works** — the system has two main pipelines:
>
> First, the **ingestion pipeline**. I created a knowledge base of 14 SAP documents and 5 synthetic incident reports. These documents are loaded, split into smaller chunks of about 500 characters with overlap, and then each chunk is converted into a numerical vector — called an embedding — using a model called all-MiniLM-L6-v2 from sentence-transformers. These embeddings are stored in ChromaDB, which is a vector database.
>
> Second, the **query pipeline**. When a user asks a question like "Why might a sales order fail?", the question is also converted into an embedding using the same model. ChromaDB then performs a similarity search to find the 5 most relevant document chunks. These chunks are passed as context to Google's Gemini API, which generates an answer grounded in the retrieved information. The answer is displayed along with the source documents.
>
> **The tech stack** is React with Vite for the frontend, Python with FastAPI for the backend, ChromaDB for vector storage, sentence-transformers for embeddings, and the Gemini API for text generation.
>
> **Key design decisions**: I deliberately didn't use LangChain because I wanted the RAG pipeline to be explicit and understandable — every step is visible in the code. The LLM is instructed not to hallucinate and to clearly state when it doesn't have enough information.
>
> **What I learned**: How embeddings capture semantic meaning, how vector similarity search works, the importance of chunking strategies, and how prompt engineering affects answer quality. I also learned about the trade-offs between different approaches like RAG versus fine-tuning.

---

## Key Points to Emphasize

1. **You understand RAG end-to-end** — not just using a framework, but knowing how each component works.
2. **Domain relevance** — You chose SAP because it's directly relevant to the consulting role.
3. **Practical decisions** — You can explain why you chose each technology.
4. **Honest scope** — It's a portfolio project with synthetic data, not a production system.

## If They Ask Follow-Up Questions

- **"How does embedding work?"** → Text is converted to a 384-dimensional vector that captures its meaning. Similar texts produce similar vectors.
- **"What's the difference between this and just asking ChatGPT?"** → RAG provides source attribution, reduces hallucinations, and can work with private/proprietary knowledge.
- **"How would you scale this?"** → Use a managed vector DB like Pinecone, add caching, async ingestion, and deploy behind a load balancer.
- **"What would you improve?"** → Hybrid search (keyword + semantic), conversation memory, re-ranking, and better chunking strategies.
