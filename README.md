# FocusGuard — Dikkat & Yorgunluk Takip Sistemi

Python, OpenCV, MediaPipe Face Mesh ve CustomTkinter ile gerçek zamanlı göz açıklığı, kırpma, PERCLOS yorgunluk ve kafa yönü analizi.

## Özellikler

- Profesyonel masaüstü arayüzü (CustomTkinter)
- **Tek kişi** ve **Kalabalık** (aynı anda en fazla 4 yüz) modları
- Türkçe / İngilizce dil desteği
- Canlı dikkat skoru, yorgunluk rozetleri, skor eğilimi
- Oturum bitince özet + CSV / grafik kaydı
- Sesli alarm (gözler 5 sn kapalı)

## Kurulum

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Çalıştırma

```powershell
python main.py
```

Kısayollar:

- `R`: skoru ve alarmı sıfırlar
- `Esc`: oturumu durdurur

## Yorgunluk Tespiti

- Gözler 5 saniye kapalı → kritik alarm
- Son 60 sn PERCLOS yüksekse → yorgunluk uyarısı

## Çıktılar

- `data/attention_session_*.csv`
- `graphs/attention_session_*.png`

## Yapı

```text
main.py
core/          # kamera + analiz motoru
ui/            # FocusGuard arayüzü (i18n, tema, özet)
attention/
eye_tracking/
head_pose/
camera/
utils/
```
