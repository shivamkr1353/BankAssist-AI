# Interview Guide — SAP Intelligence & Knowledge Navigator

This guide contains questions and answers specific to this project implementation. Use it to prepare for your interview at EY.

---

## General RAG Concepts

### What is RAG?
**Retrieval-Augmented Generation (RAG)** is a technique that combines information retrieval with text generation. Instead of relying solely on an LLM's training data, RAG first retrieves relevant documents from a knowledge base and then passes them as context to the LLM. This grounds the LLM's response in actual data.

### Why use RAG?
- **Reduces hallucinations** — The LLM answers from retrieved context, not from memory.
- **Source attribution** — We can show which documents were used to generate the answer.
- **Easy to update** — Just add or modify documents in the knowledge base. No need to retrain the model.
- **Cost-effective** — Much cheaper than fine-tuning an LLM on domain-specific data.

### RAG vs Fine-tuning
| Aspect | RAG | Fine-tuning |
|--------|-----|-------------|
| Cost | Low (API calls only) | High (GPU training) |
| Data needed | Any documents | Structured training data |
| Update speed | Instant (add documents) | Requires retraining |
| Accuracy | Good with good retrieval | Can be very good |
| Hallucination control | Strong (grounded in context) | Moderate |

### What are embeddings?
Embeddings are dense vector representations of text. Each piece of text is converted into a fixed-size array of numbers (in our case, 384 numbers) that captures its meaning. Texts with similar meanings produce similar vectors.

### What is semantic search?
Semantic search finds results based on **meaning** rather than exact keyword matching. For example, searching for "sales process" would also find documents about "Order-to-Cash" because they are semantically related, even though they share no keywords.

### What is vector search?
Vector search is the underlying mechanism for semantic search. It compares the query vector against stored document vectors using a distance metric (like cosine similarity) and returns the closest matches.

### What is ChromaDB?
ChromaDB is an open-source vector database designed for storing and querying embeddings. It stores document text alongside their vector representations and metadata, enabling fast similarity search.

### What is chunking?
Chunking is splitting large documents into smaller pieces. LLMs have context limits, and smaller chunks allow more precise retrieval. If we stored entire documents, the retrieved context might contain too much irrelevant information.

### Why chunk?
- Documents may be too large for the LLM's context window.
- Smaller chunks lead to more precise retrieval.
- Each chunk can be independently scored for relevance.

### What is chunk overlap?
Chunk overlap means that consecutive chunks share some text at their boundaries. In our system, we use 50-character overlap. This prevents information loss at chunk boundaries — if an important sentence was split across two chunks, the overlap ensures it appears fully in at least one chunk.

### What is Top-K?
Top-K is the number of most similar results returned from the vector search. In our system, K=5, meaning we retrieve the 5 most relevant chunks for each question.

### What is cosine similarity?
Cosine similarity measures the angle between two vectors. A value of 1 means identical direction (very similar), 0 means perpendicular (unrelated). ChromaDB uses cosine distance (1 - similarity) internally.

---

## Project-Specific Questions

### Why did you choose SAP?
I'm preparing for a Technology Consulting / SAP role. SAP is a domain with extensive technical documentation, business processes, and troubleshooting knowledge — making it an ideal candidate for RAG. It demonstrates I understand both the technology and the domain.

### Why did you choose ChromaDB?
- **Simple** — Easy to set up with no external server needed.
- **Python-native** — Works well with the rest of the stack.
- **Persistent storage** — Data survives restarts.
- **Good for MVPs** — Perfect for a portfolio project. For production, I'd consider Pinecone, Weaviate, or Qdrant.

### Why did you choose sentence-transformers?
- **Purpose-built for embeddings** — Specifically designed for generating sentence embeddings.
- **Open source** — No API costs for embedding generation.
- **Good quality** — all-MiniLM-L6-v2 provides good quality embeddings while being fast and lightweight.

### Why this embedding model (all-MiniLM-L6-v2)?
- **Lightweight** — Only ~80MB, fast inference.
- **384 dimensions** — Good balance between quality and storage.
- **Well-tested** — One of the most widely used models for semantic search.
- **No GPU required** — Runs efficiently on CPU.

