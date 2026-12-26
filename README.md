<p align="center">
  <img src="docs/img/01-giris.png" alt="HEZARFEN giriş ekranı" width="720">
</p>

<h1 align="center">HEZARFEN</h1>
<p align="center"><b>Görüntüden karara: kameradan gelen görüntüyle ürünü denetleyen, sonucu PLC'ye yazan makine görüsü yazılımı</b></p>
<p align="center">
  <a href="https://www.colban.com.tr">www.colban.com.tr</a> ·
  <a href="docs/HEZARFEN-Kurulum-Kilavuzu.pdf">Kurulum kılavuzu (PDF)</a> ·
  <a href="https://github.com/colban/hezarfen/releases/latest">Son sürümü indir</a> ·
  <a href="mailto:destek@colban.com.tr">destek@colban.com.tr</a>
</p>

---

## Tanıtım videosu

[![HEZARFEN tanıtım videosu (1 dk 25 sn, sesli)](docs/img/video-kapak.png)](https://colban.github.io/hezarfen/)

*Görsele tıklayınca video tarayıcıda açılır ([doğrudan indir](https://github.com/colban/hezarfen/raw/main/docs/video/HEZARFEN-tanitim.mp4)). Videodaki bütün görüntüler yapay örnek görüntülerdir.*

## HEZARFEN nedir?

HEZARFEN, üretim hattında **parça var mı, doğru mu, kusurlu mu** sorusunu kamerayla yanıtlayan bir görüntü denetim yazılımıdır. [ÇOLBAN Elektrik Otomasyon](https://www.colban.com.tr) tarafından geliştirilir.

- **Kod yazmadan tasarım:** Denetimi, araçları sürükleyip birbirine bağlayarak kurarsınız: kaynak → görüntü işleme → karar.
- **Güvenli deneme:** Tasarımı kayıtlı videoyla ya da kamerayla canlı denersiniz. Deneme sırasında makineye veya PLC'ye hiçbir sinyal gitmez.
- **Üretim ekranı (NÖBET):** Onaylanan istasyon, PLC'den gelen tetikle görüntü alır ve OK/NG kararını PLC'ye yazar. Operatör yalnız sayaçları, son görüntüyü ve alarmları görür.
- **Kendi bilgisayarınızda çalışır:** Görüntüleriniz ve projeleriniz ÇOLBAN'a gönderilmez. 30 günlük deneme günde en az bir kez internetten onay alır; geçerli ticari lisansla internet gerekmez ([ayrıntı](#lisans-30-günlük-deneme-ve-ticari-lisans)).

## Ne işe yarar? Örnek denetimler

Uygulama hazır şablonlarla gelir. Her şablon kendi örnek videosuyla açılır:

| Şablon | Ne yapar |
| --- | --- |
| Parça var mı? | Bantta parça olup olmadığını denetler |
| Leke ve çizik kontrolü | Açık renkli yüzeyde koyu leke veya çizik varsa NG verir |
| Parça sayma | Kutudaki parça sayısı beklenenden farklıysa NG verir |
| Renk uygunluğu | Parçanın doğru renkte olduğunu oranla doğrular |
| Kenar arası ölçü | İki kenar arasındaki mesafeyi ölçer |
| QR kod okuma | Etikette okunabilir QR kod yoksa NG verir |
| Konum kontrolü | Parça beklenen bölgede değilse NG verir |
| EAN-13 barkod okuma | Etikette okunabilir EAN-13 barkod yoksa NG verir |
| Delik sayısı kontrolü | Parçadaki delik sayısı beklenenden farklıysa NG verir |
| Doğru parça kontrolü | Parça beklenen görünümde değilse NG verir |
| ONNX sınıflandırma | Kendi yapay zekâ modelinizin kararını OK/NG'ye bağlar |

Tasarım ekranında 70 araç vardır. 36 görüntü işleme, 19 bulma ve ölçme, 6 mantık, 5 çıkış, 2 kaynak ve 2 yapay zekâ aracı bulunur. Örnek araçlar: eşik, morfoloji, kontur, renk aralığı, kenar kumpası, QR okuma, ONNX/TensorRT çıkarımı ve diğerleri.

## Ekran görüntüleri

**Şablondan proje oluşturma.** Hazır bir denetimle başlayın, sonra kendinize göre değiştirin.

<img src="docs/img/03-sablondan-proje.png" alt="Şablondan oluştur penceresi" width="900">

**Tasarım ve canlı deneme.** Akışı kurun, ayarları değiştirin, OK/NG sonucunu anında görün. Deneme PLC'ye yazmaz.

<img src="docs/img/05-sonuc-ok-ng.png" alt="Tasarım ekranında canlı deneme ve OK/NG sonuçları" width="900">

**Üretim ayarları.** Kamera, PLC bağlantısı ve karar tek pencerede istasyon projesine dönüşür. Kararı basit bölge sayma kuralı ya da kaydettiğiniz tasarım akışı verir.

<img src="docs/img/06-uretim-ayarlari.png" alt="Üretim ayarları penceresi" width="900">

**Üretim ekranı (NÖBET).** Operatörün gördüğü ekran: PLC onaylı OK/NG sayaçları, son denetim görüntüsü, istasyon, PLC, kamera ve lisans durumu.

<img src="docs/img/08-nobet.png" alt="NÖBET üretim ekranı" width="900">

*Ekran görüntülerindeki bütün görüntüler yapay örnek görüntülerdir. Ekranlar 1.0.0 sürümünden alınmıştır; 1.1.2'de bazı pencereler farklı görünebilir.*

## Hangi kameralar bağlanabilir?

| Kamera türü | Nasıl bağlanır | Tasarım ve deneme | Üretim (NÖBET) | Not |
| --- | --- | --- | --- | --- |
| **Basler GigE Vision** endüstriyel kamera | Ethernet (GigE), Basler pylon sürücüsüyle | ✅ | ✅ | Üretimde bu sürümde desteklenen tek kamera budur. Donanım tetiği (FrameStart) ve tetik sayacı kullanılır. Basler sürücüsü pakette yoktur; Basler'den indirip bir kez hazırlarsınız (aşağıdaki nota bakın). Gerçek kamerayla donanım kabul testi henüz yapılmadı. |
| **Hikrobot** endüstriyel kamera (GigE / USB3) | Hikrobot MVS sürücüsüyle | ✅ | — | MVS sürücüsü gerekir. Sürücü bu sayfadaki pakette yoktur ve kurulum betiği onu bağlamaz; bu paketle çalışmaz. |
| **USB kamera (UVC)**: web kamerası, USB mikroskop vb. | Bilgisayara USB ile takılı, ör. `/dev/video0` | ✅ | — | Kamerayı kurulumdan önce takın; kurulum betiği uygulamaya bağlar. **Kameraları bul** düğmesi listeler. |
| **IP / ağ kamerası (RTSP)**: güvenlik kameraları, çoğu IP kamera | Ağ üzerinden `rtsp://` adresiyle | ✅ | — | **Kamerayı bul** düğmesi adresi arar; adresi elle de yazabilirsiniz. Kullanıcı adı ve parola projeye kaydedilmez. |
| **Kayıtlı video dosyası** | Dosya seçerek (ör. MJPEG kodlu AVI) | ✅ | Kuru çalışma (lisans ister) | Kamera olmadan deneme ve eğitim içindir. Kuru çalışma PLC'ye yazmaz. Her şablon kendi örnek videosuyla gelir. |
| **Termal kamera (Optris PI / Xi serisi)** | USB / Ethernet, Optris irDirectSDK sürücüsüyle | 🔜 | 🔜 | Her pikselin sıcaklığını °C olarak okur. Sıcaklık eşiğiyle OK/NG kararı verir: sızdırmazlık, kaynak/yapıştırma, ısıl işlem, sıcak nokta ve aşırı ısınma denetimi için. Geliştirme sürüyor. |
| **Diğer GigE Vision / USB3 Vision kameralar** (FLIR, Allied Vision, Daheng, IDS vb.) | Ethernet / USB3, standart GenICam üzerinden | 🔜 | 🔜 | Marka bağımsız genel sürücü geliştiriliyor. |

✅ = yazılım destekliyor, 🔜 = geliştiriliyor, — = bu sürümde yok.

> **Bu sayfadaki kurulum paketiyle ne çalışır?**
>
> - **Video dosyası ve ağ kamerası (RTSP):** Ek bir işlem gerekmez.
> - **USB kamera:** Kurulum betiği, Ubuntu'nun gördüğü kameraları (`/dev/video*`) uygulamaya bağlar. Kamera takar ya da çıkarırsanız kurulum komutunu yeniden çalıştırın. Windows + WSL2'de Windows'a takılan USB kamera Ubuntu'da kendiliğinden görünmez.
> - **NVIDIA ekran kartı:** Sürücü ve NVIDIA Container Toolkit çalışıyorsa kart bağlanır; yoksa uygulama işlemciyle çalışır.
> - **Basler:** Basler dosyaları pakette yoktur ve betik onları indirmez. İki dosyayı Basler'den indirir, tek komutla hazırlar ve kurulum komutunu yeniden çalıştırırsınız ([adımlar](docs/KURULUM.md#basler-kamerayı-hazırlama)). Hazırlamazsanız kurulum sürer, tasarım ve deneme çalışır. **Üretim (NÖBET) yalnız Basler kamerayla çalışır.** Basler sürücüsü benzetim kamerasıyla denendi, gerçek kamerayla donanım kabul testi henüz yapılmadı; ÇOLBAN ile kabul testi yapmadan üretimde kullanmayın.
>
> Üretim hattı kurmadan ya da Basler/Hikrobot kamera almadan önce [destek@colban.com.tr](mailto:destek@colban.com.tr) adresine yazın. Ayrıntı: [docs/KURULUM.md → Kamera ve ekran kartı](docs/KURULUM.md#kamera-ve-ekran-kartı).

**Kamera bulma:** Uygulamada **Ayarlar → Kameralar → Kameraları bul** düğmesi aynı ağdaki GigE kameraları (Basler, Hikrobot) ve bilgisayara takılı USB kameraları listeler. Listede olmayan USB kamerayı aygıt yoluyla elle eklersiniz. IP kamera için türü **Ağ kamerası (RTSP)** seçip **Kamerayı bul** düğmesine basın: kameranın IP adresini ya da yerel ağınızı (ör. `192.168.1.0/24`) yazar, bulunan görüntüyü listeden seçersiniz. Alanı boş bırakırsanız ağdaki ONVIF kameralar aranır. Kameraya isteğe bağlı bir ad verebilirsiniz; listelerde bu ad görünür.

**Yol haritası:** Bütün kamera türlerinin üretimde (NÖBET) de kullanılabilmesi üzerinde çalışılıyor. Donanım tetiği olan endüstriyel kameralar tetikle, USB ve IP kameralar PLC tetiği geldiğinde alınan en güncel kareyle çalışacak. Her yeni destek bu tabloya işlenir.

**GigE Vision hakkında:** GigE Vision bir endüstri standardıdır. **Kameraları bul** düğmesi standart keşif protokolüyle (GVCP) ağdaki bütün GigE Vision kameraları görür. Görüntü alma bugün Basler ve Hikrobot sürücüleriyle yapılıyor, marka bağımsız genel sürücü yolda.

Kameranızın uygun olup olmadığını bilmiyorsanız modelini [destek@colban.com.tr](mailto:destek@colban.com.tr) adresine yazın.

## Yapay zekâ ajanıyla kullanım (MCP)

HEZARFEN, **Model Context Protocol (MCP)** ile **Claude Code** ve **OpenAI Codex** gibi yapay zekâ ajanlarına bağlanır. Ajana sohbetle iş verirsiniz, ajan uygulamanın kendi araçlarını kullanır. Örnek istek:

> varlik şablonundan 'Hat 1 varlık' adlı proje oluştur, dene, sonuçları özetle

**Ajanın kullanabildiği araçlar**

| Grup | Araçlar | Ne yapar |
| --- | --- | --- |
| Oturum | `session_status`, `plc_catalog` | Oturum durumunu ve kayıtlı PLC bağlantılarını okur |
| Katalog | `node_catalog`, `node_example`, `template_list` | Görüntü işleme araçlarını, örneklerini ve hazır şablonları listeler |
| Proje | `project_list`, `project_get`, `project_create`, `project_validate`, `project_save`, `template_create` | Proje oluşturur, akışı doğrular ve kaydeder |
| Kaynak | `source_list`, `source_bind` | Kamerayı veya videoyu projeye bağlar |
| Tasarım denemesi | `trial_start`, `trial_status`, `trial_results`, `trial_stop`, `preview_frame` | Projeyi dener, OK/NG sonuçlarını ve önizleme karesini okur |
| Üretim | `station_preflight`, `station_setup`, `station_status`, `live_results`, `production_handover`, `station_stop` | İstasyonu ayarlar, üretime alır, durumu okur, durdurur |

**Güvenlik**
- Ajan yalnız yöneticinin **Yönetim → Ajan anahtarları** bölümünde oluşturduğu anahtarla bağlanır. Anahtar 1–30 gün geçerlidir ve istendiği an iptal edilebilir.
- Her anahtarın izinleri ayrı seçilir: okuma, proje düzenleme, deneme, üretim durumu, durdurma, önizleme, üretime alma.
- **Üretime alma varsayılan olarak kapalıdır.** Yönetici hem **Ajan üretime alabilir** anahtarını açmalı hem de ajan anahtarına bu izni vermelidir.
- Ajan erişimi 30 günlük denemede ve Pro pakette açıktır; Standart pakette kapalıdır. Denemede üretim açılmadığı için ajan da üretime alamaz.
- Ajan raporları açamaz. Ajanın yaptığı her değişiklik denetim kaydına ajanın etiketiyle yazılır.
- Anahtar istemci bilgisayarında yerel sır dosyasında durur; sohbete, komut satırına veya proje dosyasına yazılmaz.

**Bağlantı:** Ajan paketini kurduktan sonra **Yönetim → Ajan anahtarları** bölümünde anahtar oluşturun ve istemcinize göre şu komutlardan birini çalıştırın:

```sh
hezarfen-mcp install --claude --target http://127.0.0.1:8080
hezarfen-mcp install --codex --target http://127.0.0.1:8080
```

Komut anahtarı sorar, yerel sır dosyasına kaydeder ve istemci kaydını sizin yerinize yapar. `hezarfen-mcp`, ajan paketini kurduğunuz klasördedir: Linux'ta `$HOME/hezarfen-agent/bin`, Windows'ta `%LOCALAPPDATA%\hezarfen-agent\Scripts`. Uygulama başka bir porttaysa adresi değiştirin.

Ajan paketi için [destek@colban.com.tr](mailto:destek@colban.com.tr) adresine yazın.

## Tasarımda PLC bağlantıları

Tasarımda PLC bağlantıları penceresi Modbus TCP ve OPC UA bağlantılarını destekler. Yerleşik simülatörleri **Simülatörleri başlat** düğmesiyle açabilirsiniz. PLC Tetik, PLC Oku, PLC Yaz ve PLC Sayı Yaz araçları bulunur. Tasarımda PLC'ye yazma kapalıdır. Yazma yalnız üretimde (NÖBET) yapılır.

## Raporlar

Raporlar penceresi üretim kaydından (NÖBET) HTML rapor ve istatistik hazırlar. **Gün (yerel saat)** alanı bir günün tamamını seçer; isterseniz tarih aralığını yerel saatle kendiniz girin. Rapor, kayıtlardaki lisans kimliklerini de gösterir.

Raporlar Pro pakette açıktır. 30 günlük denemede çıkış izni kapalı olduğu için rapor hazırlanamaz; pencere bunu bildirir.

## Bu sürümde desteklenenler

| Konu | Destek |
| --- | --- |
| Üretimde (NÖBET) kamera | Basler GigE. Sürücüyü Basler'den indirip hazırlarsınız ([adımlar](docs/KURULUM.md#basler-kamerayı-hazırlama)). Gerçek kamerayla kabul testi henüz yapılmadı. |
| Üretimde (NÖBET) PLC | Mitsubishi FX5U, SLMP 3E (ikili). Modbus TCP, Siemens S7 ve Beckhoff TwinCAT (ADS) de seçilebilir; bu üçü yalnız benzetim ortamında denendi, gerçek PLC ile denenmedi. ÇOLBAN ile kabul testi yapmadan üretimde kullanmayın. |
| Tasarım ve denemede kaynak | Kayıtlı video, Basler, Hikrobot, USB (UVC) ve RTSP kameralar (ayrıntı: [Hangi kameralar bağlanabilir?](#hangi-kameralar-bağlanabilir)) |
| Üretimde karar kaynağı | **Bölge sayma kuralı** (gri tonlama → eşik → kontur sayımı → karşılaştırma → OK/NG) ya da kaydettiğiniz **Açık tasarım akışı** |
| Üretimde kamera sayısı | Bir üretim projesi tek kamerayla çalışır |
| Kullanıcı rolleri | Yönetici, geliştirici, operatör |
| İşletim sistemi | Ubuntu 24.04 ya da Windows 11 + WSL2 (Ubuntu 24.04), 64 bit x86 |

Üretime alınacak tasarım akışında tek kamera ya da video kaynağı ve tek OK/NG kararı bulunmalıdır; kaynağın yerine istasyonda seçtiğiniz kamera geçer. **ONNX ve TensorRT araçları bu sürümde üretimde çalışmaz**, yalnız Tasarım ekranında denenir. PLC, çok kamera ve sonuç kaydetme araçları içeren akış da üretime alınmaz.

## Kurulum

Ayrıntılı, resimli anlatım: **[Kurulum ve İlk Kullanım Kılavuzu (PDF)](docs/HEZARFEN-Kurulum-Kilavuzu.pdf)** · Metin hâli: [docs/KURULUM.md](docs/KURULUM.md)

**Gerekenler:** Ubuntu 24.04 ya da Windows 11 + WSL2 (Ubuntu 24.04), Docker, en az 45 GB boş disk (indirilen paket yaklaşık 8,66 GB, kurulu uygulama imajı yaklaşık 23 GB). Kurulum ve deneme için kamera, PLC ve NVIDIA ekran kartı gerekmez. Deneme süresince internet gerekir: bilgisayar günde en az bir kez `lisans.colban.com.tr` adresine HTTPS (TCP 443) ile ulaşmalıdır.

> **1.1.0 ile üretim yapıyorsanız 1.1.2'ye geçin:** 1.1.0'da disk doluyken **Üretimi durdur** isteği reddediliyor ve üretim çalışmaya devam ediyordu. 1.1.1 ve sonrası bunu düzeltir. Güncelleme komutu aşağıdadır ve üretimi durdurur; planlı bir duruşta yapın.

> **1.0.0 kullanıyorsanız önce okuyun:** 1.1.0'da lisanssız kullanım koşulu değişti. Lisanssız kurulum artık süresiz değildir; 30 günlük, internetten onaylanan denemeyle çalışır ve süre bitince uygulama kapanır. Yükseltmeden önce [1.0.0'dan yükseltme](#100dan-yükseltme) bölümünü okuyun.

Ubuntu penceresinde tek satır:

```sh
curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kur.sh | sh
```

Komut, paketi bu sayfanın [Releases](https://github.com/colban/hezarfen/releases) bölümünden indirir (1.1.2: yaklaşık 8,66 GB, 5 parça). Ardından her parçayı doğrular, birleştirip kurar. Bitince şu satır görünür:

```
Hazır: tarayıcıda http://127.0.0.1:8080 adresini açın.
```

Tarayıcıda bu adresi açın ve yönetici hesabınızı oluşturun. Varsayılan parola yoktur. İlk açılışta bilgisayar internete bağlı olmalıdır; ilk onay alınmadan uygulama **Lisans gerekli** ekranında kalır. İnternet yoksa yönetici hesabını bu ekranda oluşturup lisans isteyebilirsiniz.

### 1.0.0'dan yükseltme

**Yükseltmeden önce bilin:**

- **Lisansınız yoksa** 1.1.0 ilk onayı aldığı anda 30 günlük deneme başlar. Süre bitince ya da günlük onay alınamayınca uygulamanın tamamı kapanır. Tasarım ve video denemesi de buna dahildir.
- **Lisans dosyanız varsa** geçerli kaldığı sürece özellik kaybı olmadan çalışır ve internet istemez.
- Yükseltme sırasında uygulama durur, **üretim de durur**. Planlı bir duruşta yapın.
- Eski sürüme dönüş desteklenmez.

```sh
curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kur.sh | sh -s -- --guncelle
```

Komut sırasıyla şunları yapar:

1. Yeni paketi indirir ve doğrular. Uygulama çalışmaya devam eder.
2. Verilerinizin yeni sürümle okunabildiğini denetler. Okunamayan kayıt varsa listesini yazar ve **hiçbir şeyi değiştirmeden durur**; uygulamanız çalışmayı sürdürür.
3. Uygulamayı durdurur ve verinizi `<kurulum klasörü>/yedek/` altına yedekler.
4. Yeni sürümü aynı port ve ağ ayarıyla başlatır, sonra eski paket klasörünü siler.

Yükseltmeden önce en az 40 GB boş yer bırakın; yedek için ayrıca verinizin boyutu kadar yer ve yaklaşık 1 GB gerekir. Uygulamayı başka bir klasöre kurduysanız komuta `--klasor` ile o klasörü ekleyin.

`--guncelle` yazmadan çalıştırılan kurulum komutu yükseltme yapmaz: kurulu sürümü yeniden başlatır ve yeni sürüm varsa haber verir. Uygulama bu sırada kısa süre kapanır. `yedek` klasörü parola özetlerini ve lisansı içerir; başkasıyla paylaşmayın. Sorun olursa bu klasörü silmeyin ve [destek@colban.com.tr](mailto:destek@colban.com.tr) adresine yazın.

<details>
<summary><b>Seçenekler, internetsiz kurulum ve kaldırma</b></summary>

```sh
# başka port ya da klasör
curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kur.sh | sh -s -- --port 8090 --klasor ~/hezarfen
```

| Seçenek | Açıklama |
| --- | --- |
| `--surum TAG` | Belirli sürümü kurar (örn. `v1.1.2-443114cc`; adlar Releases sayfasındadır). Verilmezse en son sürüm kurulur. |
| `--port PORT` | Uygulama portu. Verilmezse kurulu port korunur; ilk kurulumda 8080. |
| `--klasor DIR` | Kurulum klasörü (varsayılan `~/hezarfen`). |
| `--guncelle` | Kurulu uygulamayı yeni sürüme yükseltir ([önce okuyun](#100dan-yükseltme)). |

İndirme yarıda kesilirse aynı komutu yeniden çalıştırın; kaldığı yerden sürer.

**İnternetsiz bilgisayar:** Docker kurulu bir bilgisayara paket internetsiz kurulabilir ama 30 günlük deneme internetsiz açılmaz. Böyle bir bilgisayarda **Lisans gerekli** ekranında yönetici hesabını oluşturun, lisans isteğini indirip başka bir bilgisayardan gönderin ve gelen lisansı aynı ekrandan yükleyin. Releases sayfasındaki bütün dosyaları başka bir bilgisayarda indirip USB bellekle taşıyın, sonra:

```sh
sha256sum -c PARTS.sha256
cat hezarfen-musteri-2026-12-26-443114cc.tar.gz.part-* > hezarfen-musteri-2026-12-26-443114cc.tar.gz
sha256sum -c hezarfen-musteri-2026-12-26-443114cc.tar.gz.sha256
tar -xzf hezarfen-musteri-2026-12-26-443114cc.tar.gz
cd hezarfen-musteri-2026-12-26-443114cc && sh demo-kur.sh 8080
```

Başka bir sürüm indirdiyseniz komutlardaki adı indirdiğiniz dosyanın adıyla değiştirin.

**Kaldırma:**

```sh
curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kaldir.sh | sh
```

Seçenek vermek için sonuna `-s --` ve seçeneği ekleyin, ör. `... | sh -s -- --imaj`.

| Seçenek | Ne yapar |
| --- | --- |
| (seçeneksiz) | Uygulamayı ve bilgisayar kimliği dosyasını siler; veriler ve imaj saklanır. |
| `--klasor DIR` | Kurulum klasörü (varsayılan `~/hezarfen`). |
| `--imaj` | Uygulama imajlarını da siler. |
| `--veri-sil` | **Projeleri, kullanıcıları ve lisansı kalıcı olarak siler.** Önce yedek alın. |
| `--kimlik-koru` | Bilgisayar kimliği dosyasını silmez. |

Kurulum klasörü ve içindeki `yedek` klasörü hiçbir seçenekle silinmez.

Hata mesajlarının anlamı ve çözümü için [docs/KURULUM.md](docs/KURULUM.md) dosyasına bakın.
</details>

## Lisans: 30 günlük deneme ve ticari lisans

**1. Kurun ve 30 gün deneyin.**
Lisans dosyası olmadan kurulan uygulama 30 günlük denemeyle çalışır; ayrıca başvurmanız gerekmez. Süre, uygulama onay sunucusuna ilk kez ulaştığında başlar. Proje oluşturabilir, denetimi tasarlayabilir, örnek videolarla, kendi videolarınızla, USB ya da ağ kamerasıyla deneyebilirsiniz. **Denemede üretim ekranı (NÖBET) başlatılamaz, PLC'ye yazılmaz ve rapor hazırlanamaz.**

- **İnternet gerekir:** Bilgisayar günde en az bir kez `lisans.colban.com.tr` adresine HTTPS (TCP 443) ile ulaşmalıdır. Güvenlik duvarında bu çıkışa izin verin.
- **Süre dolunca ya da günlük onay alınamayınca** uygulamanın tamamı kapanır ve **Lisans gerekli** ekranı açılır. Projeleriniz silinmez. Onay sorunu internet gelince kendiliğinden düzelir; süre dolduysa lisans yüklemeniz gerekir.
- **Yeniden kurmak süreyi uzatmaz.**
- **Ne gönderilir?** Bilgisayar kimliğinin geri çevrilemeyen özeti, tek kullanımlık rastgele bir sayı, ürün adı ve sürüm numarası. Proje, görüntü, kullanıcı adı ve parola gönderilmez.

**2. Üretimde kullanın: ticari lisans.**
Ticari lisans, programın kurulu olduğu tek bir bilgisayarda (istasyonda) canlı üretimi açar. Üretim için ayrıca desteklenen bir kamera gerekir; bu sürümde Basler GigE kullanılır ve sürücüsünü siz hazırlarsınız ([ayrıntı](#hangi-kameralar-bağlanabilir)). Geçerli lisans yüklü bilgisayar internete bağlanmak zorunda değildir. Birden fazla istasyon için her bilgisayara ayrı lisans gerekir. Fiyat ve koşullar satış sözleşmesinde belirlenir.

| Paket | Kapsam |
| --- | --- |
| **Standart** | 2 kamera hakkı ve üretim ekranı (NÖBET) |
| **Pro** | 4 kamera hakkı, üretim ekranı (NÖBET), raporlar, ajan erişimi (MCP) ve derin öğrenme hakkı. Derin öğrenme araçları bu sürümde üretimde çalışmaz. |

1.0.0 için verilmiş, paket adı taşımayan lisanslar bütün özellikleri açık tutar.

**Lisans nasıl istenir?**
1. Uygulamada **Yönetim → Lisans → Lisans isteğini indir** düğmesine basın. Uygulama kapandıysa **Lisans gerekli** ekranında yönetici hesabıyla giriş yapın; aynı düğme oradadır. İnen küçük dosya yalnız bilgisayarınızı tanıtır; parola, proje ya da görüntü içermez.
2. Dosyayı destek@colban.com.tr adresine gönderin ve istediğiniz paketi yazın.
3. Size gönderdiğimiz lisans dosyasını aynı ekrandaki **Lisans yükle** düğmesiyle yükleyin.

Ayrıntılar: [docs/LISANS.md](docs/LISANS.md) · [LICENSE-NOTICE.md](LICENSE-NOTICE.md)

Bu depo yalnız kurulum betiklerini ve belgeleri içerir. HEZARFEN yazılımı ÇOLBAN'ın tescilli ürünüdür; kaynak kodu dağıtılmaz.

## İletişim

- Web: [www.colban.com.tr](https://www.colban.com.tr)
- Destek: [destek@colban.com.tr](mailto:destek@colban.com.tr)

Destek isterken parola, lisans dosyası ya da müşteri görüntüsü göndermeyin.

<details>
<summary>Yayın (yalnız ÇOLBAN personeli)</summary>

```sh
bash scripts/yayinla.sh hezarfen-musteri-2026-12-26-443114cc.tar.gz v1.1.2-443114cc
```

Betik paketi doğrular, parçalara ayırır, `PARTS.sha256` ve `SURUM` dosyalarını yazar ve `gh release create ...` komutunu yazdırır (kendisi çalıştırmaz).
</details>
