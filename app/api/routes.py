from fastapi import APIRouter, UploadFile, File
from pydantic import BaseModel
import uuid
from app.services import parser, chunking, embeddings, vector_store, retrieval, guardrails, confidence, extraction, database

router = APIRouter()

class QueryRequest(BaseModel):
    question: str

@router.post("/upload")
async def upload(file: UploadFile = File(...)):
    content = await file.read()
    text = parser.parse_document(content, file.filename)
    chunks = chunking.chunk_text(text)
    vectors = embeddings.embed_chunks(chunks)
    
    doc_id = str(uuid.uuid4())
    database.insert_document(doc_id, file.filename, text)
    database.insert_chunks(doc_id, chunks)
    vector_store.store_vectors(vectors)

    return {"message": "Uploaded", "chunks": len(chunks), "doc_id": doc_id}


@router.post("/ask")
def ask(req: QueryRequest):
    query_vec = embeddings.embed_query(req.question)
    results = vector_store.search(query_vec)

    if not results or not guardrails.passes_similarity(results):
        return {
            "answer": "Not found in document", 
            "confidence": 0, 
            "sources": []
        }

    context = retrieval.build_context(results)
    answer = retrieval.generate_answer(context, req.question)
    conf = confidence.compute_confidence(results, answer, context)

    return {
        "answer": answer,
        "sources": [r['text'] for r in results],
        "confidence": conf
    }


@router.post("/extract")
def extract_data():
    text = database.get_document_text()
    if not text:
        return {"error": "No document uploaded yet"}
    return extraction.extract_fields(text)