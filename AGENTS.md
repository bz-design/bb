# Proje çalışma notu

- Önce README.md, PROJECT_STATUS.json, config/parameters.json ve docs/V3-kararlari.md oku.
- Bu proje lehim dumanı emicisidir. Kullanıcının Uno'su Softmek adlı başka çekme
  cihazında kullanılıyor; bu projeye Uno ekleme.
- LED'ler üst dudağın İÇ TAVANINA yapıştırılır. Dış kol, taşıyıcı, yeni LED vida
  deliği veya tutucu çerçeve ekleme. Kullanıcı bu yerleşimi özellikle düzeltti.
- Gerçek CAD kaynakları data/originals/ altında olmalı. Eksik kaynak veya kayıp
  eski ZIP varmış gibi davranma; notlar ve kod ile mevcut model çıktısını ayır.
- Kaynakları değiştirme. Kaynak yoksa src/regenerate.py --check-inputs ile durumu
  kontrol et; boş veya yaklaşık bir modeli orijinal model diye verme.
- Kod ve gerçek kaynaklarla oluşan modelleri bu depoya kaydet. secrets, yerel
  kimlik bilgileri ve .git klasörünü indirme arşivine dahil etme.
- Sayısal ağ / çakışma kontrolleri fiziksel baskı, sıcaklık, yapıştırma ve emiş
  testi değildir. Gerçek ölçüsü bilinmeyen satın alınan parçaları varsayım diye belirt.
- Kullanıcının son talimatları bu notun önündedir.
- `preview/` yalnız ölçü notlarından oluşturulan yerleşim sahnesidir. Buradaki
  GLB / STEP dosyalarını kayıp orijinal V3 veya üretim modeli diye sunma.
  Yeniden oluşturma kodu `src/create_placement_preview.py`; HTML şablonu
  `src/viewer_template.html`. Asıl kaynaklardan üretim yolu değişmedi.
