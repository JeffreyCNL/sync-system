import sqlite3
import uuid
from datetime import datetime

DB_FILE = 'documents.db'

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create documents table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS documents (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create index for faster queries
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_updated_at ON documents(updated_at)
    ''')
    
    conn.commit()
    conn.close()

def get_all_documents():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM documents ORDER BY updated_at DESC')
    documents = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return documents

def get_document(document_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM documents WHERE id = ?', (document_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None

def create_document(title, content):
    document_id = str(uuid.uuid4())
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO documents (id, title, content, updated_at)
        VALUES (?, ?, ?, CURRENT_TIMESTAMP)
    ''', (document_id, title, content))
    conn.commit()
    conn.close()
    return get_document(document_id)

def update_document(document_id, title, content):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE documents 
        SET title = ?, content = ?, updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    ''', (title, content, document_id))
    conn.commit()
    changes = cursor.rowcount
    conn.close()
    
    if changes == 0:
        return None
    return get_document(document_id)

def delete_document(document_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM documents WHERE id = ?', (document_id,))
    conn.commit()
    changes = cursor.rowcount
    conn.close()
    return changes > 0

