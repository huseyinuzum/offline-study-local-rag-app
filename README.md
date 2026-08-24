<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Streamlit-1.62-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" />
  <img src="https://img.shields.io/badge/Foundry_Local-1.2-0078D4?style=for-the-badge&logo=microsoft&logoColor=white" />
  <img src="https://img.shields.io/badge/SQLite-BLOB_Vectors-003B57?style=for-the-badge&logo=sqlite&logoColor=white" />
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" />
</p>

<h1 align="center">📚 Offline Study Prep</h1>
<h3 align="center">Tamamen Çevrimdışı Çalışan, Yapay Zekâ Destekli Sınav & Flashcard Hazırlama Asistanı</h3>

<p align="center">
  Ders notlarınızı (PDF/TXT) yükleyin — yapay zekâ onları anlasın.<br/>
  Sorular sorsun, sınav üretsin, çalışma kartları çıkarsın, eksiklerinizi analiz etsin.<br/>
  <b>Bulut yok. API anahtarı yok. Maliyet yok. Her şey cihazınızda.</b>
</p>

---

## 🧠 Ne İşe Yarar?

Offline Study Prep, öğrenciler ve kendi kendine öğrenenler için tasarlanmış **%100 yerel** bir RAG (Retrieval-Augmented Generation) uygulamasıdır. İnternet bağlantısı olmadan, kişisel ders notlarınız üzerinde:

| Özellik | Açıklama |
|---|---|
| 💬 **Çevrimdışı Chat** | Notlarınıza dair sorular sorun; yanıtlar sadece sizin belgelerinize dayanır |
| 📝 **Dinamik Sınav** | Herhangi bir konudan çoktan seçmeli sınav oluşturun |
| 🗂️ **Flashcard Üretimi** | Anki uyumlu (TSV) çalışma kartları çıkarın |
| 📊 **Eksik Konu Analizi** | Sınav hatalarınızdan yola çıkarak zayıf noktalarınızı raporlayın |

---

## 🏗️ Mimari

```
┌─────────────────────────────────────────────────────┐
│                   Streamlit UI                      │
│         (Chat  ·  Sınav  ·  Flashcard)              │
└────────────────────┬────────────────────────────────┘
                     │
        ┌────────────▼────────────┐
        │      RAG Engine         │
        │  (Kosinüs Benzerliği)   │
        └─────┬──────────┬────────┘
              │          │
   ┌──────────▼──┐  ┌────▼──────────────┐
   │  SQLite DB  │  │  Foundry Local    │
   │ (Chunk +    │  │  ├─ phi-3.5-mini  │
   │  Embedding  │  │  └─ qwen3-embed   │
   │  BLOB)      │  │     (on-device)   │
   └─────────────┘  └───────────────────┘
```

Tüm veri akışı cihaz üzerinde kalır. Hiçbir bilgi dışarı çıkmaz.

---

## ⚡ Hızlı Başlangıç

### Ön Koşullar

