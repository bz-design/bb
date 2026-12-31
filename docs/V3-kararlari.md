# Duman emici — yeni sohbet için V3 devam notu

Bu belge tasarım kararlarını korur. CAD / STL / 3MF geometrisi içermez.
Önceki çalışma alanındaki CAD klasörü bu oturumda bulunamadı; eski indirme
yolları bu çalışma alanında doğrulanamıyor. Bu notun yanında son V3 ZIP
paketi veya orijinal model dosyaları yeniden sağlanmalıdır.

## En güncel sürüm ve kritik kullanıcı isteği

Son sürüm: **V3 — içten yapıştırılan LED'ler**.

İki LED modülü duman emicinin ağzındaki üst dudağın **İÇ TAVANINA**,
yan yana yapıştırılacak. LED yüzleri aşağı, çalışma alanına bakacak.
Kullanıcı örnek fotoğrafta ve işaretlediği görselde bunu açıkça belirtti.
V2'de hazırlanan dış LED taşıyıcısı ve üst çıkıntılar kullanıcı isteğine aykırıydı;
V3'te kaldırıldı. Dış LED kolu, ayrı tutucu çerçeve, yeni LED vida deliği veya
LED için basılacak bir taşıyıcı **eklenmeyecek**. Ön çerçeve orijinal geometride.

Uno başka bir proje olan Softmek çekme cihazında kullanılıyor. Bu duman emicide
Uno veya başka bir mikrodenetleyici kullanılmayacak. İki cihaz karıştırılmamalı.

## Beklenen güncel tasarım dosyaları

Tam paket adı: `LTS-Duman-Emici-V3-Ic-LED.zip`.

3MF dosyaları:

- `01-Head-geometry-layout.3mf`: başlık, orijinal ön çerçeve, filtre çekmecesi, ayak.
- `02-Base-and-gauges-geometry-layout.3mf`: elektronik tabanı, alt kapak, denemeler.

Bunlar geometri içeren baskı tablası yerleşimleridir. Yazıcı profili / G-code
veya tek dosyada doğrulanmış tam cihaz montajı değildir.

V3 paketinin `STL/` klasöründe dokuz dosya vardı:

1. `01-base-dual-rocker-v3.stl`
2. `02-bottom-electronics-v3.stl`
3. `03-head-front-original-v3.stl`
4. `04-filter-cutting-template.stl`
5. `05-switch-fit-coupon.stl`
6. `06-head-main-cleaned.stl`
7. `07-filter-tray-source.stl`
8. `08-leg-source.stl`
9. `09-feet-TPU-source.stl`

V3 taban ve alt kapak dosyaları V2 dosyalarıyla birebir aynıydı; yalnız adları
V3 olarak güncellendi. Ön çerçeve ise kaynağın orijinal ön çerçevesine döndü.

## Elektronikler ve bağlantı

- NMB `08025SA-12R-ET`, satıcıya göre 80 × 80 × 25 mm, 12 V / 0,5 A, üç kablolu fan.
- Mini360 voltaj düşürücü, 17 × 11 × 3,8 mm. Fan dalında kullanılacak.
- 12 V girişli, 3,3 V / 5 V / girişe doğrudan bağlı 12 V çıkışlı güç kartı.
- Çift düğmeli KCD3 aç/kapa anahtar.
- Alkatronik küçük USB LED modülünden iki adet, ürün görseline göre 24 × 11 mm.
- Kullanıcının adaptörü var; yeniden adaptör alışverişi önermeye gerek yok.
  12 V besleme varsayımı kullanıldı; gerçek etiket / uç çapı ve polarite ölçülmedi.
- Kablo ve bağlantı uçlarını kullanıcı ayarlayacak.

Bağlantı mantığı:

12 V adaptör → çoklu çıkış kartı.

- 12 V dalı → FAN anahtarı → Mini360 → fan.
- 5 V dalı → IŞIK anahtarı → iki LED paralel.
- Eksi / GND dönüşleri ortak.

Hız düğmesi dışarıya konmayacak. Fan gerilimi içeride bir kez ayarlanıp sabit
bırakılacak. Belirli bir düşük gerilim henüz doğrulanmadı; filtreyle çekiş,
ısınma ve her açılışta kendiliğinden başlama denenmeli. Fan üçüncü sinyal teli
kullanılmayacaksa ayrı yalıtılacak. KCD3'ün kontak sırası, DC uygunluğu ve varsa
dahili ışık gerilimi tahmin edilmeyecek; gerçek ürün üzerinden doğrulanacak.

MT3608 voltaj yükseltici bu 12 V adaptörlü düzen için gerekli değil.
NeoPixel modelleri kontrolcü gerektirdiğinden bu projeden çıkarıldı.

## Mekanik ölçüler

- Taban ayak izi: **86 × 58 mm**.
- V2/V3 elektronik tabanı kapakla toplam **48,4 mm** yüksekliğinde.
- Çift anahtar açıklığı: **29,4 × 22,4 mm**. Anahtar için verilen nominal
  yuva 29 × 22 mm, dış yüz 31 × 26 mm; montaj yönü yatay çevrilmişti.
- Anahtar gövdesi + bağlantı uçları için **33 mm** panel arkası derinlik ayrıldı.
  Bu gerçek ürün ölçüsü değil, tasarım varsayımıdır.
