import os

# Temel Yapılandırma Parametreleri
MODEL_CHAT_NAME = "phi-3.5-mini"
MODEL_EMBEDDING_NAME = "qwen3-embedding-0.6b"

# Metin parçalama (chunking) ayarları
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# RAG Arama (Retrieval) ayarları
TOP_K_RETRIEVAL = 3

# Dosya yolları ve Veritabanı
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "data", "study_vault.db")
