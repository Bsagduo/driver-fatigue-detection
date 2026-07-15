# Oguz Calisma Kagidi

## Sorumlu Oldugun Bolum

Kafa pozu, dikkat skoru, yorgunluk tespiti ve alarm sistemi.

## Anlatacagin Konular

- Head Pose Estimation
- Saga, sola, yukari ve asagi bakma tespiti
- Attention Score hesaplama mantigi
- Goz kapali kalma suresi
- PERCLOS ile yorgunluk analizi
- Gozler 5 saniyeden fazla kapaliysa beep alarmi

## Bakacagin Dosyalar

- `head_pose/pose_estimator.py`
- `attention/scorer.py`
- `eye_tracking/eye_analyzer.py`
- `utils/alarm.py`

## Sunumda Soyleyebilecegin Metin

Bu bolumde sistem kullanicinin ekrana odaklanip odaklanmadigini anlamaya calisir. Bunun icin kafa yonu, gozlerin acik olup olmamasi ve goz kapali kalma suresi birlikte degerlendirilir.

Head Pose Estimation bolumunde burun, cene, goz kenarlari ve agiz kenarlari gibi landmark noktalarindan yararlanilir. Bu noktalarla kisinin kafasinin saga, sola, yukari veya asagi baktigi tahmin edilir.

Dikkat skoru 0 ile 100 arasinda tutulur. Yuz algilaniyor ve gozler aciksa skor artar. Yuz algilanmazsa veya gozler kapaliysa skor azalir. Yorgunluk tespitinde iki yontem kullanilir: Gozler 5 saniye kapali kalirsa kritik yorgunluk kabul edilir. Ayrica PERCLOS ile son 60 saniyede gozlerin ne kadar kapali kaldigi hesaplanir.

## Koddan Gosterilecek Yerler

`attention/scorer.py` icinde:

```python
if not face_detected:
    self.score -= 8.0 * delta_time
elif eye_metrics.fatigue:
    self.score -= 10.0 * delta_time
elif eye_metrics.eyes_closed:
    self.score -= 7.0 * delta_time
else:
    self.score += 12.0 * delta_time
```

`main.py` icinde:

```python
drowsy_alarm = eye_metrics.closed_duration >= 5.0
if drowsy_alarm:
    alarm.trigger()
```

## Demo Gorevin

1. Ekrana bakarken dikkat skorunun arttigini goster.
2. Basini saga veya sola cevirerek kafa yonunun degistigini goster.
3. Gozlerini kapatip kapali kalma suresinin arttigini goster.
4. 5 saniye kapali tutunca alarm mantigini acikla.
5. PERCLOS degerinin yorgunluk icin kullanildigini anlat.

## Hazirlik Kontrol Listesi

- [ ] Attention Score nasil artar ve azalir, ezberle.
- [ ] PERCLOS kavramini basit anlat.
- [ ] Alarm neden sadece 5 saniye goz kapali kalinca caliyor, acikla.
- [ ] Kafa pozu tahmininde hangi yuz noktalarinin kullanildigini bil.
- [ ] Demo sirasinda skoru ve yorgunluk satirini goster.

