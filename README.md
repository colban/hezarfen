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

Tasarım ekranında 40'a yakın görüntü işleme aracı vardır: eşik, morfoloji, kontur, renk aralığı, kenar kumpası, QR okuma, ONNX/TensorRT çıkarımı ve diğerleri.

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

✅ = destekleniyor, — = bu sürümde yok.

**Kamera bulma:** Uygulamada **Ayarlar → Kameralar → Kameraları bul** düğmesi aynı ağdaki GigE kameraları (Basler, Hikrobot) ve bilgisayara takılı USB kameraları listeler. Listede olmayan USB kamerayı aygıt yoluyla, IP kamerayı RTSP adresiyle elle eklersiniz.

**Hazırlanıyor:** Optris termal kameralar ve Hikvision kameraların kendi arayüzü (ISAPI) için geliştirme sürüyor. Sahaya hazır olunca bu tabloya eklenecek.

Kameranızın uygun olup olmadığını bilmiyorsanız modelini [destek@colban.com.tr](mailto:destek@colban.com.tr) adresine yazın.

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
