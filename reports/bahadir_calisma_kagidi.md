# Bahadir Calisma Kagidi

## Sorumlu Oldugun Bolum

Veri kaydi, grafikler, proje yapisi, genel sunum ve canli demo koordinasyonu.

## Anlatacagin Konular

- Projenin amaci
- Kullanilan teknolojiler
- Proje klasor yapisi
- Oturum verilerinin CSV olarak kaydedilmesi
- Dikkat skorunun grafik olarak uretilmesi
- Canli demo akisi
- Sonuc ve gelistirilebilir yonler

## Bakacagin Dosyalar

- `README.md`
- `main.py`
- `utils/logger.py`
- `data/`
- `graphs/`
- `reports/`

## Sunumda Soyleyebilecegin Metin

Bu projenin amaci, kullanicinin dikkat seviyesini kamera goruntusu uzerinden gercek zamanli analiz etmektir. Sistem Python, OpenCV, MediaPipe, NumPy, Pandas ve Matplotlib teknolojilerini kullanir.

Program calisirken her kareden dikkat skoru, yuz algilama durumu, goz acikligi, goz kapali kalma suresi, yorgunluk seviyesi ve kafa yonu gibi veriler toplanir. Oturum bitince bu veriler CSV dosyasina kaydedilir. Ayrica dikkat skorunun zamana gore degisimini gosteren bir grafik olusturulur.

Bu sayede sadece anlik takip degil, oturum sonrasinda analiz de yapilabilir. Proje ileride PDF rapor, web dashboard, kullanici gecmisi ve makine ogrenmesi modeli ile gelistirilebilir.

## Koddan Gosterilecek Yerler

`utils/logger.py` icinde:

```python
df = pd.DataFrame(self.rows)
df.to_csv(self.csv_path, index=False, encoding="utf-8")
```

```python
plt.plot(df["elapsed_seconds"], df["attention_score"])
plt.savefig(self.graph_path, dpi=160)
```

## Demo Gorevin

1. Projeyi calistir:

```powershell
python main.py
```

2. Program penceresindeki skor, yorgunluk, PERCLOS ve kafa yonu alanlarini tanit.
3. Bedirhan ve Oguz kendi kisimlarini gosterirken demo akisini yonet.
4. `q` ile programi kapat.
5. `data/` klasorundeki CSV dosyasini ve `graphs/` klasorundeki grafigi goster.

## Hazirlik Kontrol Listesi

- [ ] Projenin amacini 30 saniyede anlat.
- [ ] Kullanilan teknolojileri sirala.
- [ ] CSV ve grafik ciktilarinin nerede olustugunu bil.
- [ ] Demo sirasini onceden prova et.
- [ ] Sonuc ve gelistirme fikirlerini hazirla.

