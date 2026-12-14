# HEZARFEN — Ayrıntılı Kurulum Rehberi

> Resimli PDF hâli: [HEZARFEN Kurulum ve İlk Kullanım Kılavuzu](HEZARFEN-Kurulum-Kilavuzu.pdf)

Bu rehber, HEZARFEN görüntü denetim yazılımını sıfırdan bir bilgisayara kuracak teknik kişi içindir.
Adımları sırayla uygulayın. Kod kutularındaki komutları olduğu gibi kopyalayıp yapıştırın ve Enter'a basın.

- [1. Gereksinimler](#1-gereksinimler)
- [2. Ubuntu'yu hazırlama (Windows 11)](#2-ubuntuyu-hazırlama-windows-11)
- [3. Docker'ı kurma](#3-dockerı-kurma)
- [4. HEZARFEN'i kurma](#4-hezarfeni-kurma)
- [5. İlk açılış ve yönetici hesabı](#5-ilk-açılış-ve-yönetici-hesabı)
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
| İşletim sistemi | Windows 11 (64 bit) + WSL2 içinde Ubuntu 24.04, **ya da** doğrudan Ubuntu 22.04 / 24.04 |
| İşlemci ve bellek | 64 bit x86 işlemci; en az 16 GB bellek önerilir |
| Boş disk | En az **45 GB** (indirilen paket ~8,7 GB; açılıp yüklenince ~31 GB daha) |
| Yetki | Bilgisayarda yönetici hakları (Ubuntu'da `sudo`) |
| İnternet | Yalnız kurulum sırasında (Ubuntu, Docker ve paket indirmesi). Uygulama çalışırken internet istemez, ÇOLBAN'a veya başka bir sunucuya bağlanmaz. |
| Süre | Toplam 45–90 dakika; çoğu indirme beklemesidir |
| Kamera / PLC | İlk kurulum ve deneme için gerekmez; örnek videolar pakette gelir. Desteklenen kameralar: [README → Hangi kameralar bağlanabilir?](../README.md#hangi-kameralar-bağlanabilir) |

> **İnternetsiz bilgisayar:** Paketi internete bağlı başka bir bilgisayarda indirip USB bellekle taşıyabilirsiniz (bkz. [4.3](#43-usb-bellekle-internetsiz-kurulum)). USB bellek **exFAT** veya **NTFS** biçimli olmalıdır; FAT32 4 GB'tan büyük dosyayı almaz.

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
sudo apt install -y docker.io curl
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

1. Bilgisayarı denetler: Linux/WSL2, çalışan Docker, `curl`, `sha256sum` ve en az 40 GB boş disk.
2. Son sürümün parçalarını indirir. Bağlantı koparsa komutu yeniden çalıştırın; **kaldığı yerden devam eder**.
3. Her parçanın ve birleşen paketin sağlamasını (SHA-256) denetler. Tek bir bayt bile bozuksa kurmaz.
4. Paketi `~/hezarfen` klasörüne açar ve kurulumu başlatır.

Seçenekler (komutu indirip çalıştırarak):

```sh
curl -fsSLO https://raw.githubusercontent.com/colban/hezarfen/main/kur.sh
sh kur.sh --port 8090 --klasor ~/hezarfen --surum v1.0.0-xxxxxxxx
```

| Seçenek | Anlamı | Varsayılan |
|---|---|---|
| `--port` | Uygulamanın açılacağı kapı numarası | 8080 |
| `--klasor` | Paketin açılacağı klasör | `~/hezarfen` |
| `--surum` | Belirli bir sürüm etiketi ([Sürümler](../../releases) sayfasındaki ad) | son sürüm |

### 4.2 Sürümler sayfasından elle kurulum

1. Bu deponun **Releases (Sürümler)** sayfasını açın ve kurmak istediğiniz sürümün tüm dosyalarını indirin: `…tar.gz.part-aa`, `-ab`, … , `PARTS.sha256`, `….tar.gz.sha256`.
2. Dosyaları Ubuntu'da tek bir klasöre koyun ve doğrulayın:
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
cp /mnt/e/hezarfen-musteri-* /mnt/e/PARTS.sha256 .
```

Sonra 4.2'nin 2. ve 3. adımlarını uygulayın. (Ubuntu ve Docker kurulumu için yine bir kez internet gerekir.)

### Kurulum sırasında ne olur?

- Kurulum önce **bu bilgisayarın kimliğini** okur; lisans bu kimliğe bağlanır. Windows'ta bu kendiliğinden yapılır. Doğrudan Ubuntu kurulu bilgisayarda “Bilgisayar kimliği okunuyor; parolanız istenebilir.” yazar ve Ubuntu parolanızı sorar.
- Kimlik dosyası (`host-identity.json`) kurulum klasöründe saklanır. **Silmeyin**; yeniden kurulumda aynı lisans geçerli kalır.
- Kurulum 2–4 dakika sürer. Son satır şöyle olmalıdır:
  ```
  Hazır: tarayıcıda http://127.0.0.1:8080 adresini açın.
  ```
- `HATA:` ile başlayan bir satır görürseniz, satır ne yapılacağını söyler. Onu uygulayıp komutu yeniden çalıştırın.

Kurulum bittikten sonra yer açmak için indirilen `.tar.gz` dosyasını silebilirsiniz.

## 5. İlk açılış ve yönetici hesabı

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

Lisanssız kullanımda Tasarım ve video denemesi **süresiz ve ücretsiz** çalışır. Canlı üretim (**NÖBET**: kamera + PLC ile denetim) lisans ister. Ayrıntılar: [LISANS.md](LISANS.md).

1. Yönetici hesabıyla **Yönetim → Lisans** bölümünü açın.
2. **Lisans isteğini indir**'e basın. İnen `hezarfen-lisans-istegi-….json` dosyası yalnız bu bilgisayarı tanıtır; parola veya proje bilgisi içermez. (İnmezse **Parmak izini kopyala** ile kopyalanan metni kullanın.)
3. Dosyayı ÇOLBAN'a gönderin (30 günlük deneme ya da satın alınan lisans için).
4. Gelen lisans dosyasını aynı bölümdeki **Lisans yükle** alanından yükleyin. **Lisans yüklendi.** bildirimi görünür.

## 8. Günlük kullanım

| İş | Ne yapılır |
|---|---|
| Açma (Windows) | Windows açıldıktan sonra **Ubuntu 24.04** penceresini bir kez açın; uygulama kendiliğinden başlar. Sonra tarayıcıda adresi açın. |
| Açma (doğrudan Ubuntu) | Hiçbir şey; uygulama bilgisayarla birlikte açılır. |
| Çalışıyor mu? | `docker ps` — listede `hezarfen-demo` görünmeli. |
| Elle yeniden başlatma | `docker restart hezarfen-demo` |
| Günlükleri görme | `docker logs hezarfen-demo 2>&1 \| tail -100` |

Projeler, kullanıcılar ve lisans ayrı bir veri alanında durur. Yeniden başlatmak veya bilgisayarı kapatmak veri silmez.

## 9. Yeni sürüme geçme

1. Önce verinizi yedekleyin (ÇOLBAN'ın yedekleme talimatına göre).
2. Tek komutla kurulumu yeniden çalıştırın; yeni sürüm aynı veri alanını kullanır:
   ```sh
   sh kur.sh --surum <yeni-sürüm-etiketi>
   ```
3. Kimlik dosyası korunduğu için lisans geçerli kalır.

## 10. Kaldırma

Kurulum klasöründe:

```sh
sh demo-kaldir.sh              # uygulamayı kaldırır, verileri korur
sh demo-kaldir.sh --veri-sil   # verileri de siler (önce yedek alın!)
sh demo-kaldir.sh --imaj       # yer açmak için kurulum imajını da siler
sh demo-kaldir.sh --kimlik-koru  # kimlik dosyasını tutar (aynı lisansla yeniden kurulum)
```

Ya da bu depodaki `kaldir.sh` ile: `sh kaldir.sh --klasor ~/hezarfen [seçenekler]`.

## 11. Sorun giderme

| Gördüğünüz | Ne yapılır |
|---|---|
| `HATA: Docker bulunamadı.` | [3. bölümü](#3-dockerı-kurma) uygulayın; Ubuntu penceresini kapatıp açın. |
| `permission denied` (docker komutunda) | Pencereyi kapatıp açın. Sürerse `sudo usermod -aG docker $USER` komutunu tekrarlayıp bilgisayarı yeniden başlatın. |
| Sağlama hatası / `FAILED` | İndirmeyi yeniden çalıştırın; bozuk parça yeniden iner. Sürerse ÇOLBAN'a bildirin. |
| `HATA: İmaj yüklenemedi.` | Diskte en az 25 GB boş yer açın ve kurulumu yeniden çalıştırın. |
| `HATA: Uygulama 3 dakikada açılmadı.` | `docker logs hezarfen-demo 2>&1 \| tail -100` çıktısını ÇOLBAN'a gönderin. |
| `HATA: Bilgisayar kimliği …` | Satırdaki adımı uygulayın. Kurulum klasörünü Ubuntu içindeki bir klasörde (ör. `~/hezarfen`) tutun, Windows sürücüsünde (`/mnt/...`) çalıştırmayın. |
| “Bu bilgisayarın kimliği uygulamaya verilmedi; lisans isteği alınamaz.” | Kurulum klasöründe `sh demo-kur.sh 8080` komutunu yeniden çalıştırın. |
| Tarayıcıda sayfa açılmıyor | `docker ps` ile `hezarfen-demo`'yu arayın. Yoksa kurulumu yeniden çalıştırın. |
| Port dolu | Başka bir numarayla kurun: `sh demo-kur.sh 8090`, sonra `http://127.0.0.1:8090`. |

### Kurulum ve kaldırma betiği mesajları

| Mesaj | Ne yapılır |
| --- | --- |
| `HATA: Docker bulunamadı. Docker Engine (Ubuntu) veya Docker Desktop + WSL2 (Windows) kurun.` | Docker'ı kurun; Windows'ta WSL2 içindeki Ubuntu'ya kurun. |
| Docker Desktop kullanılıyor; uygulama Windows tarayıcısında `http://127.0.0.1:8080` adresinden açılmıyor | Docker Desktop'ta Ayarlar → Kaynaklar → Ağ altında "Enable host networking" seçeneğini açıp Docker Desktop'ı yeniden başlatın. Windows 11 + Docker Desktop 4.x (WSL2) bu ayarla çalışır. |
| `HATA: Python 3 bulunamadı. Ubuntu ortamında python3 paketini kurup betiği yeniden çalıştırın.` | `sudo apt install python3` sonrası kurulumu yeniden çalıştırın. |
| `HATA: WSL1 algılandı, WSL2 gerekli. ...` | PowerShell'de `wsl --set-version Ubuntu 2` çalıştırın, sonra kurulumu yeniden deneyin. |
| `HATA: Yetersiz disk alanı: ...` | Yer açın veya `--klasor` ile başka diskteki bir klasörü seçin. |
| `HATA: Parça indirilemedi: ...` / `HATA: İndirilen parça bozuk: ...` | İnternet bağlantısını kontrol edip aynı komutu yeniden çalıştırın; indirme kaldığı yerden sürer. |
| `HATA: Birleştirilen paket doğrulanamadı: ...` | `.indirme` klasöründeki parçaları silip komutu yeniden çalıştırın. |
| `HATA: Arşiv bozuk. Arşivi yeniden kopyalayıp tekrar açın.` | Paketi yeniden indirin/kopyalayın, `sha256sum -c` ile doğrulayın. |
| `HATA: İmaj yüklenemedi. Docker disk alanını kontrol edin.` | Docker diskinde yer açın, `sh demo-kur.sh` komutunu yeniden çalıştırın. |
| `HATA: Bilgisayar kimliği oluşturulamadı. ...` | Ubuntu'da `sudo` yetkisini, WSL2'de `powershell.exe` erişimini kontrol edip kurulumu yeniden çalıştırın. |
| `HATA: Uygulama 3 dakikada açılmadı. docker logs ... çıktısını COLBAN yazılım ekibine gönderin.` | `docker logs hezarfen-demo` çıktısını destek ekibine gönderin. |
| `HATA: Veri birimi silinemedi (...)` | Kapsayıcının durduğundan emin olun (`docker ps`), `sh demo-kaldir.sh --veri-sil` komutunu yeniden çalıştırın. |
| `HATA: Bilgisayar kimliği dosyası silinemedi. ...` | Dosyayı `sudo rm -f host-identity.json` ile silip kaldırma betiğini yeniden çalıştırın. |

## 12. Sık sorulan sorular

**Uygulama internete veri gönderiyor mu?** Hayır. Çalışırken hiçbir dış sunucuya bağlanmaz. Lisans isteği dosyası yalnız sizin elinizle gönderilir.

**Kaynak kodu pakette var mı?** Hayır. HEZARFEN derlenmiş olarak dağıtılır; kaynak kodu teslim edilmez. Açık kaynak bileşenlerin bildirimleri ve kaynak teklifi için [LISANS.md](LISANS.md)'ye bakın.

**Bilgisayarı değiştirirsem ne olur?** Lisans bilgisayara bağlıdır. Anakart, sistem diski veya ana ağ kartı değişirse yeni lisans isteği gerekir. Windows'ta Ubuntu'yu yeniden kurmak lisansı bozmaz.

**Birden fazla istasyon kurabilir miyim?** Evet; her bilgisayara ayrı kurulum ve ayrı lisans gerekir.

## İletişim

- Web: [www.colban.com.tr](https://www.colban.com.tr)
- Destek: [destek@colban.com.tr](mailto:destek@colban.com.tr)
