@echo off
chcp 65001 >nul
title AI Log Indirici

echo ==================================================
echo           Chatbot Log Indirici
echo ==================================================
echo.

:: Kullanıcıya kaç adet log çekmek istediğini soruyoruz
set /p LIMIT="Kac adet log cekmek istiyorsunuz? (Varsayilan 50 icin direkt Enter'a basin): "

:: Eğer hiçbir şey yazmadan Enter'a basarsa varsayılan limit 50 olsun
if "%LIMIT%"=="" set LIMIT=50

echo.
echo ==================================================
echo Hedef Log Sayisi: %LIMIT%
echo Lutfen islem bitene kadar bu pencereyi kapatmayin...
echo ==================================================
echo.

:: --- KRİTİK AYAR: BURAYI KENDİ DOSYA YOLUNUZA GÖRE DEĞİŞTİRİN ---
cd /d "C:\Sizin\Proje\Klasorunuzun\Yolu"
:: -----------------------------------------------------------

call .\venv\Scripts\activate

:: Kullanıcının girdiği %LIMIT% sayısını Python'a gönderiyoruz
python export_logs.py %LIMIT%

echo.
echo Islem tamamlandi.
pause