# AI Destekli Musteri Yorum Analiz Sistemi

Musteri yorumlarini ve metinleri gercek zamanli olarak **Pozitif / Negatif** olarak siniflandiran, API Key guvenligi ile korunan tam kapsamli bir yapay zeka analiz sistemi.

![Python](https://img.shields.io/badge/Python-3.13-blue?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.137-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.58-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-2.12-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)
![HuggingFace](https://img.shields.io/badge/DistilBERT-SST--2-FFD21E?style=for-the-badge&logo=huggingface&logoColor=black)

---

## Ozellikler

- **DistilBERT SST-2** — Hugging Face`den hazir, ince ayar yapilmis duygu analizi modeli
- **FastAPI Backend** — Yuksek performansli REST API, `/predict` ve `/health` endpoint`leri
- **Streamlit Frontend** — Modern, premium arayuz; anlik baglanti durumu ve gorsel progress bar`lar
- **API Key Guvenligi** — Her istekte `x-api-key` header dogrulamasi
- **Sanal Ortam (.venv)** — Bagimliliklar tamamen izole edilmis
- **Tek Komutla Baslatma** — `run_system.py` ile backend + frontend ayni anda

---

## Mimari

```
Kullanici (Tarayici :8501)
        |
        v
+---------------------+
|   Streamlit         |  <- frontend/app.py
|   (Port: 8501)      |
+---------------------+
        |  POST /predict
        |  Header: x-api-key
        v
+---------------------+
|   FastAPI Backend   |  <- backend/app.py
|   (Port: 8000)      |
+---------------------+
        |
        v
+--------------------------------------+
|   DistilBERT SST-2 (PyTorch)         |
|   distilbert-base-uncased-           |
|   finetuned-sst-2-english            |
+--------------------------------------+
        |
        v
  { "positive": 0.99, "negative": 0.01 }
```

---

## Proje Yapisi

```
nlp-sentimen-project-1/
├── backend/
│   ├── app.py              # FastAPI uygulamasi (DistilBERT cikarimi)
│   └── requirements.txt    # Backend bagimliliklar
├── frontend/
│   ├── app.py              # Streamlit arayuzu
│   └── requirements.txt    # Frontend bagimliliklar
├── .venv/                  # Python sanal ortami
├── .env                    # API Key ve ortam degiskenleri (git e eklenmez)
├── .gitignore              # Git disi tutulan dosyalar
├── run_system.py           # Backend + Frontend tek komutla baslatma betigi
└── README.md               # Bu dosya
```

---

## Kurulum ve Calistirma

### 1. Gereksinimler

- Python 3.10+
- Internet baglantisi (model ilk acilista indirilir)

### 2. Sanal Ortami Olustur

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Bagimliliklar

```powershell
# PyTorch (CPU) once yukle
pip install torch --index-url https://download.pytorch.org/whl/cpu

# Sonra tum bagimliliklar
pip install -r backend/requirements.txt -r frontend/requirements.txt
```

### 4. .env Dosyasini Yapilandir

```
API_KEY=nlp_sentiment_secret_key_2026
```

### 5. Sistemi Baslat

```powershell
.\.venv\Scripts\python.exe run_system.py
```

---

## Erisim Adresleri

| Servis | URL |
|--------|-----|
| Streamlit Arayuzu | http://127.0.0.1:8501 |
| FastAPI Swagger UI | http://127.0.0.1:8000/docs |
| Health Check | http://127.0.0.1:8000/health |

---

## API Kullanimi

### Health Check

```http
GET /health
```

**Yanit:**
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_name": "distilbert-base-uncased-finetuned-sst-2-english"
}
```

### Duygu Analizi

```http
POST /predict
Content-Type: application/json
x-api-key: nlp_sentiment_secret_key_2026

{
  "text": "Bu urunu cok begendim, harika kalitede!"
}
```

**Yanit:**
```json
{
  "positive": 0.9987,
  "negative": 0.0013
}
```

### Hata Kodlari

| Kod | Aciklama |
|-----|----------|
| `200` | Basarili |
| `400` | Bos veya gecersiz metin |
| `401` | Gecersiz API Key |
| `503` | Model henuz yuklenmedi |

---

## Test Sonuclari

```
[Test 1] Health Check ............. PASSED
[Test 2] Unauthorized Access ....... PASSED  (401 dondu)
[Test 3] Positive Review ........... PASSED  (positive: 0.9999)
[Test 4] Negative Review ........... PASSED  (negative: 0.9997)
```

---

## Guvenlik

- API anahtari `.env` dosyasinda saklanir ve Git e eklenmez
- Tum `/predict` istekleri `x-api-key` header i ile dogrulanir
- Yanlis veya eksik API Key: `401 Unauthorized`

---

## Kullanilan Teknolojiler

| Katman | Teknoloji | Versiyon |
|--------|-----------|----------|
| AI Modeli | DistilBERT (Hugging Face) | SST-2 fine-tuned |
| ML Framework | PyTorch | 2.12 |
| Backend | FastAPI + Uvicorn | 0.137 |
| Frontend | Streamlit | 1.58 |
| Guvenlik | API Key (HTTP Header) | — |
| Dil | Python | 3.13 |

---

## Gelistirici

**Selim Cinar Coskun**

---

## Lisans

Bu proje MIT Lisansi ile lisanslanmistir.
