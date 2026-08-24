import numpy as np
from src.database import get_all_chunks
from src.foundry_client import get_embedding
from src.config import TOP_K_RETRIEVAL

def cosine_similarity(vec_a, vec_b):
    """İki vektör arasındaki Kosinüs Benzerliğini hesaplar."""
    dot_product = np.dot(vec_a, vec_b)
    norm_a = np.linalg.norm(vec_a)
    norm_b = np.linalg.norm(vec_b)
    
    if norm_a == 0 or norm_b == 0:
        return 0.0
        
    return dot_product / (norm_a * norm_b)

def search_similar_context(query: str, top_k: int = TOP_K_RETRIEVAL) -> list[str]:
    """Kullanıcının sorusuna en uygun metin parçalarını Kosinüs benzerliği ile bulur."""
    query_embedding = get_embedding(query)
    
    if not query_embedding:
        return []
        
    query_vec = np.array(query_embedding, dtype=np.float32)
    all_chunks = get_all_chunks()
    
    if not all_chunks:
        return []
        
    scored_chunks = []
    for chunk in all_chunks:
        score = cosine_similarity(query_vec, chunk["embedding"])
        scored_chunks.append({
            "score": score,
            "content": chunk["content"]
        })
        
    # Skora göre büyükten küçüğe sırala
    scored_chunks.sort(key=lambda x: x["score"], reverse=True)
    
    # Sadece ilk top_k kadar içeriği döndür
    top_results = [chunk["content"] for chunk in scored_chunks[:top_k]]
    return top_results
