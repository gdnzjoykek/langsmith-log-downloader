# LangSmith Otomatik Log Çekici (AI Chatbot Log Downloader)

Bu proje, LangSmith üzerindeki AI ajanlarınızın (chatbot) derinlemesine loglarını (kullanıcı konuşmaları, router kararları, veritabanı yanıtları) tek tıkla çekmenizi sağlayan bir otomasyon aracıdır. Python ve bir Batch (.bat) dosyası ile çalışır.

Eski verilerin üzerine yazmaz, her çekimde tarih ve saat damgalı benzersiz bir JSON dosyası oluşturur.

## 🛠️ Kurulum Adımları

1. Hazırlık ve Klasör Yapılandırması
Sistemi kurmak için önce bilgisayarınızda bir "çalışma alanı" oluşturmalıyız:

Klasör Oluşturun: Bilgisayarınızda (D: veya C: sürücüsü fark etmez) sağ tıklayıp Yeni -> Klasör deyin. İsmini langsmith-log-cekici yapın.

Klasörün İçine Girin: Oluşturduğunuz klasöre çift tıklayarak içine girin. Klasör şu an tamamen boş olmalı.

Terminali (CMD) Açın: Klasörün içindeyken, pencerenin en üstündeki Adres Çubuğuna (klasör yolunun yazdığı yer, örn: D:\langsmith-log-cekici) bir kez sol tıklayın. Yazılar maviye dönecektir. Oraya klavyeden sadece cmd yazın ve Enter tuşuna basın.

Sonuç: Karşınıza siyah bir ekran açılacak ve satırın başında klasör yolunuzu göreceksiniz.

Python Kontrolü: Siyah ekran açıldığında, bilgisayarınızda her şeyin hazır olduğundan emin olmak için şu komutu yazıp Enter'a basın:
```bash
python --version
```
Not: Eğer Python 3.x.x gibi bir yazı görüyorsanız her şey yolunda demektir. Eğer "tanınmıyor" hatası alıyorsanız, Python'u https://www.python.org/ indirip kurun.

2. Sanal Ortam (Virtual Environment) Kurulumu
Projeye özel kütüphanelerin bilgisayarınızı kirletmemesi için sanal ortam kuruyoruz:

```bash
python -m venv venv
```
Sanal Ortamı Aktifleştirme:

Windows için: .\venv\Scripts\activate

Mac/Linux için: source venv/bin/activate

### 3. Gerekli Kütüphanelerin Yüklenmesi
Sanal ortam aktifken, hem loglama hem de web scraping (veri çekme) araçlarını tek seferde yükleyin:

⚠️ Çok Kritik Not: "Yeşil Işığı" Bekleyin!
Aşağıdaki yükleme komutlarını yazmadan önce, terminal (siyah ekran) satırının en başında parantez içinde (venv) yazısını gördüğünüzden emin olun.

Neden? Bu yazı, şu an "güvenli bölgede" (sanal ortamda) olduğunuzu ve yükleyeceğiniz araçların sadece bu klasöre özel kalacağını gösterir.

Görünmüyorsa: .\venv\Scripts\activate komutunu tekrar yazın. Yazı gelmeden bir sonraki adıma geçmeyin.

1. Adım: Ana paketlerin yüklenmesi
```bash
pip install langsmith playwright beautifulsoup4
```
2. Adım: Tarayıcı motorlarının sisteme kurulması

```bash
playwright install
```
💻 Python Kodumuz (export_logs.py)
Proje klasörünüzün içine export_logs.py adında bir dosya oluşturun ve aşağıdaki kodları yapıştırın.

⚠️ ÖNEMLİ: LANGSMITH_API_KEY kısmına kendi gizli API anahtarınızı, PROJECT_NAME kısmına ise LangSmith'teki projenizin tam adını yazmalısınız.

```bash
import os
import json
import sys
from langsmith import Client
from uuid import UUID
from datetime import datetime
from decimal import Decimal

# --- 1. KALICI AYARLAR (KENDİ BİLGİLERİNİZİ GİRİN) ---
os.environ["LANGSMITH_API_KEY"] = "BURAYA_KENDİ_API_ANAHTARINIZI_YAZIN"
os.environ["LANGSMITH_ENDPOINT"] = "https://api.smith.langchain.com"
PROJECT_NAME = "PROJENİZİN_İSMİNİ_YAZIN" 

# --- 2. DİNAMİK DOSYA İSMİ ---
zaman_damgasi = datetime.now().strftime("%Y%m%d_%H%M%S")
OUTPUT_FILE = f"derin_loglar_{zaman_damgasi}.json"

# --- 3. JSON FORMATLAYICI ---
def final_serializer(obj):
    if isinstance(obj, UUID): return str(obj)
    if isinstance(obj, datetime): return obj.isoformat()
    if isinstance(obj, Decimal): return float(obj)
    raise TypeError(f"Object of type {obj.__class__.__name__} is not JSON serializable")

# --- 4. ANA İŞLEM ---
def start_export():
    try:
        LIMIT = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    except ValueError:
        LIMIT = 50

    client = Client()
    print(f"--- {PROJECT_NAME} Log Export Başlatıldı (Hedef: {LIMIT} Kayıt) ---")

    try:
        runs = list(client.list_runs(project_name=PROJECT_NAME, is_root=True, limit=LIMIT))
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

        print(f"\n\n✅ BAŞARILI: {len(all_data)} adet derin log kaydedildi.")
        print(f"📁 Dosya: {OUTPUT_FILE}")

    except Exception as e:
        print(f"\n❌ HATA OLUŞTU: {str(e)}")

if __name__ == "__main__":
    start_export()  
```
  🚀 Tek Tıkla Çalıştırma (Windows İçin)
Her defasında terminal açmamak için masaüstünüzde Log_Cek.bat adında bir metin belgesi oluşturun, içine aşağıdaki kodları ekleyin ve kaydedin.

(Not: cd /d kısmındaki dosya yolunu kendi projenizin kurulu olduğu yere göre düzenlemeyi unutmayın!)

```bash
@echo off
chcp 65001 >nul
title AI Log Indirici

echo ==================================================
echo           Chatbot Log Indirici
echo ==================================================
echo.

set /p LIMIT="Kac adet log cekmek istiyorsunuz? (Varsayilan 50 icin direkt Enter'a basin): "
if "%LIMIT%"=="" set LIMIT=50

echo.
echo ==================================================
echo Hedef Log Sayisi: %LIMIT%
echo ==================================================
echo.

:: BURAYI KENDI DOSYA YOLUNUZA GORE DEGISTIRIN
cd /d "C:\Sizin\Proje\Klasorunuzun\Yolu"
call .\venv\Scripts\activate

python export_logs.py %LIMIT%

echo.
pause
