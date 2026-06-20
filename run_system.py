import subprocess
import time
import sys
import os

# Fix encoding for Windows consoles
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

def run_system():
    print("==========================================================")
    print(">> AI Destekli Musteri Yorum Analiz Sistemi Baslatiliyor...")
    print("==========================================================")
    
    # Path setup
    venv_python = os.path.join(".venv", "Scripts", "python.exe")
    venv_uvicorn = os.path.join(".venv", "Scripts", "uvicorn.exe")
    venv_streamlit = os.path.join(".venv", "Scripts", "streamlit.exe")
    
    # Verify virtual environment exists
    if not os.path.exists(venv_python):
        print("[HATA] Sanal ortam (.venv) bulunamadi! Lutfen once sanal ortami kurun.")
        sys.exit(1)
        
    processes = []
    try:
        # 1. Start FastAPI Backend
        print("\n[1/2] Backend (FastAPI) sunucusu baslatiliyor...")
        backend_cmd = [
            venv_uvicorn,
            "backend.app:app",
            "--host", "127.0.0.1",
            "--port", "8000",
            "--log-level", "info"
        ]
        backend_proc = subprocess.Popen(backend_cmd)
        processes.append(backend_proc)
        
        # Wait a moment for the backend to bind to the port
        print("[...] Backend sunucusunun hazir olmasi bekleniyor (3 saniye)...")
        time.sleep(3)
        
        # 2. Start Streamlit Frontend
        print("\n[2/2] Frontend (Streamlit) arayuzu baslatiliyor...")
        frontend_cmd = [
            venv_streamlit,
            "run",
            "frontend/app.py"
        ]
        frontend_proc = subprocess.Popen(frontend_cmd)
        processes.append(frontend_proc)
        
        print("\n==========================================================")
        print("[OK] Sistem basariyla baslatildi!")
        print("  Swagger API Dokumantasyonu : http://127.0.0.1:8000/docs")
        print("  Streamlit Arayuzu          : http://127.0.0.1:8501")
        print("  Kapatmak icin Ctrl+C'ye basin.")
        print("==========================================================\n")
        
        # Keep running until interrupted
        while True:
            # Check if any process terminated unexpectedly
            for proc in processes:
                if proc.poll() is not None:
                    print(f"\n[UYARI] Bir servis beklenmedik sekilde sonlandi (Exit Code: {proc.returncode}). Kapatiliyor...")
                    raise KeyboardInterrupt
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n[DURDURULUYOR] Servisler kapatiliyor...")
        for proc in processes:
            try:
                proc.terminate()
                proc.wait(timeout=3)
            except Exception:
                try:
                    proc.kill()
                except Exception:
                    pass
        print("[TAMAM] Tum servisler durduruldu.")

if __name__ == "__main__":
    run_system()