### What happens when a document is uploaded?
1. The **loader** reads the file and extracts text (handles MD, TXT, PDF).
2. The **chunker** splits the text into ~500-character chunks with 50-character overlap.
3. The **embedder** converts each chunk into a 384-dimensional vector using all-MiniLM-L6-v2.
4. The **retriever** stores the chunk text, vector, and metadata in ChromaDB.

### What happens when a user asks a question?
1. The question is sent to the FastAPI backend via `POST /api/query`.
2. The **embedder** converts the question into a vector using the SAME model.
3. **ChromaDB** performs a similarity search to find the Top-5 most relevant chunks.
4. The retrieved chunks are formatted into a context string.
5. A **prompt** is constructed with the context + question + instructions.
6. The prompt is sent to the **Gemini API**.
7. The LLM generates an answer grounded in the context.
8. The answer + source documents are returned to the frontend.

### How does retrieval work?
The question is embedded into the same vector space as the documents. ChromaDB compares the query vector against all stored document vectors using cosine distance and returns the K nearest neighbors.

### How does the LLM get the retrieved information?
The retrieved chunks are formatted into the prompt as labeled "Sources" with their metadata. The prompt instructs the LLM to answer ONLY from these sources and to clearly state when information is insufficient.

### How do you reduce hallucinations?
1. **Explicit instructions** — The prompt tells the LLM not to invent information.
2. **Context-grounding** — The LLM can only use the retrieved context.
3. **Insufficient info handling** — If the context doesn't have enough info, the LLM says so.
4. **Source attribution** — Users can verify the answer against the displayed sources.

### What happens when no relevant document is found?
If ChromaDB returns no results (or the collection is empty), the system returns a message saying no relevant information was found. The LLM is not called in this case. If results are found but aren't highly relevant, the LLM is instructed to state that sufficient information was not found.

### How would you improve the system?
- **Hybrid search** — Combine keyword search with semantic search for better recall.
- **Re-ranking** — Use a cross-encoder to re-rank the initial retrieval results.
- **Conversation memory** — Allow follow-up questions with context from previous exchanges.
- **Document upload UI** — Allow users to upload documents through the interface.
- **Better chunking** — Use semantic chunking (split by topic) instead of fixed-size chunking.
- **Evaluation pipeline** — Implement automated evaluation metrics (RAGAS framework).

### How would you scale it?
- **Managed vector DB** — Move from ChromaDB to Pinecone or Weaviate for production scale.
- **Async processing** — Use background workers for document ingestion.
- **Caching** — Cache frequently asked questions and their answers.
- **Load balancing** — Deploy behind a load balancer with multiple backend instances.
- **GPU inference** — Use GPU for faster embedding generation on large document sets.

### How would you evaluate it?
- **Retrieval quality** — Check if the correct source document appears in the Top-K results.
- **Answer relevance** — Manually review if answers address the question.
- **Groundedness** — Verify that answers are based on retrieved context, not hallucinated.
- **I created an evaluation script** that tests 10 questions and checks if expected sources are retrieved.

### How would this integrate with a real SAP system?
- **SAP Knowledge Base articles** — Ingest official SAP documentation and help articles.
- **SAP Solution Manager** — Pull incident data from Solution Manager.
- **OData APIs** — Connect to SAP systems via OData for live data queries.
- **SAP BTP** — Deploy as an extension on SAP Business Technology Platform.
- **Note:** This project uses synthetic data only. No real SAP system integration exists.

---

## Architecture Walkthrough

*Practice explaining this from memory:*

"The system has two main flows. First, **document ingestion**: SAP knowledge documents are loaded, split into chunks, converted into vector embeddings using sentence-transformers, and stored in ChromaDB. Second, **question answering**: when a user asks a question, it's embedded using the same model, ChromaDB finds the most similar chunks, those chunks are passed as context to the Gemini API, and the LLM generates a grounded answer. The React frontend displays the answer along with the source documents used."
