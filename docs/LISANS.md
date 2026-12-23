# HEZARFEN Lisanslama Rehberi

Bu belge HEZARFEN'in nasıl lisanslandığını, 30 günlük denemede neyin kullanılabildiğini ve pakette bulunan üçüncü taraf yazılımların koşullarını sade bir dille anlatır. Bağlayıcı koşullar, satış sözleşmesi ve son kullanıcı lisans sözleşmesindedir (EULA); bu belge onların yerini almaz.

## 1. HEZARFEN tescilli bir yazılımdır

- HEZARFEN'in tüm hakları **ÇOLBAN**'a aittir.
- Yazılım **derlenmiş** olarak dağıtılır; kaynak kodu teslim edilmez ve paketin içinde yer almaz.
- Yazılımı kopyalamak, satmak, kiralamak, başkasına vermek veya lisans denetimini atlatmaya çalışmak yasaktır. Yasaların ve açık kaynak lisanslarının size tanıdığı haklar (aşağıda 6. bölüm) saklıdır.
- Bu depodaki kurulum betikleri yalnız HEZARFEN'i kurmak ve kaldırmak için sağlanmıştır.

## 2. Kullanım türleri

**1. Kurun ve 30 gün deneyin.**
Lisans dosyası olmadan kurulan uygulama 30 günlük denemeyle çalışır; ayrıca başvurmanız gerekmez.

- **Başlangıç:** Süre, uygulama onay sunucusuna ilk kez ulaştığında başlar ve bilgisayara bağlıdır. **Yeniden kurmak süreyi uzatmaz.**
- **İnternet:** Bilgisayar günde en az bir kez `lisans.colban.com.tr` adresine HTTPS (TCP 443) ile ulaşmalıdır. Gelen bağlantı gerekmez.
- **Açık olanlar:** Proje oluşturma, Tasarım ekranı, videoyla ve kamerayla deneme, ajan erişimi (MCP).
- **Kapalı olanlar:** Üretim ekranı (NÖBET) başlatılamaz, **PLC'ye yazılmaz** ve rapor hazırlanamaz.
- **Bitiş:** 30 gün dolunca ya da günlük onay alınamayınca uygulamanın tamamı kapanır ve **Lisans gerekli** ekranı açılır. Projeleriniz ve verileriniz **silinmez**. Onay sorunu bağlantı gelince düzelir; süre dolduysa lisans yüklemeniz gerekir.

**2. Üretimde kullanın: ticari lisans.**
Ticari lisans, programın kurulu olduğu tek bir bilgisayarda (istasyonda) canlı üretimi açar. Üretim yalnız Basler GigE kamerayla çalışır; sürücüsünü Basler'den indirip [siz hazırlarsınız](KURULUM.md#basler-kamerayı-hazırlama). Gerçek kamerayla donanım kabul testi henüz yapılmadı; üretim için lisans almadan önce ÇOLBAN destek ile görüşün. Geçerli lisans yüklü bilgisayar internete bağlanmak zorunda değildir. Birden fazla istasyon için her bilgisayara ayrı lisans gerekir. Fiyat ve koşullar satış sözleşmesinde belirlenir.

| | Standart | Pro |
|---|---|---|
| Üretim ekranı (NÖBET) ve PLC'ye yazma | Var | Var |
| Kamera hakkı | 2 | 4 |
| Raporlar | Yok | Var |
| Ajan erişimi (MCP) | Yok | Var |
| Derin öğrenme (ONNX, TensorRT) hakkı | Yok | Var; bu araçlar bu sürümde üretimde çalışmaz |

Lisansınızın tam kapsamı **Yönetim → Lisans** bölümünde görünür. Bu sürümde bir üretim projesi tek kamerayla çalışır. Tasarım ekranındaki araçlar pakete göre kısıtlanmaz.

**1.0.0 kullananlar:** 1.0.0'da lisanssız Tasarım ve video denemesi süresizdi. 1.1.0'a yükseltince yukarıdaki 30 günlük deneme koşulu geçerli olur. 1.0.0 için verilmiş, paket adı taşımayan lisans dosyaları geçerli kaldıkları sürece bütün özellikleri açık tutar.

## 3. Lisans bilgisayara bağlıdır

- Her lisans tek bir bilgisayar (istasyon) içindir ve o bilgisayarın kimliğine bağlıdır.
- Kimlik dört bilgiden oluşur: makine kimliği, anakart seri numarası, sistem diski ve ana ağ kartı. **Dördünden üçü** eşleştiği sürece lisans geçerlidir.
- İki veya daha fazla bileşen değişirse (ör. anakart ve disk birlikte) yeni lisans gerekir. Arıza nedeniyle donanım değişiminde ÇOLBAN destek ile görüşün.
- Windows'ta Ubuntu'yu (WSL) yeniden kurmak veya HEZARFEN'i yeniden kurmak lisansı bozmaz; kimlik Windows tarafından okunur.
- Lisans dosyası başka bir bilgisayarda çalışmaz.

## 4. Lisans alma

1. **Yönetim → Lisans** bölümünden **Lisans isteğini indir**'e basın. Uygulama kapandıysa **Lisans gerekli** ekranında yönetici hesabıyla giriş yapın; aynı düğmeler oradadır.
2. İnen dosyayı destek@colban.com.tr adresine gönderin ve istediğiniz paketi yazın. Bu dosya yalnız bilgisayar kimliğini içerir; **parola, proje veya görüntü içermez.**
3. ÇOLBAN'ın gönderdiği imzalı lisans dosyasını **Lisans yükle** alanından yükleyin.

