import streamlit as st
import os
import tempfile
import json
from src.document_loader import load_and_chunk_file
from src.database import insert_chunk, get_all_chunks, save_quiz_history
from src.foundry_client import get_embedding, generate_completion
from src.rag_engine import search_similar_context
from src.quiz_generator import generate_quiz
from src.flashcard_generator import generate_flashcards, export_to_anki_csv

st.set_page_config(page_title="Offline Study Prep", page_icon="📚", layout="wide")

# Session State Değişkenleri
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "quiz_data" not in st.session_state:
    st.session_state.quiz_data = []
if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = {}
if "flashcards" not in st.session_state:
    st.session_state.flashcards = []

# --- SIDEBAR ---
with st.sidebar:
    st.title("📚 Döküman Yönetimi")
    uploaded_file = st.file_uploader("PDF veya TXT yükleyin", type=["pdf", "txt"])
    
    if st.button("Notları Veritabanına İşle") and uploaded_file:
        with st.spinner("Döküman işleniyor... (Metin bölme ve Vektör hesaplama)"):
            try:
                # Geçici dosya oluştur
                with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp:
                    tmp.write(uploaded_file.getvalue())
                    tmp_path = tmp.name
                
                # Dosyayı chunk'la
                chunks = load_and_chunk_file(tmp_path)
                
                # Chunk'ları veritabanına kaydet
                progress_bar = st.progress(0)
                total = len(chunks)
                for i, chunk in enumerate(chunks):
                    emb = get_embedding(chunk["content"])
                    if emb:
                        insert_chunk(chunk["source"], chunk["chunk_index"], chunk["content"], emb)
                    progress_bar.progress((i + 1) / total)
                
                os.remove(tmp_path)
                st.success(f"{total} parça başarıyla veritabanına eklendi!")
            except Exception as e:
                st.error(f"Hata oluştu: {e}")
                
    st.divider()
    st.subheader("Sistem Durumu")
    all_chunks = get_all_chunks()
    st.metric("Toplam İndeksli Parça", len(all_chunks))
    
    # Basit bir client kontrolü (görsellik için)
    st.caption("🟢 Foundry Local SDK Bağlantısı (Varsayılan)")


# --- ANA SEKMELER ---
tab1, tab2, tab3 = st.tabs(["📚 Not İnceleme & Çevrimdışı Chat", "📝 İnteraktif Sınav Modu", "🗂️ Flashcard & Anki İhracı"])

# TAB 1: RAG Assistant
with tab1:
    st.header("Çevrimdışı Chat (RAG Assistant)")
    st.markdown("Ders notlarınıza dair sorular sorun. Yanıtlar sadece yüklediğiniz notlara dayanarak verilecektir.")
    
    # Sohbet Geçmişini Göster
    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("source"):
                st.caption(f"*Referans Bağlam:* {msg['source']}")
                
    # Yeni Soru Girişi
    user_query = st.chat_input("Soru sor...")
    if user_query:
        # Kullanıcı mesajını ekle
        st.session_state.chat_history.append({"role": "user", "content": user_query})
        with st.chat_message("user"):
            st.markdown(user_query)
            
        with st.chat_message("assistant"):
            with st.spinner("Bağlam aranıyor ve yanıt üretiliyor..."):
                contexts = search_similar_context(user_query, top_k=3)
                if not contexts:
                    st.warning("Veritabanında uygun bağlam bulunamadı.")
                
                context_str = "\n---\n".join(contexts)
                system_prompt = f"Sen yararlı bir eğitim asistanısın. Aşağıdaki ders notu bağlamını kullanarak öğrencinin sorusunu yanıtla.\nBağlam:\n{context_str}"
                
                answer = generate_completion(system_prompt, user_query)
                st.markdown(answer)
                
                if contexts:
                    with st.expander("Kullanılan Kaynak Parçaları (Source Chunk)"):
                        st.text(context_str)
                
        # Asistan mesajını geçmişe ekle
        st.session_state.chat_history.append({"role": "assistant", "content": answer, "source": context_str if contexts else None})


