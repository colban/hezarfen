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
- **Kendi bilgisayarınızda çalışır:** Kurulumdan sonra internet gerekmez. Görüntüleriniz ve projeleriniz bilgisayarınızdan çıkmaz; ÇOLBAN'a da bağlanmaz.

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
| ONNX sınıflandırma | Kendi yapay zekâ modelinizin kararını OK/NG'ye bağlar |

Tasarım ekranında 70 araç vardır. 36 görüntü işleme, 19 bulma ve ölçme, 6 mantık, 5 çıkış, 2 kaynak ve 2 yapay zekâ aracı bulunur. Örnek araçlar: eşik, morfoloji, kontur, renk aralığı, kenar kumpası, QR okuma, ONNX/TensorRT çıkarımı ve diğerleri.

## Ekran görüntüleri

**Şablondan proje oluşturma.** Hazır bir denetimle başlayın, sonra kendinize göre değiştirin.

<img src="docs/img/03-sablondan-proje.png" alt="Şablondan oluştur penceresi" width="900">

**Tasarım ve canlı deneme.** Akışı kurun, ayarları değiştirin, OK/NG sonucunu anında görün. Deneme PLC'ye yazmaz.

<img src="docs/img/05-sonuc-ok-ng.png" alt="Tasarım ekranında canlı deneme ve OK/NG sonuçları" width="900">

**Üretim ayarları.** Kamera, PLC bağlantısı ve karar kuralı tek pencerede istasyon projesine dönüşür.

<img src="docs/img/06-uretim-ayarlari.png" alt="Üretim ayarları penceresi" width="900">

**Üretim ekranı (NÖBET).** Operatörün gördüğü ekran: PLC onaylı OK/NG sayaçları, son denetim görüntüsü, istasyon, PLC, kamera ve lisans durumu.

<img src="docs/img/08-nobet.png" alt="NÖBET üretim ekranı" width="900">

*Ekran görüntülerindeki bütün görüntüler yapay örnek görüntülerdir.*

## Hangi kameralar bağlanabilir?

| Kamera türü | Nasıl bağlanır | Tasarım ve deneme | Üretim (NÖBET) | Not |
| --- | --- | --- | --- | --- |
| **Basler GigE Vision** endüstriyel kamera | Ethernet (GigE), Basler pylon sürücüsüyle | ✅ | ✅ | Üretimde bu sürümde desteklenen kamera budur. Donanım tetiği (FrameStart) ve tetik sayacı kullanılır. Basler'in pylon çalışma zamanı, Basler'in lisans koşullarıyla kurulumda ayrıca indirilir. |
| **Hikrobot** endüstriyel kamera (GigE / USB3) | Hikrobot MVS sürücüsüyle | ✅ | — | MVS sürücüsünün bilgisayarda kurulu olması gerekir. |
| **USB kamera (UVC)**: web kamerası, USB mikroskop vb. | Bilgisayara USB ile takılı, ör. `/dev/video0` | ✅ | — | **Kameraları bul** düğmesi listeler. |
| **IP / ağ kamerası (RTSP)**: güvenlik kameraları, çoğu IP kamera | Ağ üzerinden `rtsp://` adresiyle | ✅ | — | Otomatik aranmaz; kameranın RTSP adresini elle yazarsınız. Kullanıcı adı ve parola projeye kaydedilmez. |
| **Kayıtlı video dosyası** | Dosya seçerek (ör. MJPEG kodlu AVI) | ✅ | Kuru çalışma | Kamera olmadan deneme ve eğitim içindir. Her şablon kendi örnek videosuyla gelir. |
| **Termal kamera (Optris PI / Xi serisi)** | USB / Ethernet, Optris irDirectSDK sürücüsüyle | 🔜 | 🔜 | Her pikselin sıcaklığını °C olarak okur. Sıcaklık eşiğiyle OK/NG kararı verir: sızdırmazlık, kaynak/yapıştırma, ısıl işlem, sıcak nokta ve aşırı ısınma denetimi için. Geliştirme sürüyor. |
| **Diğer GigE Vision / USB3 Vision kameralar** (FLIR, Allied Vision, Daheng, IDS vb.) | Ethernet / USB3, standart GenICam üzerinden | 🔜 | 🔜 | Marka bağımsız genel sürücü geliştiriliyor. |

