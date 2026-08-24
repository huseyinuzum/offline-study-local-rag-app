from src.foundry_client import generate_completion

def analyze_quiz_results(user_answers: list[dict], contexts: list[str]) -> dict:
    """Öğrencinin sınav sonuçlarını analiz eder ve eksik konu raporu üretir."""
    
    incorrect_answers = [ans for ans in user_answers if not ans.get("is_correct")]
    
    if not incorrect_answers:
        return {
            "gap_analysis": "Tebrikler! Bütün soruları doğru yanıtladınız. Eksik konunuz bulunmuyor."
        }
        
    context_text = "\n---\n".join(contexts)
    
    incorrect_text = ""
    for idx, ans in enumerate(incorrect_answers):
        incorrect_text += f"{idx+1}. Soru: {ans.get('question')}\n"
        incorrect_text += f"Öğrencinin Yanıtı: {ans.get('selected')}\n"
        incorrect_text += f"Doğru Yanıt: {ans.get('correct')}\n\n"
        
    system_prompt = f"""Sen bir eğitim danışmanısın. Öğrencinin yanlış yaptığı soruları ve ilgili ders notu bağlamını inceleyerek, 
öğrencinin hangi konularda kavram kargaşası yaşadığını tespit et ve 'Eksik Konu Raporu ve Çalışma Önerileri' başlığı altında 
kısa ve motive edici bir Türkçe metin üret.

İlgili Bağlam:
{context_text}"""

    user_prompt = f"Öğrencinin yanlış yaptığı sorular:\n{incorrect_text}\n\nLütfen bu hatalara göre bir eksik analizi raporu hazırla."
    
    analysis_report = generate_completion(system_prompt, user_prompt, temperature=0.3)
    
    return {
        "gap_analysis": analysis_report
    }
