# HEZARFEN Kurulum Kılavuzu

HEZARFEN, ÇOLBAN'ın makine görüsü ürünüdür: kameradan aldığı görüntülerle ürün kontrolü yapar ve PLC'ye OK/NG sinyalini yazar.
Bu depo, HEZARFEN müşteri paketini indiren, doğrulayan ve kuran betikleri içerir. Kurulum Ubuntu'da (veya Windows 11 içinde WSL2 Ubuntu'da) yapılır.

## Gereksinimler

- Ubuntu 22.04/24.04 **veya** Windows 11 + WSL2 içinde Ubuntu (WSL1 desteklenmez).
- Docker: Ubuntu'da Docker Engine, Windows'ta Docker Desktop + WSL2. Docker çalışıyor olmalı.
- En az 40 GB boş disk alanı.
- NVIDIA ekran kartı zorunlu değildir ama önerilir.
- İnternet yalnızca indirme adımında gereklidir; kurulumdan sonra çevrimdışı çalışabilir.

## Kurulum (tek satır)

```sh
curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kur.sh | sh
```

Seçenekler:

```sh
sh kur.sh --surum v1.0.0-abcd1234 --port 9090 --klasor ~/hezarfen
```

| Seçenek | Açıklama |
| --- | --- |
| `--surum TAG` | Belirli sürümü kurar (örn. `v1.0.0-abcd1234`). Verilmezse en son sürüm kurulur. |
| `--port PORT` | Uygulama portu (1-65535, varsayılan 8080). |
| `--klasor DIR` | Kurulum klasörü (varsayılan `~/hezarfen`). |

Kurulum betiği paketi `--klasor` altındaki `.indirme` klasörüne indirir, parçaları doğrular, birleştirir, arşivi açar ve `sh demo-kur.sh PORT` komutunu çalıştırır. Aynı klasörde yeniden çalıştırıldığında kaldığı yerden devam eder; paket zaten açılmışsa yalnız uygulamayı başlatır. Son satır şudur:

```
Hazır: tarayıcıda http://127.0.0.1:8080 adresini açın.
```

## Manuel kurulum (sürüm sayfasından)

Sürüm sayfasındaki dosyalar: `SURUM` (paketin adı), `PARTS.sha256`, `<paket>.sha256` ve `.part-aa`, `.part-ab`, ... parçaları.

```sh
sha256sum -c PARTS.sha256
cat hezarfen-musteri-*.part-* > hezarfen-musteri-<tarih>-<kod>.tar.gz
sha256sum -c hezarfen-musteri-<tarih>-<kod>.tar.gz.sha256
tar -xzf hezarfen-musteri-<tarih>-<kod>.tar.gz
cd hezarfen-musteri-<tarih>-<kod>
sh demo-kur.sh 8080
```

## İlk giriş ve lisans isteği

1. Tarayıcıda `http://127.0.0.1:8080` adresini açın, yönetici hesabını oluşturun (varsayılan parola yoktur) ve giriş yapın.
2. **Yönetim** → **Lisans** bölümünde **Lisans isteğini indir** düğmesiyle istasyonun parmak izini içeren dosyayı indirin (parmak izi ekranda da görünür; **Parmak izini kopyala** da kullanılabilir).
3. Bu dosyayı COLBAN'a gönderin; gelen imzalı `.json` lisans dosyasını yine **Yönetim** → **Lisans** altındaki **Lisans yükle** alanından yükleyin.
4. Parola, özel anahtar veya müşteri görüntüsü göndermeyin. Lisanssız kurulumda üretim (NÖBET) açılmaz.
5. Ayrıntılar paket içindeki `04-lisans.md` dosyasındadır (lisans saati kurtarma, ek süre ve mesaj anlamları orada anlatılır).

## Kaldırma

```sh
sh kaldir.sh [--klasor ~/hezarfen] [--veri-sil] [--imaj] [--kimlik-koru]
```

Boru ile de çalışır:

```sh
curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kaldir.sh | sh -s -- --veri-sil
```

| Seçenek | Ne yapar |
| --- | --- |
| (seçeneksiz) | Kapsayıcıyı kaldırır; veri birimi ve imajlar saklanır. |
| `--veri-sil` | Veri birimini de siler. **UYARI: Bu işlem projeleri, kullanıcıları ve lisansı kalıcı olarak siler. Önce veri yedeği alın.** |
| `--imaj` | Uygulama imajlarını da siler. |
| `--kimlik-koru` | Bilgisayar kimliği dosyasını silmez; yeniden kurulumda aynı lisans bağlama korunur. |

## Sorun giderme

| Mesaj | Ne yapılır |
| --- | --- |
| `HATA: Docker bulunamadı. Docker Engine (Ubuntu) veya Docker Desktop + WSL2 (Windows) kurun.` | Docker'ı kurun; Windows'ta WSL2 içindeki Ubuntu'ya kurun. |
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

Ekrandaki diğer mesajların tam listesi paket içindeki `05-sorun-giderme.md` dosyasındadır.

## Yayın (yalnız ÇOLBAN personeli)

```sh
bash scripts/yayinla.sh hezarfen-musteri-<tarih>-<kod>.tar.gz v1.0.0-<kod>
```

Betik paketi doğrular, `part-aa`, `part-ab`, ... parçalarına ayırır, `PARTS.sha256` ile `SURUM` dosyalarını yazar ve `gh release create ...` komutunu **yazdırır** (kendisi çalıştırmaz).

## Destek

destek@colban.com.tr
