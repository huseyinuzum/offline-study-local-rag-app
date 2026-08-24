import json
from src.rag_engine import search_similar_context
from src.foundry_client import generate_completion

QUIZ_PROMPT = """Sen uzman bir akademisyen ve sınav hazırlama uzmanısın. Sana verilen bağlamı (context) 
kullanarak öğrenciler için çoktan seçmeli sınav soruları oluşturacaksın. 
CEVAP FORMATI SADECE VE SADECE GEÇERLİ BİR JSON DİZİSİ (ARRAY) OLMALIDIR. 
BAŞKA HİÇBİR AÇIKLAMA METNİ VEYA MARKDOWN YAZMA. 

JSON Şeması: 
[ 
  { 
    "id": 1, 
    "type": "mcq", 
    "question": "Soru metni?", 
    "options": ["A) Şık 1", "B) Şık 2", "C) Şık 3", "D) Şık 4"], 
    "correct_answer": "A) Şık 1", 
    "explanation": "Cevabın ders notundaki gerekçesi." 
  } 
] 
BAĞLAM: 
{retrieved_context}"""

def generate_quiz(topic: str, question_count: int = 5) -> list[dict]:
    # Konuyla ilgili bağlamı çek
    contexts = search_similar_context(topic, top_k=5)
    context_text = "\n---\n".join(contexts)
    
    # Promptu hazırla
    system_prompt = QUIZ_PROMPT.format(retrieved_context=context_text)
    user_prompt = f"Lütfen '{topic}' konusu hakkında tam {question_count} adet soru üret."
    
    response = generate_completion(system_prompt, user_prompt, temperature=0.2)
    
    # Yanıtı JSON formatına zorla ve ayrıştır
    try:
        # Markdown kod bloklarını (```json ... ```) temizle
        clean_response = response.strip()
        if clean_response.startswith("```json"):
            clean_response = clean_response[7:]
        if clean_response.startswith("```"):
            clean_response = clean_response[3:]
        if clean_response.endswith("```"):
            clean_response = clean_response[:-3]
            
        clean_response = clean_response.strip()
        
        quiz_data = json.loads(clean_response)
        return quiz_data
    except Exception as e:
        print(f"JSON ayrıştırma hatası: {e}\nResponse: {response}")
        return []