Lisans dosyaları ÇOLBAN tarafından dijital olarak imzalanır. Dosya üzerinde yapılan en küçük değişiklik lisansı geçersiz kılar.

## 5. Lisans denetimi nasıl çalışır?

- **Ticari lisans** tamamen bilgisayarınızda denetlenir. Lisans geçerli olduğu sürece internet gerekmez ve ÇOLBAN'a bilgi gönderilmez.
- **30 günlük deneme** `lisans.colban.com.tr` sunucusundan imzalı onay alır. Uygulama açıkken onayı saatte bir yeniler; bir onay 24 saat geçerlidir.
- **Denemede sunucuya gönderilenler:** bilgisayar kimliğinin geri çevrilemeyen özeti (SHA-256), tek kullanımlık rastgele bir sayı, ürün adı ve sürüm numarası. Sunucu özeti, sürümü, ilk ve son onay zamanını ve onay sayısını kaydeder. Her internet bağlantısında olduğu gibi IP adresiniz de sunucuya görünür. Ham seri numaraları, projeler, görüntüler, kullanıcı adları ve parolalar gönderilmez.
- Lisansın süresi, varsa ek süresiyle birlikte dolarsa ya da lisans başka nedenle geçersiz kalırsa PLC'ye yazma kapanır ve bilgisayar deneme koşullarına döner. Deneme hakkı bitmişse uygulama kapanır. Lisansın son 30 gününde **Yönetim → Lisans** bölümünde uyarı görünür.
- Bilgisayar saati 10 dakikadan fazla geriye alınırsa üretim izni kapanır ve “Doğrulama saati geçersiz. İstasyonun UTC saatini düzeltin.” mesajı görünür. Saati düzeltin; sürerse ÇOLBAN destek ile görüşün.
- Lisans geçerli değilse yazılım PLC'ye sinyal göndermez. Üretim hattınızı buna göre planlayın: HEZARFEN bir **güvenlik bileşeni değildir**, acil durdurma veya makine güvenlik devrelerinin yerine kullanılamaz.

## 6. Üçüncü taraf yazılımlar

HEZARFEN, açık kaynak ve ticari üçüncü taraf bileşenler içerir. Bildirim ve lisans metinleri kurulum paketinin `THIRD-PARTY` klasöründedir; uygulama imajının içinde de `THIRD-PARTY-NOTICES` dosyaları bulunur. Metinlere ulaşamazsanız destek@colban.com.tr adresinden isteyin.

| Grup | Örnekler | Koşul |
|---|---|---|
| İzinli açık kaynak | MIT, BSD, Apache-2.0, ISC, PSF lisanslı Python ve web kütüphaneleri, OpenCV | Telif ve lisans bildirimleri paketin içinde korunur |
| LGPL kütüphaneleri | asyncua (OPC UA), GNU C kütüphanesi, GLib, GStreamer | Bu kütüphaneleri değiştirme ve yeniden bağlama hakkınız saklıdır; kaynak kodlarını ÇOLBAN'dan isteyebilirsiniz (aşağıda) |
| Zayıf copyleft (MPL-2.0) | certifi, ml-dtypes | Değiştirilmeden dağıtılır; kaynakları üreticilerinin sitesindedir |
| NVIDIA | CUDA, cuDNN, TensorRT çalışma kütüphaneleri | Yalnız HEZARFEN'in bir parçası olarak kullanılabilir; ayrı dağıtılamaz. NVIDIA'nın lisans koşulları geçerlidir |
| Basler | pylon / pypylon (Basler kameralar için) | Pakette **yoktur**; Basler'in lisans koşulları geçerlidir. Dosyaları Basler'den siz indirir, koşulları kabul edip hazırlarsınız ([adımlar](KURULUM.md#basler-kamerayı-hazırlama)) |

### Kaynak kodu teklifi

Pakette bulunan LGPL lisanslı bileşenlerin tam kaynak kodunu, paketi aldığınız tarihten itibaren **en az üç yıl** boyunca ÇOLBAN'dan ücretsiz elektronik kopya olarak isteyebilirsiniz. İsteğinizi ÇOLBAN destek'e iletin: **destek@colban.com.tr**.

Bu teklif yalnız üçüncü taraf açık kaynak bileşenleri kapsar; HEZARFEN'in kendi kaynak kodunu kapsamaz.

## 7. Verileriniz

- Projeleriniz, kullanıcı hesapları, kayıtlar ve görüntüler yalnız sizin bilgisayarınızda saklanır; uygulama bunları ÇOLBAN'a göndermez.
- Kamera görüntülerinde çalışanlarınız görünebilir; bu görüntülerle ilgili kişisel veri yükümlülükleri (ör. çalışan bilgilendirmesi) kullanıcı firmaya aittir.
- ÇOLBAN destek, ancak sizin yazılı talebiniz ve izninizle verilerinize erişir.

## 8. İletişim

Lisans, deneme, donanım değişimi ve kaynak kodu talepleri için: **destek@colban.com.tr**.

Web: [www.colban.com.tr](https://www.colban.com.tr)
