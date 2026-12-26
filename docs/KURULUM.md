# HEZARFEN — Ayrıntılı Kurulum Rehberi

> Resimli PDF hâli: [HEZARFEN Kurulum ve İlk Kullanım Kılavuzu](HEZARFEN-Kurulum-Kilavuzu.pdf) (1.1.2).

> **1.0.0 kullanıyorsanız:** 1.1.0'da lisanssız kullanım koşulu değişti. Yükseltmeden önce [9. bölümü](#9-yeni-sürüme-geçme) okuyun.

Bu rehber, HEZARFEN görüntü denetim yazılımını sıfırdan bir bilgisayara kuracak teknik kişi içindir.
Adımları sırayla uygulayın. Kod kutularındaki komutları olduğu gibi kopyalayıp yapıştırın ve Enter'a basın.

- [1. Gereksinimler](#1-gereksinimler)
- [2. Ubuntu'yu hazırlama (Windows 11)](#2-ubuntuyu-hazırlama-windows-11)
- [3. Docker'ı kurma](#3-dockerı-kurma)
- [4. HEZARFEN'i kurma](#4-hezarfeni-kurma)
- [5. Uygulamayı ilk açma ve yönetici hesabı](#5-uygulamayı-ilk-açma-ve-yönetici-hesabı)
- [6. Örnek videoyla ilk deneme](#6-örnek-videoyla-ilk-deneme)
- [7. Lisans](#7-lisans)
- [8. Günlük kullanım](#8-günlük-kullanım)
- [9. Yeni sürüme geçme](#9-yeni-sürüme-geçme)
- [10. Kaldırma](#10-kaldırma)
- [11. Sorun giderme](#11-sorun-giderme)
- [12. Sık sorulan sorular](#12-sık-sorulan-sorular)

## 1. Gereksinimler

| Gereksinim | Açıklama |
|---|---|
| İşletim sistemi | Windows 11 (64 bit) + WSL2 içinde Ubuntu 24.04, **ya da** doğrudan Ubuntu 24.04 |
| İşlemci ve bellek | 64 bit x86 işlemci; en az 16 GB bellek önerilir |
| Boş disk | En az **45 GB** (1.1.2: indirilen paket yaklaşık 8,66 GB, 5 parça; kurulu uygulama imajı yaklaşık 23 GB). Yükseltmede indirme için yine en az 40 GB, veri yedeği için ayrıca verinizin boyutu kadar yer ve yaklaşık 1 GB gerekir. |
| Ekran kartı | Gerekmez. Çalışan bir NVIDIA kartı varsa kurulum onu bağlar ([ayrıntı](#kamera-ve-ekran-kartı)) |
| Yetki | Bilgisayarda yönetici hakları (Ubuntu'da `sudo`) |
| İnternet | Kurulum sırasında (Ubuntu, Docker ve paket indirmesi) ve 30 günlük deneme boyunca. Denemede bilgisayar ilk açılışta ve sonra günde en az bir kez `lisans.colban.com.tr` adresine HTTPS (TCP 443) ile ulaşmalıdır; güvenlik duvarında bu çıkışa izin verin. Geçerli ticari lisans yüklü bilgisayar internet istemez. |
| Süre | Toplam 45–90 dakika; çoğu indirme beklemesidir |
| Kamera / PLC | İlk kurulum ve deneme için gerekmez; örnek videolar pakette gelir. Bu paketle video dosyası, ağ kamerası (RTSP) ve USB kamera kullanılır. Basler kamera için sürücüyü [siz hazırlarsınız](#basler-kamerayı-hazırlama); Hikrobot kullanılamaz. Desteklenen kameralar: [README → Hangi kameralar bağlanabilir?](../README.md#hangi-kameralar-bağlanabilir) |

> **İnternetsiz bilgisayar:** Deneme internetsiz açılmaz: ilk onay alınmadan uygulama **Lisans gerekli** ekranında kalır. Bu ekranda yönetici hesabını oluşturup lisans isteyebilir ve gelen lisansı yükleyebilirsiniz ([5. bölüm](#5-uygulamayı-ilk-açma-ve-yönetici-hesabı)). Paketi internete bağlı başka bir bilgisayarda indirip USB bellekle taşıyabilirsiniz (bkz. [4.3](#43-usb-bellekle-internetsiz-kurulum)). Parçaları birleştirmeden kopyalayın; birleşmiş paketi taşıyacaksanız USB bellek **exFAT** veya **NTFS** biçimli olmalıdır (FAT32 4 GB'tan büyük dosyayı almaz).

## 2. Ubuntu'yu hazırlama (Windows 11)

Bilgisayarda doğrudan Ubuntu kuruluysa bu bölümü atlayın.

1. Başlat menüsüne **PowerShell** yazın, sağ tıklayıp **Yönetici olarak çalıştır**'ı seçin.
2. Şu komutu çalıştırın:
   ```powershell
   wsl --install -d Ubuntu-24.04
   ```
3. Bitince bilgisayarı **yeniden başlatın**.
4. Açılışta Ubuntu penceresi gelir (gelmezse Başlat menüsünden **Ubuntu 24.04**'ü açın). Bir kullanıcı adı (küçük harf, boşluksuz) ve parola belirleyin. Bu parolayı not edin; `sudo` komutları bunu sorar. Parola yazılırken ekranda görünmez, bu normaldir.

Bundan sonraki bütün komutlar **Ubuntu penceresine** yazılır. Yapıştırmak için sağ tık veya `Ctrl+Shift+V` kullanın.

> “Sanallaştırma kapalı” (Virtualization) hatası görürseniz BIOS/UEFI ayarlarından **Intel VT-x** ya da **AMD-V / SVM** seçeneğini açıp 2. adımı tekrarlayın.

## 3. Docker'ı kurma

Docker, HEZARFEN'i hazır paket hâlinde çalıştıran programdır. Ubuntu penceresinde:

```sh
sudo apt update
sudo apt install -y docker.io curl openssl python3
sudo systemctl enable --now docker
sudo usermod -aG docker $USER
```

Ubuntu penceresini **kapatıp yeniden açın**, sonra denetleyin:

```sh
docker version
```

Çıktıda hem **Client** hem **Server** bölümü görünmelidir. `permission denied` görürseniz pencereyi kapatıp açmamışsınızdır.

## 4. HEZARFEN'i kurma

Üç yoldan birini seçin. Üçü de aynı sonucu verir.

### 4.1 Tek komutla kurulum (önerilen)

```sh
curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kur.sh | sh
```

Betik sırasıyla şunları yapar:

1. Bilgisayarı denetler: Linux/WSL2, çalışan Docker, Python 3, `curl`, `sha256sum`, `tar` ve indirme için en az 40 GB boş disk.
2. Son sürümün parçalarını indirir. Bağlantı koparsa komutu yeniden çalıştırın; **kaldığı yerden devam eder**.
3. Her parçanın ve birleşen paketin sağlamasını (SHA-256) denetler. Tek bir bayt bile bozuksa kurmaz. İşi biten parçaları ve arşivi kendisi siler.
4. Paketi `~/hezarfen` klasörüne açar, imzasını ve dosya özetlerini doğrular, sonra kurulumu başlatır. İmzası ya da özeti tutmayan paketten hiçbir şey çalıştırmaz. İmzadan önce yayımlanan 1.0.0 paketini yalnız yayımlanan içerikle aynıysa kabul eder.

Bu denetimin gücü `kur.sh` dosyasının doğruluğuna bağlıdır: betiği yalnız yukarıdaki adresten alın. Betiğin kendisi değiştirilmişse imza denetimi koruma sağlamaz. Betik “yayıncısı ayrıca doğrulanmadı” yazarsa denetim yalnız bozulmuş ya da imzasız paketi yakalar.

Bilgisayarda HEZARFEN zaten kuruluysa bu komut yükseltme yapmaz: **kurulu sürümü yeniden başlatır** (uygulama kısa süre kapanır) ve yeni sürüm varsa haber verir. Yükseltmek için [9. bölüme](#9-yeni-sürüme-geçme) bakın.

Seçenekler (komutu indirip çalıştırarak):

```sh
curl -fsSLO https://raw.githubusercontent.com/colban/hezarfen/main/kur.sh
sh kur.sh --port 8090 --klasor ~/hezarfen --surum v1.1.2-443114cc
```

| Seçenek | Anlamı | Varsayılan |
|---|---|---|
| `--port` | Uygulamanın açılacağı kapı (port) numarası | kurulu port; ilk kurulumda 8080 |
| `--klasor` | Paketin açılacağı klasör | `~/hezarfen` |
| `--surum` | Belirli bir sürüm etiketi ([Sürümler](https://github.com/colban/hezarfen/releases) sayfasındaki ad) | son sürüm |
| `--guncelle` | Kurulu uygulamayı yeni sürüme yükseltir; önce [9. bölümü](#9-yeni-sürüme-geçme) okuyun | kapalı |

### 4.2 Sürümler sayfasından elle kurulum

1. Bu deponun **Releases (Sürümler)** sayfasını açın ve kurmak istediğiniz sürümün tüm dosyalarını indirin: 1.1.2 için `hezarfen-musteri-2026-12-26-443114cc.tar.gz.part-aa` … `.part-ae` (5 parça, toplam yaklaşık 8,66 GB), `hezarfen-musteri-2026-12-26-443114cc.tar.gz.sha256`, `PARTS.sha256` ve `SURUM`.
2. Dosyaları Ubuntu'da tek bir klasöre koyun (önerilen: `~/hezarfen`; ileride yükseltme ve kaldırma komutları bu klasöre bakar) ve doğrulayın:
   ```sh
   sha256sum -c PARTS.sha256
   cat hezarfen-musteri-*.tar.gz.part-* > "$(ls hezarfen-musteri-*.tar.gz.part-aa | sed 's/.part-aa$//')"
   sha256sum -c hezarfen-musteri-*.tar.gz.sha256
   ```
   Her satırın sonunda **OK** görünmelidir.
3. Paketi açıp kurun:
   ```sh
   tar -xzf hezarfen-musteri-*.tar.gz
   cd hezarfen-musteri-*/
   sh demo-kur.sh 8080
   ```

### 4.3 USB bellekle internetsiz kurulum

İnternete bağlı bir bilgisayarda 4.2'deki dosyaları indirin, USB belleğe kopyalayın. Kurulacak bilgisayarda Windows'taki `E:` sürücüsü Ubuntu'da `/mnt/e` olarak görünür:

```sh
mkdir -p ~/hezarfen && cd ~/hezarfen
cp /mnt/e/hezarfen-musteri-* /mnt/e/PARTS.sha256 /mnt/e/SURUM .
```

Sonra 4.2'nin 2. ve 3. adımlarını uygulayın. (Ubuntu ve Docker kurulumu için yine bir kez internet gerekir.)

### Kurulum sırasında ne olur?

- Kurulum önce paketin ÇOLBAN imzasını doğrular ve uygulama imajını Docker'a yükler.
- Sonra **bu bilgisayarın kimliğini** okur; lisans bu kimliğe bağlanır. Bu kendiliğinden yapılır; Ubuntu parolanız sorulmaz.
- Kimlik dosyası (`host-identity.json`) paket klasöründe (`~/hezarfen/hezarfen-musteri-<tarih>-<kod>`) saklanır. **Silmeyin**; uygulama açılırken bu dosyayı okur.
- Takılı USB kamerayı ve çalışan NVIDIA ekran kartını arar. Bulamadığı donanım kurulumu durdurmaz; her biri için `BİLGİ:` ile başlayan bir satır yazar.
- Kurulum 2–4 dakika sürer. Son satır şöyle olmalıdır:
  ```
  Hazır: tarayıcıda http://127.0.0.1:8080 adresini açın.
  ```
- `HATA:` ile başlayan bir satır görürseniz, satır ne yapılacağını söyler. Onu uygulayıp komutu yeniden çalıştırın.

Elle kurduysanız (4.2 ya da 4.3) kurulum bittikten sonra yer açmak için `.part-…` ve `.tar.gz` dosyalarını silebilirsiniz. Tek komutla kurulumda betik bunları kendisi siler.

Uygulama yalnız bu bilgisayardan açılır. Aynı yerel ağdaki başka bilgisayarlardan da açılması gerekiyorsa paket klasöründe `sh demo-kur.sh --ag 8080` çalıştırın. İlk yönetici hesabı yine yalnız uygulamanın kurulu olduğu bilgisayarda oluşturulur.

### Kamera ve ekran kartı

Kamera takar ya da çıkarırsanız veya ekran kartı sürücüsü kurarsanız [4.1'deki](#41-tek-komutla-kurulum-önerilen) kurulum komutunu yeniden çalıştırın. Komut kurulu sürümü yeniden başlatır ve donanımı yeniden arar.

| Donanım | Bu kurulumda |
|---|---|
| Ağ kamerası (RTSP) | Kurulumda bir işlem gerekmez; kamerayı uygulamadan eklersiniz. |
| USB kamera (UVC) | Kamerayı kurulumdan önce takın. Betik, Ubuntu'nun gördüğü kameraları bağlar; `ls /dev/video*` ile bakabilirsiniz. Windows + WSL2'de Windows'a takılan kamera Ubuntu'da kendiliğinden görünmez. Kamera takılı değilken bilgisayar yeniden başlarsa uygulama açılmayabilir; kurulum komutunu yeniden çalıştırın. |
| NVIDIA ekran kartı | NVIDIA sürücüsü ve NVIDIA Container Toolkit çalışıyorsa bağlanır. Yoksa uygulama işlemciyle çalışır. |
| Basler kamera | Sürücü pakette yoktur; [Basler kamerayı hazırlama](#basler-kamerayı-hazırlama) adımlarını bir kez uygulayın. Hazırsa betik `BİLGİ: Basler pylon bağlandı.` yazar. Hazır değilse kurulum Basler olmadan sürer. |
| Hikrobot kamera | Kullanılamaz; sürücüsü pakette yoktur ve betik onu bağlamaz. |

> **Üretim (NÖBET) yalnız Basler GigE kamerayla çalışır** ve ticari lisans ister. Basler sürücüsü benzetim kamerasıyla denendi; gerçek kamerayla donanım kabul testi henüz yapılmadı. Üretim hattında kullanmadan önce destek@colban.com.tr adresine yazın ve ÇOLBAN ile kabul testi yapın.

### Basler kamerayı hazırlama

Basler dosyaları Basler'in lisans koşullarına bağlıdır; bu yüzden pakette yoktur ve betik onları indirmez. Bu adımları kurulumdan sonra bir kez uygulayın. Yaklaşık 7 GB boş yer gerekir.

1. Şu iki dosyayı indirin. Yalnız bu sürümler kabul edilir. Arşivi açmayın.
   - `pylon_linux-x86_64_26092.tar.gz` (pylon 26.09.2, Linux x86 64 bit, yaklaşık 1,4 GB): [baslerweb.com](https://www.baslerweb.com) sitesindeki yazılım indirme bölümünden. Dosya adında `x86_64` yazmalıdır; `aarch64` dosyası bu bilgisayarlar için değildir.
   - `pypylon-26.9-cp39-abi3-manylinux_2_31_x86_64.whl` (yaklaşık 88 MB): Basler'in [pypylon 26.9 sayfasından](https://pypi.org/project/pypylon/26.9/#files).
2. Basler'in lisans koşullarını okuyun. Metin arşivin içinde `Licenses/License.txt` dosyasındadır:

   ```bash
   tar -xOzf ~/pylon_linux-x86_64_26092.tar.gz Licenses/License.txt | less
   ```

3. Koşulları kabul ediyorsanız paket klasöründe şu komutu çalıştırın. `--accept-vendor-terms` koşulları kabul ettiğinizi bildirir; bu seçenek olmadan hazırlık yapılmaz. Dosyalar başka yerdeyse yolları değiştirin (Windows'un İndirilenler klasörü Ubuntu'da `/mnt/c/Users/KULLANICI/Downloads` olarak görünür).

   ```bash
   cd ~/hezarfen/hezarfen-musteri-*/
   sudo python3 -I -B installer/pylon.py --stage \
     --archive ~/pylon_linux-x86_64_26092.tar.gz \
     --wheel ~/pypylon-26.9-cp39-abi3-manylinux_2_31_x86_64.whl \
     --accept-vendor-terms
   ```

   Komut iki dosyanın özetini doğrular ve sürücüyü `/opt/pylon` klasörüne hazırlar. Yavaş diskte uzun sürebilir; bitmesini bekleyin. Sonunda `Pylon hazırlığı doğrulandı; ...` yazar.
4. [4.1'deki](#41-tek-komutla-kurulum-önerilen) kurulum komutunu yeniden çalıştırın. `BİLGİ: Basler pylon bağlandı.` satırını görmelisiniz.
5. Uygulamada **Ayarlar → Kameralar → Kameraları bul** ile kamerayı seçin.

Windows + WSL2'de GigE kamera bağlantısı denenmedi; Basler kamera için Ubuntu 24.04 kurulu bir bilgisayar kullanın.

## 5. Uygulamayı ilk açma ve yönetici hesabı

İlk açılışta bilgisayar internete bağlı olmalıdır. **Lisans gerekli** ekranı gelirse `lisans.colban.com.tr` adresine HTTPS (TCP 443) erişimini kontrol edin ve **Durumu yenile**'ye basın; uygulama onayı birkaç dakikada bir kendisi de yeniden ister.

Bilgisayar internete çıkamayacaksa **Lisans gerekli** ekranında ilk yönetici hesabını oluşturup giriş yapın, **Lisans isteğini indir** ile aldığınız dosyayı başka bir bilgisayardan destek@colban.com.tr adresine gönderin ve gelen lisansı **Lisans yükle** ile yükleyin. Bu adımlar kurulu bilgisayarda internet istemez.

1. Tarayıcıda (Chrome veya Edge) **http://127.0.0.1:8080** adresini açın.
2. Tema seçimi gelirse birini seçip **Bu temayla başla**'ya basın.
3. İlk açılışta **yönetici hesabı** oluşturulur: kullanıcı adı ve 12–128 karakterlik bir parola yazın. Varsayılan parola yoktur.
4. **Giriş yap** ile oturum açın.

Yönetici parolasını güvenli bir yerde saklayın. Geliştirici ve operatör hesapları sonradan **Yönetim** ekranından eklenir.

## 6. Örnek videoyla ilk deneme

1. **Projeler** ekranında **Şablondan oluştur**'a basın.
2. Bir şablon kartı seçin, proje adı yazın ve **Oluştur**'a basın. Her şablon kendi örnek videosuyla gelir.
3. Tasarım ekranında **Denemeyi başlat**'a basın. Önizlemede görüntü, altında **OK** ya da **NG** sonucu görünür.
4. Bitince **Denemeyi durdur**'a basın.

Deneme sırasında makineye veya PLC'ye hiçbir sinyal gönderilmez.

## 7. Lisans

Lisans dosyası yüklenmemiş kurulum **30 günlük denemeyle** çalışır. Kalan gün üst çubukta görünür. Deneme günde en az bir kez internetten onay alır; süre dolunca ya da onay alınamayınca uygulamanın tamamı kapanır ve **Lisans gerekli** ekranı açılır. Yeniden kurmak süreyi uzatmaz. Denemede canlı üretim (**NÖBET**) başlatılamaz, PLC'ye yazılmaz ve rapor hazırlanamaz; bunun için ticari lisans gerekir. Üretim için ayrıca [hazırlanmış bir Basler kamera](#basler-kamerayı-hazırlama) gerekir. Ayrıntılar: [LISANS.md](LISANS.md).

1. Yönetici hesabıyla **Yönetim → Lisans** bölümünü açın. Uygulama kapandıysa **Lisans gerekli** ekranında yönetici hesabıyla giriş yapın; aynı düğmeler oradadır.
2. **Lisans isteğini indir**'e basın. İnen `hezarfen-lisans-istegi-….json` dosyası yalnız bu bilgisayarı tanıtır; parola veya proje bilgisi içermez. (İnmezse **Parmak izini kopyala** ile kopyalanan metni kullanın.)
3. Dosyayı destek@colban.com.tr adresine gönderin ve istediğiniz paketi (Standart ya da Pro) yazın.
4. Gelen lisans dosyasını aynı bölümdeki **Lisans yükle** alanından yükleyin. **Lisans yüklendi.** bildirimi görünür.

## 8. Günlük kullanım

| İş | Ne yapılır |
|---|---|
| Açma (Windows) | Windows açıldıktan sonra **Ubuntu 24.04** penceresini bir kez açın; uygulama kendiliğinden başlar. Sonra tarayıcıda adresi açın. |
| Açma (doğrudan Ubuntu) | Hiçbir şey; uygulama bilgisayarla birlikte açılır. |
| Çalışıyor mu? | `docker ps` — listede `hezarfen-demo` görünmeli. |
| Elle yeniden başlatma | `docker restart hezarfen-demo` |
| Portu değiştirme | 4.1'deki komutun sonuna `-s -- --port 8090` ekleyin. |
| Günlükleri görme | `docker logs hezarfen-demo 2>&1 \| tail -100` |

Projeler, kullanıcılar ve lisans ayrı bir veri alanında durur. Yeniden başlatmak veya bilgisayarı kapatmak veri silmez.

## 9. Yeni sürüme geçme

**Yükseltmeden önce okuyun (1.0.0 → 1.1.0):**

- **Lisans dosyanız yoksa kullanım koşulunuz değişir.** 1.0.0'da lisanssız Tasarım ve video denemesi süresizdi. 1.1.0'da ilk onayla birlikte 30 günlük deneme başlar, günde en az bir kez internet gerekir ve süre bitince uygulamanın tamamı kapanır. Projeleriniz silinmez, ama açmak için lisans gerekir.
- **Lisans dosyanız varsa** geçerli kaldığı sürece özellik kaybı olmadan çalışır.
- **Üretim durur.** Yükseltme uygulamayı durdurur; planlı bir duruşta yapın.
- **Eski sürüme dönüş desteklenmez.**

Yükseltme komutu:

```sh
curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kur.sh | sh -s -- --guncelle
```

`kur.sh` dosyasını indirdiyseniz `sh kur.sh --guncelle` yazın; eski kopyayı değil, güncel dosyayı kullanın. Uygulamayı başka bir klasöre kurduysanız `--klasor` ile aynı klasörü verin.

Komut sırasıyla şunları yapar:

1. Yeni paketi indirir, açar, imzasını ve dosya özetlerini doğrular. Bu sırada uygulama çalışmaya devam eder. Doğrulanmayan paket verilerinize hiç bağlanmaz; komut hiçbir şeyi değiştirmeden durur.
2. **Verilerinizi denetler.** Yeni sürüm, verilerinizi değiştirmeden okumayı dener. Bu adım birkaç dakika sürebilir ve uygulama hâlâ çalışır. Okunamayan bir kayıt varsa komut “Yeni sürümün okuyamadığı veriler:” başlığıyla listeyi (ör. proje, kullanıcılar, lisans ve dosya yolu) yazar ve **hiçbir şeyi değiştirmeden durur**.
3. Yedek için yer olup olmadığına bakar, sonra uygulamayı durdurur.
4. Verinizi (projeler, kullanıcılar, lisans) `<kurulum klasörü>/yedek/<eski sürüm>_<tarih-saat>/istasyon-verisi.tar.gz` dosyasına yedekler; yanına `.sha256` özetini yazar.
5. Yeni sürümü aynı port ve ağ ayarıyla başlatır.
6. Yeni sürüm açılınca eski paket klasörünü siler. Yedek kalır.

Eski sürümün Docker imajı kendiliğinden silinmez. Yeni sürümün çalıştığını gördükten sonra yer açmak isterseniz `docker images vision/runtime` ile eski etiketi bulup `docker rmi vision/runtime:<eski etiket>` ile silin.

`--guncelle` yazmadan çalıştırılan komut yükseltme yapmaz: kurulu sürümü yeniden başlatır ve yeni sürüm varsa haber verir.

**Okunamayan veri listesi çıkarsa** listedeki projeyi kurulu sürümde açıp yeniden kaydedin, sonra yükseltme komutunu yeniden çalıştırın. Liste sürerse destek@colban.com.tr adresine gönderin.

**Yükseltme yarıda kalırsa** yeni sürüm hiç başlamadıysa betik eski sürümü yeniden başlatır. Yeni sürüm başladıysa eski sürüm açılmaz; aynı yükseltme komutunu yeniden çalıştırın, ilk alınan yedek korunur.

**Sorun olursa** `yedek` klasörünü silmeyin, başka bir yere de kopyalayın ve ekrandaki `HATA:` satırıyla birlikte destek@colban.com.tr adresine yazın. Yedek, parola özetlerini ve lisansınızı içerir; başkasıyla paylaşmayın, istenmeden göndermeyin.

## 10. Kaldırma

```sh
curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kaldir.sh | sh
```

Bu komut uygulamayı ve bilgisayar kimliği dosyasını siler. Projeler, kullanıcılar, lisans ve uygulama imajı **saklanır**. Seçenek vermek için komutun sonuna `-s --` ve seçeneği ekleyin, ör. `... | sh -s -- --imaj`.

| Seçenek | Ne yapar |
|---|---|
| `--klasor DIR` | Başka bir klasöre kurduysanız o klasörü gösterir (varsayılan `~/hezarfen`). |
| `--veri-sil` | **Projeleri, kullanıcıları ve lisansı kalıcı olarak siler.** Geri alınamaz; önce paketteki `docs/06-yedekleme.md` kılavuzuyla yedek alın. |
| `--imaj` | Yer açmak için uygulama imajlarını da siler. |
| `--kimlik-koru` | Bilgisayar kimliği dosyasını silmez. |

Aynı işi paket klasöründe `sh demo-kaldir.sh` da yapar (`--klasor` dışındaki seçeneklerle).

Kurulum klasörü hiçbir seçenekle silinmez. Yer açmak için kendiniz silebilirsiniz; içindeki `yedek` klasöründe yükseltme yedekleriniz durur, gerekiyorsa önce başka bir yere taşıyın.

## 11. Sorun giderme

| Gördüğünüz | Ne yapılır |
|---|---|
| `HATA: Docker bulunamadı.` | [3. bölümü](#3-dockerı-kurma) uygulayın; Ubuntu penceresini kapatıp açın. |
| `permission denied` (docker komutunda) | Pencereyi kapatıp açın. Sürerse `sudo usermod -aG docker $USER` komutunu tekrarlayıp bilgisayarı yeniden başlatın. |
| Sağlama hatası / `FAILED` | İndirmeyi yeniden çalıştırın; bozuk parça yeniden iner. Sürerse ÇOLBAN'a bildirin. |
| `HATA: İmaj yüklenemedi.` | Diskte en az 25 GB boş yer açın ve kurulumu yeniden çalıştırın. |
| `HATA: Uygulama 3 dakikada açılmadı.` | `docker logs hezarfen-demo 2>&1 \| tail -100` çıktısını ÇOLBAN'a gönderin. |
| `HATA: Bilgisayar kimliği …` | Satırdaki adımı uygulayın. Kurulum klasörünü Ubuntu içindeki bir klasörde (ör. `~/hezarfen`) tutun, Windows sürücüsünde (`/mnt/...`) çalıştırmayın. |
| “Bu bilgisayarın kimliği uygulamaya verilmedi; lisans isteği alınamaz.” | [4.1'deki](#41-tek-komutla-kurulum-önerilen) kurulum komutunu yeniden çalıştırın. |
| **Lisans gerekli** ekranı: “Deneme çevrimiçi doğrulanamadı…” | İnternet bağlantısını ve güvenlik duvarında `lisans.colban.com.tr` adresine HTTPS (TCP 443) çıkışını kontrol edin, sonra **Durumu yenile**'ye basın. |
| **Lisans gerekli** ekranı: “30 günlük deneme süresi doldu…” | Aynı ekranda yönetici hesabıyla giriş yapın, lisans isteğini indirip destek@colban.com.tr adresine gönderin ve gelen dosyayı yükleyin ([7. bölüm](#7-lisans)). |
| “Bilgisayar saati geçersiz. Tarih ve saati düzeltip yeniden deneyin.” | Bilgisayarın tarih ve saatini düzeltin, sonra **Durumu yenile**'ye basın. |
| Tarayıcıda sayfa açılmıyor | `docker ps` ile `hezarfen-demo`'yu arayın. Yoksa [4.1'deki](#41-tek-komutla-kurulum-önerilen) kurulum komutunu yeniden çalıştırın; kurulu sürümü başlatır. |
| Port dolu | Kurulum komutunu başka bir numarayla çalıştırın: `... \| sh -s -- --port 8090`, sonra `http://127.0.0.1:8090`. |

### Kurulum ve kaldırma betiği mesajları

| Mesaj | Ne yapılır |
| --- | --- |
| `HATA: Docker bulunamadı. Docker Engine (Ubuntu) veya Docker Desktop + WSL2 (Windows) kurun.` | Docker'ı kurun; Windows'ta WSL2 içindeki Ubuntu'ya kurun. |
| Docker Desktop kullanılıyor; uygulama Windows tarayıcısında `http://127.0.0.1:8080` adresinden açılmıyor | Docker Desktop'ta Ayarlar → Kaynaklar → Ağ altında "Enable host networking" seçeneğini açıp Docker Desktop'ı yeniden başlatın. Windows 11 + Docker Desktop 4.x (WSL2) bu ayarla çalışır. |
| `HATA: Python 3 bulunamadı. Ubuntu ortamında python3 paketini kurup betiği yeniden çalıştırın.` | `sudo apt install python3` sonrası kurulumu yeniden çalıştırın. |
| `HATA: WSL1 algılandı, WSL2 gerekli. ...` | PowerShell'de `wsl -l -v` ile Ubuntu'nun adını öğrenin, `wsl --set-version <ad> 2` (ör. `Ubuntu-24.04`) çalıştırın, sonra kurulumu yeniden deneyin. |
| `HATA: Yetersiz disk alanı: ...` | Yer açın. İlk kurulumda `--klasor` ile başka diskteki bir klasörü de seçebilirsiniz. |
| `HATA: Parça indirilemedi: ...` / `HATA: İndirilen parça bozuk: ...` | İnternet bağlantısını kontrol edip aynı komutu yeniden çalıştırın; indirme kaldığı yerden sürer. |
| `HATA: Birleştirilen paket doğrulanamadı: ...` | Aynı komutu yeniden çalıştırın; bozuk dosyalar silinmiştir, paket baştan iner. |
| `Yeni sürümün okuyamadığı veriler:` … `HATA: Yükseltme başlatılmadı; ...` | Hiçbir şey değişmedi. Listedeki projeyi kurulu sürümde açıp yeniden kaydedin ya da listeyi destek@colban.com.tr adresine gönderin ([9. bölüm](#9-yeni-sürüme-geçme)). |
| `HATA: Yedek için yer yok: ...` | Satırda yazan kadar yer açıp yükseltme komutunu yeniden çalıştırın. Kurulu sürüm değişmedi. |
| `HATA: Yarıda kalmış bir yükseltme var ...` | Satırda yazan yükseltme komutunu çalıştırın. |
| `HATA: Bu bilgisayarda Hezarfen zaten kurulu ama kurulum klasörü burada değil ...` | Uygulamayı kurduğunuz klasörü `--klasor` ile gösterin. |
| `HATA: ... içinde birden fazla sürüm klasörü var ...` | Kullanmadığınız `hezarfen-musteri-...` klasörünü başka bir yere taşıyın; `yedek` klasörüne dokunmayın. |
| `BİLGİ: USB kamera bulunamadı; ...` | Kamera kullanmayacaksanız bir şey yapmayın. Kullanacaksanız kamerayı takın, `ls /dev/video*` ile Ubuntu'da göründüğünü kontrol edin ve komutu yeniden çalıştırın. |
| `UYARI: Uygulamanın /dev/video... kamerasını açma yetkisi yok. ...` | Satırdaki `sudo` komutlarını, ardından kurulum komutunu çalıştırın. |
| `BİLGİ: Basler kamera kullanılamıyor; ...` | Basler kullanmayacaksanız bir şey yapmayın; kurulum sürer. Kullanacaksanız [Basler kamerayı hazırlama](#basler-kamerayı-hazırlama) adımlarını uygulayın. |
| `Pylon arşivi: SHA-256 değeri ... uyuşmuyor` ya da `pypylon wheel dosyası: SHA-256 değeri ... uyuşmuyor` | İndirilen dosya eksik ya da başka bir sürüm. Dosya adını [adımlardakiyle](#basler-kamerayı-hazırlama) karşılaştırıp dosyayı yeniden indirin. |
| `HATA: OpenSSL bulunamadı; ...` | `sudo apt install openssl` sonrası kurulumu yeniden çalıştırın. |
| `HATA: Paket imzası doğrulanamadı (...). ...` | Kurulu uygulama ve verileriniz değişmedi. Aynı komutu yeniden çalıştırın; paket baştan iner. Sürerse satırı destek@colban.com.tr adresine gönderin. |
| `HATA: Paket imzası doğrulanamadı; ...` / `HATA: Bu paket imzalanmadan hazırlanmış; ...` | Paketi yalnız bu deponun Sürümler sayfasından yeniden indirin. Sürerse destek@colban.com.tr adresine yazın. |
| `HATA: Arşiv bozuk. Arşivi yeniden kopyalayıp tekrar açın.` | Paketi yeniden indirin/kopyalayın, `sha256sum -c` ile doğrulayın. |
| `HATA: İmaj yüklenemedi. Docker disk alanını kontrol edin.` | Docker diskinde yer açın, kurulum komutunu yeniden çalıştırın. |
| `HATA: Bilgisayar kimliği oluşturulamadı. ...` | Ubuntu'da Docker'ın çalıştığını, WSL2'de `powershell.exe` erişimini kontrol edip kurulumu yeniden çalıştırın. |
| `HATA: Uygulama 3 dakikada açılmadı. docker logs ... çıktısını COLBAN yazılım ekibine gönderin.` | `docker logs hezarfen-demo` çıktısını destek ekibine gönderin. |
| `HATA: Veri birimi silinemedi (...)` | Kapsayıcının durduğundan emin olun (`docker ps`), kaldırma komutunu `--veri-sil` ile yeniden çalıştırın. |
| `HATA: Bilgisayar kimliği dosyası silinemedi. ...` | Dosyayı paket klasöründe `sudo rm -f host-identity.json` ile silip kaldırma betiğini yeniden çalıştırın. |

## 12. Sık sorulan sorular

**Uygulama internete veri gönderiyor mu?** Yalnız 30 günlük denemede ve yalnız onay için. `lisans.colban.com.tr` adresine bilgisayar kimliğinin geri çevrilemeyen özeti, tek kullanımlık rastgele bir sayı, ürün adı ve sürüm numarası gider. Proje, görüntü, kullanıcı adı ve parola gönderilmez. Geçerli ticari lisansla bu bağlantı kurulmaz. Lisans isteği dosyası yalnız sizin elinizle gönderilir.

**Yeniden kurarsam deneme baştan başlar mı?** Hayır. Süre bilgisayara bağlıdır.

**Deneme bitince projelerim silinir mi?** Hayır. Uygulama kapanır, verileriniz bilgisayarınızda kalır; lisans yükleyince açılır.

**Kaynak kodu pakette var mı?** Hayır. HEZARFEN derlenmiş olarak dağıtılır; kaynak kodu teslim edilmez. Açık kaynak bileşenlerin bildirimleri ve kaynak teklifi için [LISANS.md](LISANS.md)'ye bakın.

**Bilgisayarı değiştirirsem ne olur?** Lisans bilgisayara bağlıdır. Makine kimliği, anakart, sistem diski ve ana ağ kartından iki ya da daha fazlası değişirse yeni lisans gerekir ([ayrıntı](LISANS.md#3-lisans-bilgisayara-bağlıdır)). Windows'ta Ubuntu'yu yeniden kurmak lisansı bozmaz.

**Birden fazla istasyon kurabilir miyim?** Evet; her bilgisayara ayrı kurulum ve ayrı lisans gerekir.

## İletişim

- Web: [www.colban.com.tr](https://www.colban.com.tr)
- Destek: [destek@colban.com.tr](mailto:destek@colban.com.tr)