- Çoklu güç kartına **54 × 32 × 14 mm** toplam zarf ayrıldı. Gerçek kartın
  pin / jak dahil dış ölçüsü bilinmiyor. Yalıtıcı taban ve kablo bağı yuvaları var.
- Mini360 cebi 17,8 × 11,8 mm.
- DC panel jak deliği **Ø11 mm**, merkez alttan 30 mm. Bu fişin elektriksel
  çapı değildir; adaptörün gerçek ucuna uygun panel jakıyla eşleştirilmeli.
- Alt kapak vidaları: 2 adet M3 × 8 mm. LED için ek vida ve M2 vida gerekmiyor.
- Kaynak fan yatağı: **81,8 × 81,8 × 25,4 mm**, hedef fan **80 × 80 × 25 mm**.
- Fan vida delik merkezleri: 71,5 × 71,5 mm.

## Karbon filtre

5 mm karbon filtre varsayımıyla devam edilecek; filtre satın alımı tasarımı
bekletmeyecek. Geniş ızgaralı kaynak çekmece kullanılacak. Kaynak çekmecenin
nominal iç sınırı yaklaşık 75 × 75 mm, köşeleri yuvarlatılmıştır.

Kaynak iç kontur ve tutucu çıkıntılar esas alınarak her kenarda yaklaşık 0,4 mm
paylı, **yaklaşık 74,2 × 74,2 mm** kesim şablonu hazırlanmıştı. Şablonun
ortasındaki kaldırma deliği karbon filtreye kesilmeyecek. Gerçek çekmecede
kesim payı denenmeli; filtrasyon veya emiş performansı test edilmiş değil.

## V3 LED yerleşim referansı

Referans, orijinal ön çerçevenin ortalanmış baskı koordinatlarıdır:
X yatay; -Y üst taraf; +Z üst saçak derinliğidir. Ön çerçeve sınırları yaklaşık
X ±47,5 / Y ±47,5 / Z 0…23 mm.

- İki PCB merkezi X = -12,5 ve +12,5 mm; her kart X yönünde 24 mm.
- Kartların arasında 1 mm; toplam genişlik 49 mm.
- Kart ön-arka derinliği 11 mm; Z merkezi 16 mm, aralık 10,5…21,5 mm.
- İç tavan Y ≈ -44,9 mm. Yapıştırıcı nominal 0,6 mm.
- PCB arka yüzeyi Y = -44,3 mm; PCB kalınlık varsayımı 1,6 mm.
- PCB + tüm LED bileşenleri için toplam yükseklik varsayımı 3,2 mm.
- Tüm kart / bileşen zarfı Y = -44,3…-41,1 mm.
- 81,8 mm'lik fan geçiş zarfına nominal 0,2 mm pay vardı; küçük pay olduğundan
  gerçek bileşen yüksekliği ve bant kalınlığıyla kuru montaj gerekli.
- Arka filtre bölgesi için Z ≤ 9,8 mm boş tutuldu; nominal aralık 0,7 mm.
  Bu bir dışlama hacmi kontrolüydü, kaynak cihazın tam montajı ve çekmecenin
  tüm hareketi doğrulanmış değildi.
- Kablo iç üst köşeden kenara yapışık yürütülecek; pervane ve filtre yoluna girmeyecek.
- Renderdeki altı SMD LED konumu temsilidir; çakışma kontrolü tüm kart zarfıylaydı.

## Önceki doğrulama ve sınırlar

Önceki çalışma alanında V3'ün dokuz STL'si kapalı ağ / hatalı kenar /
sıfır alanlı üçgen kontrollerinden geçmişti. Orijinal ön çerçeve ve V2 taban /
kapak dosyaları SHA-256 ile karşılaştırılmıştı. Bunlar bu yeni oturumda dosyalar
bulunamadığından yeniden doğrulanmış değildir.

Fiziksel baskı, elektrik, sıcaklık, yapıştırma dayanımı ve filtrasyon testleri
yapılmadı. Ölçüsü eksik başlıca parçalar: güç kartı, anahtar arka derinliği,
LED PCB / bileşen / lehim yüksekliği ve adaptör / jak eşleşmesi.

## Kaynak model ve ürünler

- Model: https://makerworld.com/tr/models/457455-soldering-fume-extractor-usb-c-filter-tray
- Fan: https://www.motorobit.com/80x80x25mm-12v-05a-fan-3-kablolu-08025sa-12r-et
- Mini360: https://www.motorobit.com/2a-mini-ayarlanabilir-voltaj-dusurucu-regulator-ka
- Çoklu kart: https://www.motorobit.com/12v-giris-33v-5v-coklu-cikisli-regulator-karti
- Anahtar: https://www.motorobit.com/kcd3-onoff-anahtar
- LED: https://alkatronik.com/tr/product/lcd/usb-led-lamba-modulu-1760

Başta yüklenen dosyalar: `LTS Fume Extractor.3mf`, `12v Base.3mf`,
`Filter tray wide grid (better Airflow).stl`, `Solder Fan_Boost Module.3mf`,
`Fan Base (w MT3608).3mf`, `TPU Feet.stl`.

## Yeni sohbetin ilk adımı

Önce son V3 ZIP'ini veya orijinal model dosyalarını al. Dosyalar gerçekten
indirilebilir ve açılabilir hale gelmeden önceki yerel dosya bağlantılarını
yenilenmiş / çalışan indirme bağlantıları gibi sunma. V3'ün içten yapıştırılan
LED kararını koru; kullanıcıya yeniden dış LED taşıyıcısı önerme.