- **Python 3.10+**
- **Microsoft Foundry Local SDK** ([Kurulum Rehberi](https://github.com/microsoft/Foundry-Local))

### Kurulum

```bash
# 1. Repoyu klonla
git clone https://github.com/huseyinuzum/offline-study-local-rag-app.git
cd offline-study-local-rag-app

# 2. Bağımlılıkları kur
pip install -r requirements.txt

# 3. Uygulamayı başlat
streamlit run app.py
```

Uygulama varsayılan olarak `http://localhost:8501` adresinde açılır.

---

## 📂 Proje Yapısı

```
offline-study-local-rag-app/
├── app.py                    # Streamlit ana arayüzü (3 sekme + sidebar)
├── requirements.txt          # Python bağımlılıkları
├── .gitignore
│
├── src/
│   ├── __init__.py
│   ├── config.py             # Sabitler (model adları, chunk boyutu, DB yolu)
│   ├── database.py           # SQLite bağlantıları, vektör BLOB kayıt/okuma
│   ├── foundry_client.py     # Foundry Local SDK sarmalayıcısı (chat + embedding)
│   ├── document_loader.py    # PDF/TXT okuma ve metin parçalama (chunking)
│   ├── rag_engine.py         # Kosinüs benzerliği ile bağlam arama
│   ├── quiz_generator.py     # LLM ile çoktan seçmeli soru üretimi (JSON)
│   ├── flashcard_generator.py# Kavram çıkarma ve Anki TSV dışa aktarımı
│   └── evaluator.py          # Sınav sonucu analizi ve eksik konu raporu
│
├── data/
│   └── study_vault.db        # SQLite veritabanı (otomatik oluşur)
│
└── documents/                # Ders notlarınızı buraya koyabilirsiniz
```

---

## 🔧 Kullanım Rehberi

### 1. Döküman Yükleme
Sol panelden PDF veya TXT dosyanızı yükleyin ve **"Notları Veritabanına İşle"** butonuna basın. Sistem metni parçalara ayırır, her parça için embedding vektörü hesaplar ve SQLite'a kaydeder.

### 2. Çevrimdışı Chat (RAG)
**"Not İnceleme & Çevrimdışı Chat"** sekmesinde soru sorun. Sistem, sorunuza en uygun ders notu parçalarını bulur (kosinüs benzerliği) ve bunları bağlam olarak LLM'e verir. Yanıt tamamen sizin notlarınıza dayanır.

### 3. Sınav Modu
**"İnteraktif Sınav Modu"** sekmesinde konu ve soru sayısını belirleyip **"Sınavı Başlat"** butonuna basın. Sorular LLM tarafından ders notlarınızdan üretilir. Sınav bitiminde yapay zekâ, hatalarınızı analiz ederek **Eksik Konu Raporu** sunar.

### 4. Flashcard & Anki
**"Flashcard & Anki İhracı"** sekmesinden konu girip kart üretin. Kartları önizleyin ve tek tıkla **Anki uyumlu TSV** dosyası olarak indirin.

---

## 🤖 Kullanılan Modeller

| Model | Görev | Parametre |
|---|---|---|
| **phi-3.5-mini** | Chat tamamlama, soru üretimi, analiz | ~3.8B |
| **qwen3-embedding-0.6b** | Metin vektörleştirme (embedding) | ~0.6B |

Her iki model de [Microsoft Foundry Local](https://github.com/microsoft/Foundry-Local) altyapısıyla cihaz üzerinde çalışır. GPU varsa hızlanır, CPU ile de sorunsuz çalışır.

---

## 🛠️ Yapılandırma

[`src/config.py`](src/config.py) içinden temel parametreleri değiştirebilirsiniz:

```python
MODEL_CHAT_NAME = "phi-3.5-mini"        # Chat modeli
MODEL_EMBEDDING_NAME = "qwen3-embedding-0.6b"  # Embedding modeli
CHUNK_SIZE = 500                         # Metin parça boyutu (karakter)
CHUNK_OVERLAP = 50                       # Parçalar arası örtüşme
TOP_K_RETRIEVAL = 3                      # RAG aramada döndürülecek parça sayısı
```

---

## 📋 Teknoloji Yığını

- **Arayüz:** [Streamlit](https://streamlit.io/) — etkileşimli web dashboard
- **LLM Runtime:** [Microsoft Foundry Local SDK](https://github.com/microsoft/Foundry-Local) — cihaz üzerinde çıkarım
- **Veritabanı:** SQLite — sıfır kurulum, tek dosya, vektörleri BLOB olarak saklar
- **Vektör Hesaplama:** NumPy — kosinüs benzerliği ile semantik arama
- **PDF İşleme:** pypdf — sayfa sayfa metin çıkarma

---

## 🗺️ Yol Haritası

- [x] RAG tabanlı çevrimdışı sohbet
- [x] Dinamik çoktan seçmeli sınav üretimi
- [x] Anki uyumlu flashcard dışa aktarımı
- [x] Sınav sonrası eksik konu analizi
- [ ] Birden fazla döküman arasında çapraz arama
- [ ] Spaced Repetition (aralıklı tekrar) algoritması entegrasyonu
- [ ] Sınav geçmişi dashboard'u ve ilerleme grafikleri
- [ ] DOCX ve Markdown dosya desteği

---

## 🤝 Katkıda Bulunma

Pull request'ler memnuniyetle karşılanır. Büyük değişiklikler için önce bir issue açarak tartışalım.

```bash
# Fork edip kendi branch'inizde çalışın
git checkout -b feature/yeni-ozellik
git commit -m "feat: yeni özellik eklendi"
git push origin feature/yeni-ozellik
```

---

## 📄 Lisans

Bu proje [MIT Lisansı](LICENSE) ile lisanslanmıştır.

---

<p align="center">
  <i>İnternetsiz öğrenmenin gücünü keşfedin.</i><br/>
  <b>⭐ Beğendiyseniz yıldız bırakmayı unutmayın!</b>
</p>
