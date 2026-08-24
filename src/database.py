import sqlite3
import os
import numpy as np
from src.config import DB_PATH

def get_connection():
    """Veritabanı bağlantısı oluşturur ve döndürür."""
    return sqlite3.connect(DB_PATH)

def init_db():
    """Tabloları oluşturur. (Yoksa)"""
    # data/ klasörünün var olduğundan emin ol
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_connection()
    cursor = conn.cursor()
    
    # Döküman parçaları ve vektörleri saklayan tablo
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS document_chunks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_document TEXT NOT NULL,
        chunk_index INTEGER NOT NULL,
        content TEXT NOT NULL,
        embedding BLOB NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    
    # Kullanıcı sınav geçmişi ve performans verileri
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS quiz_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        quiz_title TEXT NOT NULL,
        score INTEGER NOT NULL,
        total_questions INTEGER NOT NULL,
        gap_analysis TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)
    
    conn.commit()
    conn.close()

def insert_chunk(source_document: str, chunk_index: int, content: str, embedding_list: list):
    """Metin parçasını ve hesaplanan vektörü (embedding) veritabanına kaydeder."""
    # Vektörü SQLite'da saklayabilmek için NumPy float32 formatında serialize ediyoruz (BLOB)
    embedding_array = np.array(embedding_list, dtype=np.float32)
    embedding_blob = embedding_array.tobytes()
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO document_chunks (source_document, chunk_index, content, embedding)
        VALUES (?, ?, ?, ?)
    """, (source_document, chunk_index, content, embedding_blob))
    
    conn.commit()
    conn.close()

def get_all_chunks():
    """Veritabanındaki tüm metin parçalarını ve vektörlerini Kosinüs benzerliği hesabı için çeker."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, source_document, content, embedding FROM document_chunks")
    rows = cursor.fetchall()
    conn.close()
    
    results = []
    for row in rows:
        embedding_blob = row[3]
        # BLOB'u tekrar NumPy array formatına çeviriyoruz
        embedding_array = np.frombuffer(embedding_blob, dtype=np.float32)
        results.append({
            "id": row[0],
            "source_document": row[1],
            "content": row[2],
            "embedding": embedding_array
        })
        
    return results

def save_quiz_history(quiz_title: str, score: int, total_questions: int, gap_analysis: str):
    """Sınav sonuçlarını ve AI tarafından üretilen eksik analizi raporunu kaydeder."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO quiz_history (quiz_title, score, total_questions, gap_analysis)
        VALUES (?, ?, ?, ?)
    """, (quiz_title, score, total_questions, gap_analysis))
    conn.commit()
    conn.close()

# Modül import edildiğinde doğrudan tabloyu kontrol et/oluştur
init_db()
