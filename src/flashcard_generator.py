import json
from src.rag_engine import search_similar_context
from src.foundry_client import generate_completion

FLASHCARD_PROMPT = """Verilen ders notu bağlamından en kritik terimleri, formülleri ve kavramları çıkararak Anki çalışma kartları oluştur. 
CEVAP FORMATI SADECE JSON OLACAKTIR. 

JSON Şeması: 
[ 
  { 
    "front": "Kavram / Soru", 
    "back": "Kısa ve net açıklama" 
  } 
] 
BAĞLAM: 
{retrieved_context}"""

def generate_flashcards(topic: str, card_count: int = 8) -> list[dict]:
    contexts = search_similar_context(topic, top_k=3)
    context_text = "\n---\n".join(contexts)
    
    system_prompt = FLASHCARD_PROMPT.format(retrieved_context=context_text)
    user_prompt = f"'{topic}' konusuyla ilgili tam {card_count} adet flashcard üret."
    
    response = generate_completion(system_prompt, user_prompt, temperature=0.2)
    
    try:
        clean_response = response.strip()
        if clean_response.startswith("```json"):
            clean_response = clean_response[7:]
        if clean_response.startswith("```"):
            clean_response = clean_response[3:]
        if clean_response.endswith("```"):
            clean_response = clean_response[:-3]
            
        clean_response = clean_response.strip()
        
        flashcards = json.loads(clean_response)
        return flashcards
    except Exception as e:
        print(f"JSON ayrıştırma hatası: {e}\nResponse: {response}")
        return []

def export_to_anki_csv(flashcards: list[dict]) -> str:
    """Flashcard'ları Anki'ye import edilebilecek TSV formatına dönüştürür."""
    csv_content = ""
    for card in flashcards:
        front = str(card.get("front", "")).replace("\t", " ").replace("\n", " ")
        back = str(card.get("back", "")).replace("\t", " ").replace("\n", " ")
        csv_content += f"{front}\t{back}\n"
    return csv_content
