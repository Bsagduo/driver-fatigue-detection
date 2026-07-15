# Bedirhan Calisma Kagidi

## Sorumlu Oldugun Bolum

Goruntu isleme, kamera akisi ve MediaPipe Face Mesh bolumu.

## Anlatacagin Konular

- Webcam'den canli goruntu alma
- OpenCV ile kare kare goruntu isleme
- MediaPipe Face Mesh ile yuz landmark cikarma
- 468 noktalik yuz haritasi mantigi
- Goz landmark noktalarinin secilmesi
- Goz aciklik oraninin dikkat analizi icin kullanilmasi

## Bakacagin Dosyalar

- `main.py`
- `camera/camera_stream.py`
- `eye_tracking/eye_analyzer.py`

## Sunumda Soyleyebilecegin Metin

Bu projede ilk asama kameradan canli goruntu almaktir. OpenCV kullanarak webcam'den her saniye birden fazla kare aliyoruz. Her kare MediaPipe Face Mesh modeline veriliyor. Face Mesh, yuz uzerinde landmark noktalarini tespit ediyor. Bu noktalar sayesinde goz, burun, agiz ve cene gibi bolgeleri matematiksel olarak analiz edebiliyoruz.

Goz analizi icin sol ve sag gozun belirli landmark noktalarini kullaniyoruz. Bu noktalar arasindaki dikey ve yatay mesafeler hesaplanarak goz aciklik orani, yani EAR degeri bulunuyor. EAR degeri dustugunde gozun kapandigini anlayabiliyoruz.

## Koddan Gosterilecek Yerler

`main.py` icinde:

```python
mp_face_mesh = mp.solutions.face_mesh
results = face_mesh.process(rgb_frame)
landmarks = results.multi_face_landmarks[0].landmark
```

`eye_tracking/eye_analyzer.py` icinde:

```python
LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]
```

## Demo Gorevin

1. Program acildiginda kameranin calistigini goster.
2. Yuz algilama oldugunda ekrandaki goz noktalarini goster.
3. Gozlerini kapatip EAR degerinin degistigini anlat.
4. Face Mesh'in yuz uzerinden sayisal noktalar cikardigini acikla.

## Hazirlik Kontrol Listesi

- [ ] OpenCV ne ise bir cumleyle anlat.
- [ ] MediaPipe Face Mesh ne ise bir cumleyle anlat.
- [ ] Landmark kavramini acikla.
- [ ] EAR degerinin goz acikligini nasil temsil ettigini anlat.
- [ ] Demo sirasinda kameranin calistigini kontrol et.