# TAB 2: İnteraktif Sınav Modu
with tab2:
    st.header("Dinamik Çoktan Seçmeli Sınav")
    
    col1, col2 = st.columns(2)
    with col1:
        quiz_topic = st.text_input("Sınav Konusu (Örn: Veri Yapıları)")
    with col2:
        quiz_count = st.number_input("Soru Sayısı", min_value=1, max_value=20, value=5)
        
    if st.button("Sınavı Başlat"):
        if not quiz_topic:
            st.warning("Lütfen bir konu giriniz.")
        else:
            with st.spinner("Sorular yapay zeka ile ders notlarınızdan üretiliyor..."):
                st.session_state.quiz_data = generate_quiz(quiz_topic, int(quiz_count))
                st.session_state.quiz_answers = {}
                st.success("Sınav hazır!")
                
    if st.session_state.quiz_data:
        st.divider()
        st.subheader("Sorular")
        
        for idx, q in enumerate(st.session_state.quiz_data):
            st.markdown(f"**Soru {idx+1}: {q.get('question')}**")
            options = q.get('options', [])
            
            # Öğrenci cevabı seçer
            choice = st.radio("Şıkkınızı Seçin:", options, key=f"q_{idx}", index=None)
            st.session_state.quiz_answers[idx] = choice
            
        if st.button("Sınavı Bitir ve Değerlendir"):
            score = 0
            user_results = []
            
            for idx, q in enumerate(st.session_state.quiz_data):
                selected = st.session_state.quiz_answers.get(idx)
                correct = q.get("correct_answer")
                is_correct = (selected == correct)
                
                if is_correct:
                    score += 1
                    
                user_results.append({
                    "question": q.get("question"),
                    "selected": selected,
                    "correct": correct,
                    "is_correct": is_correct
                })
                
            st.header("Sınav Sonucu")
            st.metric("Doğru Sayısı", f"{score} / {len(st.session_state.quiz_data)}")
            
            st.subheader("Eksik Konu Analizi")
            from src.evaluator import analyze_quiz_results
            
            with st.spinner("Hatalarınız inceleniyor..."):
                # Konuyla ilgili genel bağlamı alalım
                contexts = search_similar_context(quiz_topic, top_k=5)
                eval_result = analyze_quiz_results(user_results, contexts)
                
                st.info(eval_result.get("gap_analysis", ""))
                
                # Sonucu DB'ye kaydet
                save_quiz_history(quiz_topic, score, len(st.session_state.quiz_data), eval_result.get("gap_analysis", ""))


# TAB 3: Flashcard & Anki İhracı
with tab3:
    st.header("Çalışma Kartları (Flashcards)")
    st.markdown("Anki uygulamasında çalışmak üzere otomatik kartlar oluşturun.")
    
    col1, col2 = st.columns(2)
    with col1:
        fc_topic = st.text_input("Flashcard Konusu", key="fc_topic")
    with col2:
        fc_count = st.number_input("Kart Sayısı", min_value=1, max_value=50, value=8)
        
    if st.button("Kart Üret"):
        if not fc_topic:
            st.warning("Konu girmelisiniz.")
        else:
            with st.spinner("Kartlar hazırlanıyor..."):
                st.session_state.flashcards = generate_flashcards(fc_topic, fc_count)
                st.success(f"{len(st.session_state.flashcards)} kart üretildi.")
                
    if st.session_state.flashcards:
        st.subheader("Üretilen Kartlar Önizlemesi")
        for idx, card in enumerate(st.session_state.flashcards):
            with st.expander(f"Kart {idx+1}: {card.get('front')}"):
                st.write(f"**Arka Yüz (Cevap):** {card.get('back')}")
                
        # CSV İndirme Butonu
        csv_data = export_to_anki_csv(st.session_state.flashcards)
        st.download_button(
            label="Anki uyumlu .CSV olarak indir",
            data=csv_data,
            file_name=f"{fc_topic.replace(' ', '_')}_flashcards.csv",
            mime="text/csv"
        )
