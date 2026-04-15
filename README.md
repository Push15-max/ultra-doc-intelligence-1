# Ultra Doc Intelligence

AI-Powered Logistics Document Assistant for automated processing, RAG-based Q&A, and structured shipment extraction.

## Architecture

The system is built with a modern 3-tier architecture:
- **Frontend**: Streamlit-based "Glassmorphism" UI for intuitive document interaction.
- **Backend**: FastAPI providing robust REST endpoints for ingestion, retrieval, and extraction.
- **Intelligence**: 
  - **Vector Store**: FAISS (Facebook AI Similarity Search) for blazing-fast semantic retrieval.
  - **Storage**: SQLite for persistent document and chunk management.
  - **LLM**: Gemini 2.0/2.5 Flash for high-accuracy reasoning and structured data generation.

## Chunking Strategy

To handle large documents efficiently while preserving context:
- **Method**: Word-based sliding window.
- **Chunk Size**: 400 words (optimized for Gemini's context window).
- **Overlap**: 50 words (ensures context continuity across chunk boundaries).
- **Implementation**: `app/services/chunking.py`

## Retrieval Method

The RAG (Retrieval-Augmented Generation) pipeline ensures the AI stays grounded:
- **Embedding Model**: `all-MiniLM-L6-v2` (Sentence-Transformers).
- **Search**: L2 Distance similarity search via FAISS (`IndexFlatL2`).
- **Context Assembly**: Top-3 relevant chunks are retrieved and joined to form the LLM context.

## Guardrails Approach

To prevent hallucinations and out-of-document answers:
- **Similarity Thresholding**: If the best matching chunk has an L2 distance > `1.5` (defined in `config.py`), the system refuses to answer.
- **Zero-Matches Logic**: Prevents the LLM from "guessing" information not present in the uploaded text.

## Confidence Scoring

Every answer includes a match score to help users judge reliability:
- **Formula**: `0.6 * Semantic_Similarity + 0.4 * Keyword_Coverage`
- **Similarity**: Normalized inverse of the retrieval distance.
- **Coverage**: Exact word overlap between the generated answer and the provided context.

## Failure Cases

- **Poor OCR/Parsing**: Hand-written text or extremely low-resolution scans may result in "garbage in, garbage out."
- **Rate Limits**: Heavy use may trigger Gemini API `429` errors (handled with a cascade fallback strategy).
- **Ambiguous Queries**: Extremely vague questions might retrieve irrelevant chunks, lowering confidence.

## Improvement Ideas

- **Hybrid Search**: Combine vector search with Keyword (BM25) search for better accuracy on ID numbers and specific codes.
- **OCR Integration**: Direct integration with Google Cloud Vision for complex multi-column layouts.
- **Multi-modal Extraction**: Feeding document screenshots directly to Gemini for layout-aware extraction.
- **Citation Highlighting**: Pinpointing the exact source location in the original document UI.
