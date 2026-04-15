import faiss
import numpy as np
import os

INDEX_PATH = "logistics.index"
DIMENSION = 384

index = faiss.IndexFlatL2(DIMENSION)

if os.path.exists(INDEX_PATH):
    index = faiss.read_index(INDEX_PATH)

def store_vectors(vectors):
    global index
    # For POC, we reset and re-add if we want a fresh start per upload, 
    # OR we append if we want multiple docs. 
    # Requirement says "upload a document", usually implying one at a time interaction.
    # Let's append to allow multiple docs in the same index.
    index.add(np.array(vectors))
    faiss.write_index(index, INDEX_PATH)

def clear_index():
    global index
    index = faiss.IndexFlatL2(DIMENSION)
    if os.path.exists(INDEX_PATH):
        os.remove(INDEX_PATH)

def search(query_vec, k=3):
    if index.ntotal == 0:
        return []
    D, I = index.search(np.array([query_vec]), k)
    results = []
    from app.services import database
    for i, d in zip(I[0], D[0]):
        if i == -1: continue
        text = database.get_chunk_text_by_index(int(i))
        results.append({"text": text, "score": float(d)})
    return results

