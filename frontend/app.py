import streamlit as st
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page config
st.set_page_config(
    page_title="AI Duygu Analiz Paneli",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium CSS Injection for Glassmorphism & Modern Styling
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');
    
    /* Main Layout Font */
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Gradient Title Card */
    .title-card {
        background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 50%, #EC4899 100%);
        padding: 2.5rem;
        border-radius: 20px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 25px -5px rgba(124, 58, 237, 0.3);
        text-align: center;
    }
    .title-card h1 {
        font-weight: 800;
        font-size: 2.8rem;
        margin-bottom: 0.5rem;
        color: white !important;
    }
    .title-card p {
        font-size: 1.2rem;
        opacity: 0.9;
        font-weight: 300;
    }
    
    /* Card design */
    .glass-card {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 16px;
        padding: 1.5rem;
        box-shadow: 0 4px 30px rgba(0, 0, 0, 0.1);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        margin-bottom: 1.5rem;
    }
    
    /* Custom sentiment cards */
    .verdict-positive {
        background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(5, 150, 105, 0.05) 100%);
        border: 1px solid rgba(16, 185, 129, 0.3);
        border-radius: 16px;
        padding: 1.5rem;
        color: #10B981;
        font-size: 1.25rem;
        font-weight: 600;
        text-align: center;
        margin-top: 1rem;
    }
    .verdict-negative {
        background: linear-gradient(135deg, rgba(239, 68, 68, 0.15) 0%, rgba(220, 38, 38, 0.05) 100%);
        border: 1px solid rgba(239, 68, 68, 0.3);
        border-radius: 16px;
        padding: 1.5rem;
        color: #EF4444;
        font-size: 1.25rem;
        font-weight: 600;
        text-align: center;
        margin-top: 1rem;
    }
    
    /* Progress Bars styling */
    .custom-progress-container {
        margin: 1rem 0;
    }
    .custom-progress-label {
        display: flex;
        justify-content: space-between;
        font-size: 0.95rem;
        font-weight: 600;
        margin-bottom: 0.3rem;
    }
    .custom-progress-bar-bg {
        background-color: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        height: 12px;
        width: 100%;
        overflow: hidden;
    }
    .custom-progress-bar-fill {
        height: 100%;
        border-radius: 10px;
        transition: width 0.8s ease-in-out;
    }
    
    /* Hover effects for buttons */
    div.stButton > button {
        background: linear-gradient(90deg, #4F46E5 0%, #7C3AED 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        border-radius: 10px;
        font-weight: 600;
        font-size: 1.1rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(124, 58, 237, 0.3);
        width: 100%;
    }
    div.stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(124, 58, 237, 0.4);
        background: linear-gradient(90deg, #5A4EFC 0%, #8B4DFF 100%);
        color: white;
    }
    div.stButton > button:active {
        transform: translateY(1px);
    }
    
    /* Sidebar premium enhancements */
    .sidebar-header {
        font-size: 1.4rem;
        font-weight: 800;
        color: #7C3AED;
        margin-bottom: 1rem;
    }
    .status-badge {
        padding: 0.4rem 0.8rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-block;
    }
    .status-online {
        background-color: rgba(16, 185, 129, 0.15);
        color: #10B981;
        border: 1px solid rgba(16, 185, 129, 0.3);
    }
    .status-offline {
        background-color: rgba(239, 68, 68, 0.15);
        color: #EF4444;
        border: 1px solid rgba(239, 68, 68, 0.3);
    }
    </style>
""", unsafe_allow_html=True)

# Application Header Banner
st.markdown("""
    <div class="title-card">
        <h1>🧠 AI Sentiment Analysis</h1>
        <p>Müşteri yorumlarını ve metinlerini DistilBERT yapay zeka modeli ile anlık olarak analiz edin</p>
    </div>
""", unsafe_allow_html=True)

# Configuration Setup from Env or User input
env_api_key = os.getenv("API_KEY") or ""
env_api_url = "http://127.0.0.1:8000"

# Sidebar Design
with st.sidebar:
    st.markdown('<p class="sidebar-header">⚙️ Sistem Ayarları</p>', unsafe_allow_html=True)
    
    # Connection fields
    api_url = st.text_input("Backend API Adresi:", value=env_api_url, placeholder="http://127.0.0.1:8000")
    api_key = st.text_input("API Güvenlik Anahtarı (API Key):", value=env_api_key, type="password", placeholder="API Anahtarı")
    
    st.divider()
    st.markdown('<p class="sidebar-header">📡 Bağlantı Durumu</p>', unsafe_allow_html=True)
    
    # Try to ping backend health check
    backend_live = False
    model_loaded = False
    model_name = "Bilinmiyor"
    
    if api_url:
        try:
            health_response = requests.get(f"{api_url}/health", timeout=3)
            if health_response.status_code == 200:
                health_data = health_response.json()
                backend_live = health_data.get("status") == "healthy"
                model_loaded = health_data.get("model_loaded", False)
                model_name = health_data.get("model_name", "DistilBERT")
        except Exception:
            backend_live = False
            
    if backend_live:
        st.markdown('<div class="status-badge status-online">● Backend Aktif</div>', unsafe_allow_html=True)
        if model_loaded:
            st.info(f"Model: {model_name} (Yüklendi)")
        else:
            st.warning("Model sunucuda henüz yüklenemedi!")
    else:
        st.markdown('<div class="status-badge status-offline">○ Backend Bağlantısı Yok</div>', unsafe_allow_html=True)
        st.error("FastAPI backend sunucusu çalışmıyor veya ulaşılamıyor.")

    st.divider()
    st.markdown("""
        ### Proje Hakkında
        Bu panel **FastAPI** backend katmanı ile haberleşir. Arka planda **Hugging Face DistilBERT** (SST-2 fine-tuned) modeli çalışmaktadır.
        
        **Güvenlik:** API Key doğrulaması HTTP başlığında `x-api-key` üzerinden sağlanmaktadır.
    """)

# Main Content Layout: Two columns
left_col, right_col = st.columns([1.2, 1])

with left_col:
    st.subheader("📝 Giriş Alanı")
    text_input = st.text_area(
        "Analiz etmek istediğiniz müşteri yorumunu veya metni girin:",
        height=200,
        placeholder="Örn: Bu ürünü geçen hafta aldım. Kargo oldukça hızlıydı ve paketleme çok özenliydi. Çok memnun kaldım, herkese tavsiye ederim!"
    )
    
    analyze_btn = st.button("Duygu Analizini Başlat 🚀")

with right_col:
    st.subheader("📊 Analiz Sonuçları")
    
    if analyze_btn:
        if not text_input.strip():
            st.warning("⚠️ Lütfen analiz etmek için bir metin girin.")
        elif not backend_live:
            st.error("🔌 Backend API sunucusuna bağlanılamıyor. Lütfen backend uygulamasının çalıştığından emin olun.")
        else:
            # Send API request
            predict_url = f"{api_url}/predict"
            headers = {"x-api-key": api_key}
            
            with st.spinner("🧠 Yapay Zeka modeli metni analiz ediyor..."):
                try:
                    response = requests.post(
                        predict_url,
                        json={"text": text_input},
                        headers=headers,
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        pos_score = result.get("positive", 0.0)
                        neg_score = result.get("negative", 0.0)
                        
                        # Render result metric cards
                        metric_col1, metric_col2 = st.columns(2)
                        with metric_col1:
                            st.metric("Pozitif Oran", f"{pos_score:.2%}")
                        with metric_col2:
                            st.metric("Negatif Oran", f"{neg_score:.2%}")
                            
                        # Custom Visual Progress Bars
                        st.markdown(f"""
                            <div class="custom-progress-container">
                                <div class="custom-progress-label">
                                    <span>😊 Pozitiflik Seviyesi</span>
                                    <span>{pos_score:.1%}</span>
                                </div>
                                <div class="custom-progress-bar-bg">
                                    <div class="custom-progress-bar-fill" style="width: {pos_score * 100}%; background-color: #10B981;"></div>
                                </div>
                            </div>
                            
                            <div class="custom-progress-container">
                                <div class="custom-progress-label">
                                    <span>😔 Negatiflik Seviyesi</span>
                                    <span>{neg_score:.1%}</span>
                                </div>
                                <div class="custom-progress-bar-bg">
                                    <div class="custom-progress-bar-fill" style="width: {neg_score * 100}%; background-color: #EF4444;"></div>
                                </div>
                            </div>
                        """, unsafe_allow_html=True)
                        
                        # Verdict rendering
                        if pos_score > neg_score:
                            st.markdown("""
                                <div class="verdict-positive">
                                    ✨ Bu metin genel olarak POZİTİF bir duygu durumu taşıyor! 😊
                                </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.markdown("""
                                <div class="verdict-negative">
                                    ⚠️ Bu metin genel olarak NEGATİF bir duygu durumu taşıyor! 😔
                                </div>
                            """, unsafe_allow_html=True)
                            
                        # Detailed API details in expander
                        with st.expander("🔍 API JSON Detayları"):
                            st.json(result)
                            
                    elif response.status_code == 401:
                        st.error("🔑 API Key Hatası (401 Unauthorized): API anahtarı geçersiz veya yetkiniz yok. Lütfen sol menüdeki API Güvenlik Anahtarını kontrol edin.")
                    elif response.status_code == 400:
                        st.warning(f"⚠️ Hatalı İstek: {response.json().get('detail', 'Geçersiz veri.')}")
                    else:
                        st.error(f"❌ Sunucu Hatası: {response.status_code} - {response.text}")
                except Exception as e:
                    st.error(f"💥 Bağlantı Hatası: Sunucu ile iletişim kurulurken bir sorun oluştu. Detay: {e}")
    else:
        st.info("💡 Metni girdikten sonra 'Duygu Analizini Başlat' butonuna basarak anlık sonuçları görebilirsiniz.")
