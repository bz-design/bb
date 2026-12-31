# Yerleşim önizlemesi — üretim modeli değil

Ölçü notlarından oluşturulan ayrı referans sahnesidir. Orijinal MakerWorld / V3
model dosyaları geri yüklenmiş değildir. Ayak, köşe radyüsleri, fan kanatları,
ızgara ve elektronik bileşenlerinin ayrıntılı biçimleri temsilidir.

- `V3-3B-onizleme.html`: internetsiz, tek dosyalık WebGL görüntüleyici.
  Sürükle / dokunarak döndür; ＋/− ile yakınlaştır. Üstte görünüm düğmeleri var.
- `V3-yerlesim-onizlemesi.glb`: 3B görüntüleyicilere aktarılabilir renkli sahne.
- `V3-yerlesim-onizlemesi-URETIM-DEGIL.step`: CAD uygulamalarında açılabilen referans sahnesi.
- PNG dosyaları HTML görüntüleyicinin ekran görüntüleridir.
- `preview-status.json`: sahnenin kapsamı; üretim veya montaj doğrulaması değildir.

Kodu yeniden çalıştırmak için:

```bash
python -m pip install -r requirements-preview.txt
python src/create_placement_preview.py
```

Orijinal 3MF kaynakları gelince asıl baskı parçaları `src/regenerate.py` ile
`models/` altında ayrıca üretilecek. Bu önizlemeyi yazdırmak için kullanma.
