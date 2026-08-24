import os
from pypdf import PdfReader
from src.config import CHUNK_SIZE, CHUNK_OVERLAP

def chunk_text(text: str, chunk_size: int, chunk_overlap: int) -> list[str]:
    """Metni belirtilen boyutlara ve çakışma miktarına göre böler."""
    chunks = []
    start = 0
    text_len = len(text)
    
    while start < text_len:
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        # Örtüşme (overlap) kadar geri gelerek yeni başlangıç noktasını belirle
        start += (chunk_size - chunk_overlap)
        
    return chunks

def load_and_chunk_file(file_path: str) -> list[dict]:
    """PDF veya TXT dosyasını okuyup parçalar (chunking) halinde döndürür."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Dosya bulunamadı: {file_path}")
        
    ext = os.path.splitext(file_path)[1].lower()
    text_content = ""
    
    if ext == ".pdf":
        reader = PdfReader(file_path)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_content += page_text + "\n"
    elif ext == ".txt":
        with open(file_path, "r", encoding="utf-8") as f:
            text_content = f.read()
    else:
        raise ValueError("Sadece PDF ve TXT dosyaları desteklenmektedir.")
        
    # Metni bölelim
    text_chunks = chunk_text(text_content, CHUNK_SIZE, CHUNK_OVERLAP)
    
    result = []
    source_name = os.path.basename(file_path)
    for idx, chunk in enumerate(text_chunks):
        chunk_str = chunk.strip()
        if chunk_str:
            result.append({
                "source": source_name,
                "chunk_index": idx,
                "content": chunk_str
            })
        
    return result
