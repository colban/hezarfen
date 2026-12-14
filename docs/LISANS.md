# HEZARFEN Lisanslama Rehberi

Bu belge HEZARFEN'in nasıl lisanslandığını, lisanssız neyin kullanılabildiğini ve pakette bulunan üçüncü taraf yazılımların koşullarını sade bir dille anlatır. Bağlayıcı koşullar, satış sözleşmesi ve son kullanıcı lisans sözleşmesindedir (EULA); bu belge onların yerini almaz.

## 1. HEZARFEN tescilli bir yazılımdır

- HEZARFEN'in tüm hakları **ÇOLBAN**'a aittir.
- Yazılım **derlenmiş** olarak dağıtılır; kaynak kodu teslim edilmez ve paketin içinde yer almaz.
- Yazılımı kopyalamak, satmak, kiralamak, başkasına vermek veya lisans denetimini atlatmaya çalışmak yasaktır. Yasaların ve açık kaynak lisanslarının size tanıdığı haklar (aşağıda 6. bölüm) saklıdır.
- Bu depodaki kurulum betikleri yalnız HEZARFEN'i kurmak ve kaldırmak için sağlanmıştır.

## 2. Kullanım türleri

**1. Ücretsiz kullanın, lisans gerekmez.**
Programı kurduğunuz anda kullanmaya başlarsınız. Proje oluşturabilir, denetimi tasarlayabilir, örnek videolarla ya da kendi kaydettiğiniz videolarla deneyebilirsiniz. Süre sınırı yoktur. Kapalı olan tek şey, sonucu PLC'ye yazan canlı üretim ekranıdır (NÖBET).

**2. Kendi hattınızda 30 gün ücretsiz deneyin: deneme lisansı.**
Kamerayı ve PLC'yi bağlayıp gerçek üretimde denemek isterseniz bizden deneme lisansı isteyin. 30 gün boyunca canlı üretim dahil her şey açılır. Deneme lisansı her bilgisayara yalnız bir kez verilir.

**3. Üretimde sürekli kullanın: ticari lisans.**
Satın alınan lisans, programın kurulu olduğu tek bir bilgisayarda (istasyonda) canlı üretimi açar. Birden fazla istasyon için her bilgisayara ayrı lisans gerekir. Fiyat ve koşullar satış sözleşmesinde belirlenir.

Lisanssız kullanımda **PLC'ye sinyal gönderilmez** ve canlı üretim ekranı (NÖBET) açılmaz.

Deneme süresi bitince yazılım lisanssız kullanıma döner; projeleriniz ve verileriniz **silinmez**.

## 3. Lisans bilgisayara bağlıdır

- Her lisans tek bir bilgisayar (istasyon) içindir ve o bilgisayarın kimliğine bağlıdır.
- Kimlik dört bilgiden oluşur: makine kimliği, anakart seri numarası, sistem diski ve ana ağ kartı. **Dördünden üçü** eşleştiği sürece lisans geçerlidir.
- İki veya daha fazla bileşen değişirse (ör. anakart ve disk birlikte) yeni lisans gerekir. Arıza nedeniyle donanım değişiminde ÇOLBAN destek ile görüşün.
- Windows'ta Ubuntu'yu (WSL) yeniden kurmak veya HEZARFEN'i yeniden kurmak lisansı bozmaz; kimlik Windows tarafından okunur.
- Lisans dosyası başka bir bilgisayarda çalışmaz.

## 4. Lisans alma

1. **Yönetim → Lisans** bölümünden **Lisans isteğini indir**'e basın.
2. İnen dosyayı ÇOLBAN'a gönderin. Bu dosya yalnız bilgisayar kimliğini içerir; **parola, proje veya görüntü içermez.**
3. ÇOLBAN'ın gönderdiği imzalı lisans dosyasını **Lisans yükle** alanından yükleyin.

Lisans dosyaları ÇOLBAN tarafından dijital olarak imzalanır. Dosya üzerinde yapılan en küçük değişiklik lisansı geçersiz kılar.

## 5. Lisans denetimi nasıl çalışır?

- Denetim **tamamen bilgisayarınızda** yapılır. İnternet bağlantısı gerekmez; ÇOLBAN'a veya başka bir sunucuya bilgi gönderilmez.
- Bilgisayar saati 10 dakikadan fazla geriye alınırsa üretim izni kapanır ve “Doğrulama saati geçersiz. İstasyonun UTC saatini düzeltin.” mesajı görünür. Saati düzeltin; sürerse ÇOLBAN destek ile görüşün.
- Lisans geçerli değilse yazılım PLC'ye sinyal göndermez. Üretim hattınızı buna göre planlayın: HEZARFEN bir **güvenlik bileşeni değildir**, acil durdurma veya makine güvenlik devrelerinin yerine kullanılamaz.

## 6. Üçüncü taraf yazılımlar

HEZARFEN, açık kaynak ve ticari üçüncü taraf bileşenler içerir. Tam liste ve lisans metinleri paketin içindedir (`THIRD-PARTY-NOTICES` dosyaları).

| Grup | Örnekler | Koşul |
|---|---|---|
| İzinli açık kaynak | MIT, BSD, Apache-2.0, ISC, PSF lisanslı Python ve web kütüphaneleri, OpenCV | Telif ve lisans bildirimleri paketin içinde korunur |
| LGPL kütüphaneleri | asyncua (OPC UA), GNU C kütüphanesi, GLib, GStreamer | Bu kütüphaneleri değiştirme ve yeniden bağlama hakkınız saklıdır; kaynak kodlarını ÇOLBAN'dan isteyebilirsiniz (aşağıda) |
| Zayıf copyleft (MPL-2.0) | certifi, ml-dtypes | Değiştirilmeden dağıtılır; kaynakları üreticilerinin sitesindedir |
| NVIDIA | CUDA, cuDNN, TensorRT çalışma kütüphaneleri | Yalnız HEZARFEN'in bir parçası olarak kullanılabilir; ayrı dağıtılamaz. NVIDIA'nın lisans koşulları geçerlidir |
| Basler | pylon / pypylon (Basler kameralar için) | Pakette **yoktur**. Basler kamera kullanacaksanız Basler'in sitesinden kendiniz indirip kurarsınız |

### Kaynak kodu teklifi

Pakette bulunan LGPL lisanslı bileşenlerin tam kaynak kodunu, paketi aldığınız tarihten itibaren **en az üç yıl** boyunca ÇOLBAN'dan ücretsiz elektronik kopya olarak isteyebilirsiniz. İsteğinizi ÇOLBAN destek'e iletin: **destek@colban.com.tr**.

Bu teklif yalnız üçüncü taraf açık kaynak bileşenleri kapsar; HEZARFEN'in kendi kaynak kodunu kapsamaz.

## 7. Verileriniz

- Projeleriniz, kullanıcı hesapları, kayıtlar ve görüntüler yalnız sizin bilgisayarınızda saklanır.
- Kamera görüntülerinde çalışanlarınız görünebilir; bu görüntülerle ilgili kişisel veri yükümlülükleri (ör. çalışan bilgilendirmesi) kullanıcı firmaya aittir.
- ÇOLBAN destek, ancak sizin yazılı talebiniz ve izninizle verilerinize erişir.

## 8. İletişim

Lisans, deneme lisansı, donanım değişimi ve kaynak kodu talepleri için: **destek@colban.com.tr**.

Web: [www.colban.com.tr](https://www.colban.com.tr)
