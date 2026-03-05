import os
import json
import sys
from langsmith import Client
from uuid import UUID
from datetime import datetime
from decimal import Decimal

# --- 1. KALICI AYARLAR ---
os.environ["LANGSMITH_API_KEY"] = "BURAYA_API_KEY_GIRIN"
os.environ["LANGSMITH_ENDPOINT"] = "https://api.smith.langchain.com"
PROJECT_NAME = "BURAYA_PROJECT_NAME_GIRIN"

# --- 2. AKILLI LİMİT (Siyah ekrandan gelen sayıyı alır) ---
try:
    # Kullanıcı terminalden sayı girdiyse onu al, girmediyse 50 olsun
    LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 50
except ValueError:
    LIMIT = 50

zaman_damgasi = datetime.now().strftime("%Y%m%d_%H%M%S")
OUTPUT_FILE = f"pluskim_derin_loglar_{zaman_damgasi}.json"

def final_serializer(obj):
    if isinstance(obj, UUID): return str(obj)
    if isinstance(obj, datetime): return obj.isoformat()
    if isinstance(obj, Decimal): return float(obj)
    raise TypeError(f"Object of type {obj.__class__.__name__} is not JSON serializable")

def start_export():
    client = Client()
    print(f"--- {PROJECT_NAME} Log Export Başlatıldı (Hedef: {LIMIT} Kayıt) ---")

    try:
        runs = list(client.list_runs(
            project_name=PROJECT_NAME,
            is_root=True,
            limit=LIMIT
        ))

        total_runs = len(runs)
        if total_runs == 0:
            print("Hiç log bulunamadı.")
            return

        print(f"Toplam {total_runs} ana konuşma bulundu. Detaylar çekiliyor...\n")

        all_data = []
        for index, run in enumerate(runs, 1):
            sys.stdout.write(f"\rİşleniyor: {index}/{total_runs} | Run ID: {str(run.id)[:8]}...")
            sys.stdout.flush()
            
            full_run = client.read_run(run.id, load_child_runs=True)
            all_data.append(full_run.dict())

        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(all_data, f, ensure_ascii=False, indent=2, default=final_serializer)

        print(f"\n\n✅ TERTEMİZ BAŞARILI: {len(all_data)} adet derin log kaydedildi.")
        print(f"📁 Oluşturulan Dosya: {OUTPUT_FILE}")

    except Exception as e:
        print(f"\n❌ BEKLENMEDİK HATA: {str(e)}")

if __name__ == "__main__":
    start_export()