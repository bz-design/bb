# Duman emici — V3, içten yapıştırılan LED

MakerWorld LTS duman emicisini 12 V adaptör, NMB 80 × 80 × 25 mm fan,
iki ayrı aç/kapa ve iki küçük 5 V LED ile uyarlama projesi.

## Görseller ve döndürülebilir yerleşim önizlemesi

**Bu bölüm orijinal V3 üretim modelinin yerine geçmez.** Kaynak model dosyaları
eksik olduğu için ölçü notlarından ayrı bir yerleşim sahnesi üretildi. Köşeler,
ayak, ızgara ve fan kanatlarının biçimleri temsilidir. LED'ler içeride, üst dudağın
altındadır; dış LED taşıyıcısı eklenmedi.

- [Döndürerek çevrimiçi görüntüle](https://3dviewer.net/#model=https://raw.githubusercontent.com/bz-design/bb/main/preview/V3-yerlesim-onizlemesi.glb)
- [İnternetsiz 3B görüntüleyici — HTML](preview/V3-3B-onizleme.html): dosyayı indirip tarayıcıda aç.
- [GLB modeli](preview/V3-yerlesim-onizlemesi.glb)
- [STEP yerleşim dosyası — üretim modeli değildir](preview/V3-yerlesim-onizlemesi-URETIM-DEGIL.step)

HTML'de sürükleyerek döndürme, yakınlaştırma, LED yakını, taban, iç görünüm ve
parçaları ayırma kontrolleri var. HTML modeli ve GLB indirmesini kendi içinde
taşır; ek dosya veya internet gerektirmez. Çevrimiçi bağlantı, herkese açık GLB'yi
3dviewer.net içinde açar; projenin kendi sunucusuna ihtiyaç duymaz.

![Yerleşim önizlemesi](preview/genel-gorunum.png)
![LED'lerin iç tavan yerleşimi](preview/ic-led-yakini.png)

<!-- MODEL_STATUS -->
**Durum: kaynak CAD dosyaları eksik.** Önceki oturumda üretilmiş STL/3MF/ZIP
dosyaları bu çalışma alanına taşınmadı. Bu depo şu anda tasarım kararlarını,
ölçü varsayımlarını ve yeniden üretim kodunu saklıyor; eski modellerin bir
yedeğini içerdiği iddia edilmiyor.
<!-- /MODEL_STATUS -->

## Değişmeyecek kararlar

- İki LED, ağzın üst dudağının **iç tavanına yapıştırılacak**; yüzleri aşağı bakacak.
  Dış taşıyıcı, üst çıkıntı, LED vida deliği ve ayrı tutucu çerçeve yok.
- Ön çerçeve orijinal geometride kalacak.
- Uno, kullanıcının **Softmek çekme cihazında** kullanılıyor. Duman emici ayrı proje.
- Kullanıcının adaptörü var. 12 V besleme esas alındı; uç ve polarite ölçülmeli.
- Fanın voltajı Mini360 ile içeriden bir kez ayarlanacak; dışarıda hız düğmesi yok.
- Karbon filtre 5 mm kabul ediliyor. Geniş ızgaralı çekmece korunacak.

## Kalıcı dosya düzeni

| Yer | İçerik |
|---|---|
| `docs/V3-kararlari.md` | Önceki sohbetin ayrıntılı devam notu |
| `config/parameters.json` | Mekanik ölçüler ve açık varsayımlar |
| `data/originals/` | Kullanıcının yükleyeceği kaynak 3MF/STL dosyaları |
| `src/regenerate.py` | Kaynaklardan V3 parçalarını yeniden üreten kod |
| `models/` | Yalnız gerçek kaynaklarla üretim tamamlanınca oluşacak çıktılar |
| `.github/workflows/regenerate.yml` | GitHub üzerinden elle başlatılan yeniden üretim |

Çalışma alanı geçicidir. Bu deponun yerel klasörü `/workspace/projeler/duman-emici`;
kalıcı kopya GitHub'dır. Kaynaklar, kod ve üretilen modeller Git'e kaydedilmelidir.
Bilgisayarında ayrıca bir ZIP kopyası tutmak faydalıdır.

## Eksik kaynaklar

`data/originals/` içine şunları ekle:

1. **LTS Fume Extractor.3mf** — ana başlık, ön çerçeve, ayak, filtre çekmecesi ve alt kapak.
2. **12v Base.3mf** — adaptör girişli kaynak taban.
3. **TPU Feet.stl** — isteğe bağlı; ayak pedleri için. Eksikse diğer parçalar üretilebilir.

Dosya adlarında boşluk yerine `+` veya `-` olabilir. Gerekirse komutta yolları açıkça ver.
Kaynakları yeniden paylaşmadan önceki, kaybolmuş ZIP'i bu deponun içindeymiş gibi düşünme.

## Yerelde yeniden üretim

```bash
python -m pip install -r requirements.txt
python src/regenerate.py --check-inputs
python src/regenerate.py --build
```

Dosyalar başka klasördeyse:

```bash
python src/regenerate.py --build --main /dosya/LTS.3mf --base /dosya/12v-Base.3mf --feet /dosya/TPU-Feet.stl
```

Açıkça verilen kaynaklar, üzerine yazılmadan `data/originals/` içine kopyalanır.
Üretim kaynak dosyaları değiştirmez. Gerekli 3MF'ler yoksa kod anlaşılır bir
mesajla durur; boş veya uydurma STL oluşturmaz.

Üretim tamamlanınca `models/` altında ayrı STL'ler, iki 256 mm geometri yerleşimi,
ölçü/bağlantı notları, kaynak SHA-256 değerleri ve doğrulama raporu oluşur.
Bu yeniden kurulmuş üretim kodu henüz kayıp orijinal girdilerle çalıştırılmadı;
önceki ZIP ile birebir eşitlik veya fiziksel montaj doğrulaması iddia edilmiyor.

## GitHub'dan yeniden üretim

Kaynakları depoya ekledikten sonra **Actions → V3 modellerini yeniden üret → Run workflow**.
İş akışı önce girdileri kontrol eder, modelleri üretir ve çıktı dosyalarını depoya
ayrı bir commit olarak kaydeder. Elle başlatılmadıkça çalışmaz. Üretim başarısızsa
model çıktısı commit edilmez. Dal koruması varsa otomatik commit engellenebilir;
çıktı ayrıca iş akışı artifact'ı olarak da saklanır.

## Elektrik bağlantısı

12 V adaptör → çoklu çıkış kartı.

- 12 V → FAN anahtarı → Mini360 → fan.
- 5 V → IŞIK anahtarı → iki USB LED paralel.
- Eksi / GND dönüşleri ortak; Uno ve MT3608 gerekmez.

Anahtar kontakları, DC uygunluğu ve varsa dahili ışığın gerilimi üründen doğrulanır.
Fan üçüncü sinyal teli kullanılmazsa ayrı yalıtılır. Filtre takılıyken çekiş,
ısınma ve her açılışta kendiliğinden başlama denenir.

## Ölçü sınırları

Taban kapakla 86 × 58 × 48,4 mm; anahtar yuvası 29,4 × 22,4 mm.
Güç kartına ayrılan 54 × 32 × 14 mm, anahtar arkasına ayrılan 33 mm ve
LED kart + bileşen yüksekliği 3,2 mm **varsayımdır**, ürün ölçümü değildir.
LED'in üst dudağa montajında gerçek bant ve bileşen yüksekliği önemlidir.
Sayısal çakışma / kapalı ağ kontrolü fiziksel baskı, termal veya filtrasyon testi değildir.

Kaynak modelin lisansı bu depoyla değişmez. Kaynak tasarım için:
https://makerworld.com/tr/models/457455-soldering-fume-extractor-usb-c-filter-tray
