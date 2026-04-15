import sqlite3
import os

DB_PATH = "logistics.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id TEXT PRIMARY KEY,
            filename TEXT,
            text_content TEXT,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doc_id TEXT,
            chunk_index INTEGER,
            text_content TEXT,
            FOREIGN KEY(doc_id) REFERENCES documents(id)
        )
    """)
    conn.commit()
    conn.close()

def insert_document(doc_id: str, filename: str, text_content: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO documents (id, filename, text_content) VALUES (?, ?, ?)",
        (doc_id, filename, text_content)
    )
    conn.commit()
    conn.close()

def insert_chunks(doc_id: str, chunks: list[str]):
    conn = get_connection()
    cursor = conn.cursor()
    for i, text in enumerate(chunks):
        cursor.execute(
            "INSERT INTO chunks (doc_id, chunk_index, text_content) VALUES (?, ?, ?)",
            (doc_id, i, text)
        )
    conn.commit()
    conn.close()

def get_document_text(doc_id: str = None) -> str:
    # If no doc_id is provided, get the most recent one for POC simplicity
    conn = get_connection()
    cursor = conn.cursor()
    if doc_id:
        cursor.execute("SELECT text_content FROM documents WHERE id = ?", (doc_id,))
    else:
        cursor.execute("SELECT text_content FROM documents ORDER BY uploaded_at DESC LIMIT 1")
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else ""

def get_chunk_text_by_index(chunk_total_index: int) -> str:
    # In Faiss, we add chunks sequentially across all docs.
    # To map Faiss sequence id to chunk text, we fetch order by auto-increment chunk ID
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT text_content FROM chunks ORDER BY id ASC LIMIT 1 OFFSET ?", (chunk_total_index,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else ""

def get_all_chunks_count() -> int:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM chunks")
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else 0
