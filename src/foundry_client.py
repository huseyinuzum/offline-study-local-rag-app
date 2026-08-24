"""Foundry Local SDK istemcisi – Yerel LLM ve Embedding çağrıları."""

from foundry_local_sdk import FoundryLocalManager, Configuration
from src.config import MODEL_CHAT_NAME, MODEL_EMBEDDING_NAME

# ── SDK Başlat ───────────────────────────────────────────────────────────────
_manager = None
_chat_model = None
_embed_model = None
_chat_client = None
_embed_client = None


def _ensure_initialized():
    """Foundry Local Manager'ı başlat ve modelleri yükle (lazy init)."""
    global _manager, _chat_model, _embed_model, _chat_client, _embed_client

    if _manager is not None:
        return

    config = Configuration(app_name="OfflineStudyPrep")
    FoundryLocalManager.initialize(config)
    _manager = FoundryLocalManager.instance

    # Catalog üzerinden modelleri çek
    catalog = _manager.catalog

    # Chat modeli
    _chat_model = catalog.get_model(MODEL_CHAT_NAME)
    _chat_model.load()
    _chat_client = _chat_model.get_chat_client()

    # Embedding modeli
    _embed_model = catalog.get_model(MODEL_EMBEDDING_NAME)
    _embed_model.load()
    _embed_client = _embed_model.get_embedding_client()


# ── Genel API ─────────────────────────────────────────────────────────────────
def get_embedding(text: str) -> list[float]:
    """Verilen metin parçasının embedding vektörünü döndürür."""
    try:
        _ensure_initialized()
        response = _embed_client.generate_embedding(text)
        return response.data[0].embedding
    except Exception as e:
        print(f"[Embedding Hatası] {e}")
        return []


def generate_completion(system_prompt: str, user_prompt: str, temperature: float = 0.2) -> str:
    """Yerel LLM ile sohbet tamamlama yapar."""
    try:
        _ensure_initialized()
        _chat_client.settings.temperature = temperature

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]
        completion = _chat_client.complete_chat(messages)
        return completion.choices[0].message.content
    except Exception as e:
        print(f"[LLM Hatası] {e}")
        return ""