✅ = destekleniyor, 🔜 = geliştiriliyor, — = bu sürümde yok.

**Kamera bulma:** Uygulamada **Ayarlar → Kameralar → Kameraları bul** düğmesi aynı ağdaki GigE kameraları (Basler, Hikrobot) ve bilgisayara takılı USB kameraları listeler. Listede olmayan USB kamerayı aygıt yoluyla, IP kamerayı RTSP adresiyle elle eklersiniz.

**Yol haritası:** Bütün kamera türlerinin üretimde (NÖBET) de kullanılabilmesi üzerinde çalışılıyor. Donanım tetiği olan endüstriyel kameralar tetikle, USB ve IP kameralar PLC tetiği geldiğinde alınan en güncel kareyle çalışacak. Her yeni destek bu tabloya işlenir.

**GigE Vision hakkında:** GigE Vision bir endüstri standardıdır. **Kameraları bul** düğmesi standart keşif protokolüyle (GVCP) ağdaki bütün GigE Vision kameraları görür. Görüntü alma bugün Basler ve Hikrobot sürücüleriyle yapılıyor, marka bağımsız genel sürücü yolda.

Kameranızın uygun olup olmadığını bilmiyorsanız modelini [destek@colban.com.tr](mailto:destek@colban.com.tr) adresine yazın.

## Yapay zekâ ajanıyla kullanım (MCP)

HEZARFEN, **Model Context Protocol (MCP)** ile **Claude Code** ve **OpenAI Codex** gibi yapay zekâ ajanlarına bağlanır. Ajana sohbetle iş verirsiniz, ajan uygulamanın kendi araçlarını kullanır. Örnek istek:

> varlik şablonundan 'Hat 1 varlık' adlı proje oluştur, dene, sonuçları özetle

**Ajanın kullanabildiği araçlar**

| Grup | Araçlar | Ne yapar |
| --- | --- | --- |
| Katalog | `node_catalog`, `node_example`, `template_list` | Görüntü işleme araçlarını, örneklerini ve hazır şablonları listeler |
| Proje | `project_list`, `project_get`, `project_create`, `project_validate`, `project_save`, `template_create` | Proje oluşturur, akışı doğrular ve kaydeder |
| Kaynak | `source_list`, `source_bind` | Kamerayı veya videoyu projeye bağlar |
| Tasarım denemesi | `trial_start`, `trial_status`, `trial_results`, `trial_stop`, `preview_frame` | Projeyi dener, OK/NG sonuçlarını ve önizleme karesini okur |
| Üretim | `station_preflight`, `station_setup`, `station_status`, `live_results`, `production_handover`, `station_stop` | İstasyonu ayarlar, üretime alır, durumu okur, durdurur |

**Güvenlik**
- Ajan yalnız yöneticinin **Yönetim → Ajan anahtarları** bölümünde oluşturduğu anahtarla bağlanır. Anahtar 1–30 gün geçerlidir ve istendiği an iptal edilebilir.
- Her anahtarın izinleri ayrı seçilir: okuma, proje düzenleme, deneme, üretim durumu, durdurma, önizleme, üretime alma.
- **Üretime alma varsayılan olarak kapalıdır.** Yönetici hem **Ajan üretime alabilir** anahtarını açmalı hem de ajan anahtarına bu izni vermelidir.
- Ajan raporları açamaz. Ajanın yaptığı her değişiklik denetim kaydına ajanın etiketiyle yazılır.
- Anahtar istemci bilgisayarında yerel sır dosyasında durur; sohbete, komut satırına veya proje dosyasına yazılmaz.

