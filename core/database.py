import os
import sqlite3
import json
import uuid
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional

DB_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "interrogator.db")

def get_now() -> str:
    return datetime.now(timezone.utc).isoformat()

def get_connection():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS conversations (
        id TEXT PRIMARY KEY,
        user_id TEXT,
        title TEXT NOT NULL,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS documents (
        id TEXT PRIMARY KEY,
        conversation_id TEXT NOT NULL,
        file_name TEXT NOT NULL,
        storage_path TEXT NOT NULL,
        file_hash TEXT NOT NULL,
        file_size INTEGER NOT NULL,
        page_count INTEGER NOT NULL,
        status TEXT NOT NULL,
        created_at TEXT NOT NULL,
        FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
    )
    """)
    
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id TEXT PRIMARY KEY,
        conversation_id TEXT NOT NULL,
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        citations TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
    )
    """)
    
    conn.commit()
    conn.close()

# Initialize tables immediately
init_db()

# --- Conversation Operations ---

def create_conversation(title: str = "New Conversation", user_id: str = "default_user") -> Dict[str, Any]:
    conv_id = str(uuid.uuid4())
    now = get_now()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO conversations (id, user_id, title, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
        (conv_id, user_id, title, now, now)
    )
    conn.commit()
    conn.close()
    return {"id": conv_id, "user_id": user_id, "title": title, "created_at": now, "updated_at": now}

def list_conversations(user_id: str = "default_user") -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM conversations WHERE user_id = ? ORDER BY updated_at DESC",
        (user_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_conversation(conv_id: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM conversations WHERE id = ?", (conv_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def rename_conversation(conv_id: str, new_title: str):
    conn = get_connection()
    cursor = conn.cursor()
    now = get_now()
    cursor.execute(
        "UPDATE conversations SET title = ?, updated_at = ? WHERE id = ?",
        (new_title, now, conv_id)
    )
    conn.commit()
    conn.close()

def delete_conversation(conv_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM messages WHERE conversation_id = ?", (conv_id,))
    cursor.execute("DELETE FROM documents WHERE conversation_id = ?", (conv_id,))
    cursor.execute("DELETE FROM conversations WHERE id = ?", (conv_id,))
    conn.commit()
    conn.close()

# --- Message Operations ---

def add_message(conv_id: str, role: str, content: str, citations: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    msg_id = str(uuid.uuid4())
    now = get_now()
    citations_json = json.dumps(citations or [])
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO messages (id, conversation_id, role, content, citations, created_at) VALUES (?, ?, ?, ?, ?, ?)",
        (msg_id, conv_id, role, content, citations_json, now)
    )
    # Update conversation's updated_at
    cursor.execute("UPDATE conversations SET updated_at = ? WHERE id = ?", (now, conv_id))
    conn.commit()
    conn.close()
    return {"id": msg_id, "conversation_id": conv_id, "role": role, "content": content, "citations": citations or [], "created_at": now}

def get_messages(conv_id: str) -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM messages WHERE conversation_id = ? ORDER BY created_at ASC",
        (conv_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    
    results = []
    for r in rows:
        d = dict(r)
        if d.get("citations"):
            try:
                d["citations"] = json.loads(d["citations"])
            except Exception:
                d["citations"] = []
        else:
            d["citations"] = []
        results.append(d)
    return results

# --- Document Operations ---

def add_document(conv_id: str, file_name: str, storage_path: str, file_hash: str, file_size: int, page_count: int) -> Dict[str, Any]:
    doc_id = str(uuid.uuid4())
    now = get_now()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO documents (id, conversation_id, file_name, storage_path, file_hash, file_size, page_count, status, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, 'indexed', ?)""",
        (doc_id, conv_id, file_name, storage_path, file_hash, file_size, page_count, now)
    )
    conn.commit()
    conn.close()
    return {
        "id": doc_id, "conversation_id": conv_id, "file_name": file_name,
        "storage_path": storage_path, "file_hash": file_hash, "file_size": file_size,
        "page_count": page_count, "status": "indexed", "created_at": now
    }

def get_documents(conv_id: str) -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM documents WHERE conversation_id = ?", (conv_id,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def is_document_already_indexed(conv_id: str, file_hash: str) -> bool:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM documents WHERE conversation_id = ? AND file_hash = ?", (conv_id, file_hash))
    row = cursor.fetchone()
    conn.close()
    return row is not None
