import os
try:
    from foundry import FoundryClient
    client = FoundryClient()
except ImportError:
    print("Foundry Local SDK import edilemedi veya başlatılamadı.")
    client = None

from src.config import MODEL_CHAT_NAME, MODEL_EMBEDDING_NAME

def get_embedding(text: str) -> list[float]:
    """Verilen metin parçasının embedding vektörünü döndürür."""
    if not client:
        # Hata durumunda boş liste dön, dummy değerleri de test amaçlı verebiliriz ancak
        # gerçeğe en yakın halini tutalım.
        return []
        
    # OpenAI uyumlu Foundry SDK yapısı varsayılmıştır
    response = client.embeddings.create(
        model=MODEL_EMBEDDING_NAME,
        input=text
    )
    return response.data[0].embedding

def generate_completion(system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str:
    """Yerel LLM çıkarımı yapar."""
    if not client:
        return ""
        
    response = client.chat.completions.create(
        model=MODEL_CHAT_NAME,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=temperature
    )
    return response.choices[0].message.content