**Bağlantı:** Yönetim → Ajan anahtarları ekranındaki bilgileri kullanın:

```text
Claude Code:
claude mcp add --transport stdio --scope user vision_local -- /opt/hezarfen/bin/hezarfen-mcp serve --secret-file /home/USER/.config/vision-agent/token

Codex (~/.codex/config.toml):
[mcp_servers.vision_local]
command = "/opt/hezarfen/bin/hezarfen-mcp"
args = ["serve", "--secret-file", "/home/USER/.config/vision-agent/token"]
```

USER yerine kendi kullanıcı adınızı yazın; anahtar dosyasını Ajan anahtarları ekranında oluşturduğunuz anahtarla doldurun.

Ajan paketi için [destek@colban.com.tr](mailto:destek@colban.com.tr) adresine yazın.

## Tasarımda PLC bağlantıları

Tasarımda PLC bağlantıları penceresi Modbus TCP ve OPC UA bağlantılarını destekler. Yerleşik simülatörleri **Simülatörleri başlat** düğmesiyle açabilirsiniz. PLC Tetik, PLC Oku, PLC Yaz ve PLC Sayı Yaz araçları bulunur. Tasarımda PLC'ye yazma kapalıdır. Yazma yalnız üretimde (NÖBET) yapılır.

## Raporlar

Raporlar penceresi üretim kaydından (NÖBET) HTML rapor ve istatistik hazırlar. Tarih aralığını girin. Deneme kurulumunda çıkış izni kapalıdır. Bu nedenle rapor hazırlanamaz; pencere bunu bildirir. Saatleri UTC olarak girin. İstanbul UTC+3'tür.

## Bu sürümde desteklenenler

| Konu | Destek |
| --- | --- |
| Üretimde (NÖBET) kamera | Basler GigE |
| Üretimde (NÖBET) PLC | Mitsubishi FX5U, SLMP 3E (ikili) |
| Tasarım ve denemede kaynak | Kayıtlı video, Basler, Hikrobot, USB (UVC) ve RTSP kameralar (ayrıntı: [Hangi kameralar bağlanabilir?](#hangi-kameralar-bağlanabilir)) |
| Üretimdeki denetim zinciri | Gri tonlama → eşik → kontur sayımı → karar kuralı → OK/NG |
| Kullanıcı rolleri | Yönetici, geliştirici, operatör |
| İşletim sistemi | Ubuntu 22.04/24.04 ya da Windows 11 + WSL2 (Ubuntu) |

Tasarım ekranında kurulan diğer araçlar (ONNX, TensorRT ve OpenCV araçları dahil) bu sürümde tasarım ve denemede çalışır; üretim ekranına aktarılmaz.

## Kurulum

Ayrıntılı, resimli anlatım: **[Kurulum ve İlk Kullanım Kılavuzu (PDF)](docs/HEZARFEN-Kurulum-Kilavuzu.pdf)** · Metin hâli: [docs/KURULUM.md](docs/KURULUM.md)

**Gerekenler:** Ubuntu ya da Windows 11 + WSL2, Docker, en az 45 GB boş disk. NVIDIA ekran kartı önerilir ama zorunlu değildir.

Ubuntu penceresinde tek satır:

```sh
curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kur.sh | sh
```

Komut, paketi bu sayfanın [Releases](https://github.com/colban/hezarfen/releases) bölümünden indirir (yaklaşık 8,7 GB). Ardından her parçayı doğrular, birleştirip kurar. Bitince şu satır görünür:

```
Hazır: tarayıcıda http://127.0.0.1:8080 adresini açın.
```

Tarayıcıda bu adresi açın ve yönetici hesabınızı oluşturun. Varsayılan parola yoktur.

<details>
<summary><b>Seçenekler, internetsiz kurulum ve kaldırma</b></summary>

```sh
# başka port ya da klasör
curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kur.sh | sh -s -- --port 8090 --klasor ~/hezarfen
```

| Seçenek | Açıklama |
| --- | --- |
| `--surum TAG` | Belirli sürümü kurar (örn. `v1.0.0-f668003a`). Verilmezse en son sürüm kurulur. |
| `--port PORT` | Uygulama portu (varsayılan 8080). |
| `--klasor DIR` | Kurulum klasörü (varsayılan `~/hezarfen`). |

İndirme yarıda kesilirse aynı komutu yeniden çalıştırın; kaldığı yerden sürer.

**İnternetsiz bilgisayar:** Releases sayfasındaki bütün dosyaları başka bir bilgisayarda indirip USB bellekle taşıyın, sonra:

```sh
sha256sum -c PARTS.sha256
cat hezarfen-musteri-*.part-* > hezarfen-musteri-<tarih>-<kod>.tar.gz
sha256sum -c hezarfen-musteri-<tarih>-<kod>.tar.gz.sha256
tar -xzf hezarfen-musteri-<tarih>-<kod>.tar.gz
cd hezarfen-musteri-<tarih>-<kod> && sh demo-kur.sh 8080
```

**Kaldırma:**

```sh
curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kaldir.sh | sh -s -- [--imaj] [--veri-sil] [--kimlik-koru]
```

| Seçenek | Ne yapar |
| --- | --- |
| (seçeneksiz) | Uygulamayı kaldırır; veriler ve imaj saklanır. |
| `--imaj` | Uygulama imajını da siler. |
| `--veri-sil` | **Projeleri, kullanıcıları ve lisansı kalıcı olarak siler.** Önce yedek alın. |
| `--kimlik-koru` | Bilgisayar kimliği dosyasını saklar; yeniden kurulumda aynı lisans geçerli kalır. |

Hata mesajlarının anlamı ve çözümü için [docs/KURULUM.md](docs/KURULUM.md) dosyasına bakın.
</details>

## Lisans: neyi ücretsiz kullanabilirim, ne zaman lisans gerekir?

**1. Ücretsiz kullanın, lisans gerekmez.**
Programı kurduğunuz anda kullanmaya başlarsınız. Proje oluşturabilir, denetimi tasarlayabilir, örnek videolarla ya da kendi kaydettiğiniz videolarla deneyebilirsiniz. Süre sınırı yoktur. Kapalı olan tek şey, sonucu PLC'ye yazan canlı üretim ekranıdır (NÖBET).

**2. Kendi hattınızda 30 gün ücretsiz deneyin: deneme lisansı.**
Kamerayı ve PLC'yi bağlayıp gerçek üretimde denemek isterseniz bizden deneme lisansı isteyin. 30 gün boyunca canlı üretim dahil her şey açılır. Deneme lisansı her bilgisayara yalnız bir kez verilir.

**3. Üretimde sürekli kullanın: ticari lisans.**
Satın alınan lisans, programın kurulu olduğu tek bir bilgisayarda (istasyonda) canlı üretimi açar. Birden fazla istasyon için her bilgisayara ayrı lisans gerekir. Fiyat ve koşullar satış sözleşmesinde belirlenir.

**Lisans nasıl istenir?**
1. Uygulamada **Yönetim → Lisans → Lisans isteğini indir** düğmesine basın. Küçük bir dosya iner. Bu dosya yalnız bilgisayarınızı tanıtır; parola, proje ya da görüntü içermez.
2. Dosyayı destek@colban.com.tr adresine gönderin. Deneme mi, satın alma mı istediğinizi yazın.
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
bash scripts/yayinla.sh hezarfen-musteri-<tarih>-<kod>.tar.gz v1.0.0-<kod>
```

Betik paketi doğrular, parçalara ayırır, `PARTS.sha256` ve `SURUM` dosyalarını yazar ve `gh release create ...` komutunu yazdırır (kendisi çalıştırmaz).
</details>
