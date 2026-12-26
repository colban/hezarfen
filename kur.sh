#!/bin/sh
# HEZARFEN kurulum betiği: paketi indiren, doğrulayan, açan ve demo-kur.sh betiğini çalıştıran betik.
# Kullanım: sh kur.sh [--guncelle] [--surum TAG] [--port 8080] [--klasor ~/hezarfen]
# Boru ile de çalışır: curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kur.sh | sh
#
# Çalışma klasöründeki (.indirme) kayıtlar:
#   acildi     kurulu sürüm; yalnız demo-kur.sh başarıyla bitince yazılır
#   acilan     son açılan paket; ikinci satır "tamam" ise açma eksiksiz bitti
#   erisim     bitmemiş kurulumun portu ve yerel ağ kipi
#   yukseltme  bitmemiş yükseltme: hedef, eski kapsayıcının kimliği, yedek, eski sürüm
set -eu

KUR_ADRES="https://raw.githubusercontent.com/colban/hezarfen/main/kur.sh"
SURUM_ADRES="https://github.com/colban/hezarfen/releases"
DESTEK="destek@colban.com.tr"
# Paketleri imzalayan ÇOLBAN anahtarının açık yarısı (Ed25519, PEM'in base64 satırı). Yayından önce yazılır.
# Yazılı değilse paketin kendi içindeki anahtar kullanılır: bu, bozulmayı ve eksik imzayı yakalar ama paketi
# değiştirip kendi anahtarıyla yeniden imzalayan birini yakalamaz.
PAKET_ACIK_ANAHTAR='MCowBQYDK2VwAyEAhzHBPphxJj1Jcp5uMxkmabzTr/yIfwTId8halWnk3BE='
# 1.0.0 paketi imzadan önce yayımlandı; yalnız bu ad ve bu SHA256SUMS özetiyle kabul edilir.
SURUM_100='hezarfen-musteri-2026-12-13-f668003a'
SURUM_100_OZET='3946e24f16b5fa7f48d254b1660262c5f2b211ca211a6f4ff02626c956b6486b'
PAKET_DESEN='hezarfen-musteri-[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9a-f]{8}'

usage() {
    cat <<'EOF'
Kullanım: sh kur.sh [SEÇENEKLER]

Seçenekler:
  --guncelle      Kurulu sürümü yükseltir. Önce verilerin yedeğini alır; port ve ağ ayarı korunur.
  --surum TAG     Belirli bir sürümü kurar (örn. v1.1.2-443114cc). Verilmezse en son sürüm kurulur.
  --port PORT     Uygulamanın portu (1-65535). Verilmezse kurulu port korunur; ilk kurulumda 8080.
  --klasor DIR    Kurulum hedef klasörü (varsayılan: ~/hezarfen).
  -h, --help      Bu yardımı gösterir.

Kurulu bir sürüm varken --guncelle verilmezse sürüm değişmez; kurulu sürüm yeniden başlatılır.

Örnek:
  curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kur.sh | sh
  curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kur.sh | sh -s -- --guncelle
EOF
}

error() {
    echo "HATA: $1" >&2
    exit 1
}

# --- Küçük yardımcılar ---

# Dosyayı yarım bırakmadan yazar: atomik_yaz DOSYA SATIR...
atomik_yaz() {
    yaz_dosya=$1; shift
    if ! { printf '%s\n' "$@" > "$yaz_dosya.tmp" && mv -f "$yaz_dosya.tmp" "$yaz_dosya"; }; then
        error "Dosya yazılamadı: $yaz_dosya. Disk alanını ve yazma iznini kontrol edip komutu yeniden çalıştırın."
    fi
}

satir() {
    if [ -f "$1" ]; then sed -n "$2p" "$1"; fi
}

paket_adi_gecerli() {
    printf '%s\n' "$1" | grep -Eq "^$PAKET_DESEN\$"
}

# hezarfen-musteri-2026-12-12-abcd1234 -> 20261212
paket_tarihi() {
    printf '%s\n' "$1" | cut -d- -f3-5 | tr -d -
}

port_gecerli() {
    case "$1" in ''|*[!0-9]*|??????*) return 1 ;; esac
    [ "$1" -ge 1 ] && [ "$1" -le 65535 ]
}

bos_kb() {
    if [ -n "${HEZARFEN_KUR_BOS_KB:-}" ]; then
        BOS_KB=$HEZARFEN_KUR_BOS_KB
    else
        BOS_KB=$(df -Pk "$TARGET_FOLDER" 2>/dev/null | awk 'NR==2 {print $4}')
    fi
    case "$BOS_KB" in
        ''|*[!0-9]*) error "Boş disk alanı ölçülemedi ($TARGET_FOLDER). 'df -Pk $TARGET_FOLDER' çıktısını kontrol edip komutu yeniden çalıştırın." ;;
    esac
}

# Kullanıcının kopyalayabileceği tam yükseltme komutu.
yukseltme_komutu() {
    printf 'curl -fsSL %s | sh -s -- --guncelle' "$KUR_ADRES"
    if [ "$TARGET_FOLDER" != "$HOME/hezarfen" ]; then
        printf " --klasor '%s'" "$(printf '%s' "$TARGET_FOLDER" | sed "s/'/'\\\\''/g")"
    fi
    if [ -n "$SURUM_TAG" ]; then printf ' --surum %s' "$SURUM_TAG"; fi
    echo
}

lisans_notu() {
    echo "1.1.0 sürümünden başlayarak lisanssız kullanım 30 günlük denemeye döner."
    echo "Değişiklik notu: $SURUM_ADRES"
}

# --- Docker durumu ---

kapsayici_id() {
    docker inspect --type container -f '{{.Id}}' "$1" 2>/dev/null || true
}

kapsayici_calisiyor() {
    [ "$(docker inspect --type container -f '{{.State.Running}}' "$1" 2>/dev/null || true)" = true ]
}

kapsayici_argumanlari() {
    docker inspect --type container -f '{{range .Config.Cmd}}{{println .}}{{end}}' "$1" 2>/dev/null || true
}

birim_oku() {
    BIRIM_VAR=0
    birimler=$(docker volume ls -q) \
        || error "Docker veri birimleri okunamadı; hiçbir şey değiştirilmedi. 'docker volume ls' komutunu deneyip kurulumu yeniden çalıştırın."
    if printf '%s\n' "$birimler" | grep -Fxq -- "$AD-data"; then BIRIM_VAR=1; fi
}

# Port ve yerel ağ kipi: --port > bitmemiş kurulumun kaydı > kurulu kapsayıcı > 8080.
# demo-kur.sh uygulamayı "--bind 127.0.0.1:PORT", ağ vekilini "-B -c KOD DIŞ_PORT İÇ_PORT" ile açar.
erisim_bul() {
    AG=0
    bulunan=""
    if [ -f "$ERISIM" ]; then
        bulunan=$(satir "$ERISIM" 1)
        if [ "$(satir "$ERISIM" 2)" = ag ]; then AG=1; fi
    elif [ -n "$(kapsayici_id "$AD-ag")" ]; then
        AG=1
        bulunan=$(kapsayici_argumanlari "$AD-ag" | sed '/^$/d' | tail -n 2 | head -n 1)
    else
        bulunan=$(kapsayici_argumanlari "$AD" | sed -n '/^--bind$/{n;s/.*://;p;}' | head -n 1)
    fi
    if [ -z "$PORT" ]; then
        PORT=8080
        if port_gecerli "$bulunan"; then PORT=$bulunan; fi
    fi
}

# --- Sürüm bilgisi ---

# SURUM dosyasını okur; geçerliyse YENI'yi (uzantısız paket adı) doldurur.
surum_oku() {
    YENI=$(head -n 1 "$1" | tr -d '\r')
    YENI=${YENI%.tar.gz}
    paket_adi_gecerli "$YENI"
}

surum_al() {
    echo "Sürüm bilgisi alınıyor ..."
    curl -fsSL --retry 5 -o "$WORK_DIR/SURUM" "$BASE_URL/SURUM" \
        || error "Sürüm bilgisi (SURUM) indirilemedi: $BASE_URL/SURUM. İnternet bağlantısını kontrol edip komutu yeniden çalıştırın."
    surum_oku "$WORK_DIR/SURUM" \
        || error "SURUM dosyasındaki paket adı geçersiz: '$YENI'. Yayıncıdan doğru paketi isteyin."
}

# --- İndirme, doğrulama, açma ---

paket_acik() {
    [ "$(satir "$ACILAN" 1)" = "$1" ] && [ "$(satir "$ACILAN" 2)" = tamam ] && [ -f "$TARGET_FOLDER/$1/demo-kur.sh" ]
}

# YENI paketini indirir, doğrular ve açar. Çalışan uygulamaya dokunmaz.
indir_ve_ac() {
    if paket_acik "$YENI"; then
        echo "Paket zaten indirilmiş ve açılmış ($YENI); indirme atlanıyor."
        return 0
    fi
    PACKAGE_NAME="$YENI.tar.gz"

    bos_kb
    if [ "$BOS_KB" -lt $((MIN_GB * 1024 * 1024)) ]; then
        error "Yetersiz disk alanı: en az ${MIN_GB} GB gerekiyor, boş alan $((BOS_KB / 1024 / 1024)) GB ($TARGET_FOLDER). Yer açıp komutu yeniden çalıştırın; ilk kurulumda --klasor ile başka bir diskteki klasörü de seçebilirsiniz."
    fi

    curl -fsSL --retry 5 -o "$WORK_DIR/PARTS.sha256" "$BASE_URL/PARTS.sha256" \
        || error "Parça listesi (PARTS.sha256) indirilemedi: $BASE_URL/PARTS.sha256. İnternet bağlantısını kontrol edip komutu yeniden çalıştırın."

    curl -fsSL --retry 5 -o "$WORK_DIR/$PACKAGE_NAME.sha256" "$BASE_URL/$PACKAGE_NAME.sha256" \
        || error "Paket özeti indirilemedi: $BASE_URL/$PACKAGE_NAME.sha256. İnternet bağlantısını kontrol edip komutu yeniden çalıştırın."

    # İndirilen özet dosyası tam olarak bu paketin adını (yolsuz) içermeli.
    grep -Eq "^[0-9a-f]{64}  ${PACKAGE_NAME}\$" "$WORK_DIR/$PACKAGE_NAME.sha256" \
        || error "$PACKAGE_NAME.sha256 dosyası beklenen biçimde değil (beklenen: '<özet>  $PACKAGE_NAME'). Yayıncıdan doğru dosyayı isteyin."

    FULL_PKG="$WORK_DIR/$PACKAGE_NAME"

    # Doğrulanmış paket zaten duruyorsa parçalar yeniden indirilmez.
    BIRLESTI=0
    if [ -f "$FULL_PKG" ] && (cd "$WORK_DIR" && sha256sum -c --quiet "$PACKAGE_NAME.sha256" 2>/dev/null); then
        echo "Paket zaten indirilmiş ve doğrulanmış; parça indirme atlanıyor."
        BIRLESTI=1
    fi

    if [ "$BIRLESTI" -eq 0 ]; then
        TOTAL=$(grep -c . "$WORK_DIR/PARTS.sha256" || true)
        [ "$TOTAL" -ge 1 ] || error "PARTS.sha256 boş. Yayıncıdan doğru parça listesini isteyin."
        N=0
        while read -r hash part; do
            if [ -z "${hash:-}" ] || [ -z "${part:-}" ]; then
                error "PARTS.sha256 içinde bozuk satır var. Komutu yeniden çalıştırın."
            fi
            case "$part" in
                */*) error "PARTS.sha256 içindeki parça adı yol içeriyor: '$part'. Yayıncıdan doğru parça listesini isteyin." ;;
            esac
            echo "$part" | grep -Eq "^${PACKAGE_NAME}\.part-[a-z][a-z]\$" \
                || error "PARTS.sha256 içindeki parça adı geçersiz: '$part'. Yayıncıdan doğru parça listesini isteyin."
            N=$((N + 1))
            if [ -f "$WORK_DIR/$part" ] && printf '%s  %s\n' "$hash" "$part" | (cd "$WORK_DIR" && sha256sum -c --quiet - 2>/dev/null); then
                echo "Parça $N/$TOTAL zaten indirildi ($part)."
            else
                echo "Parça $N/$TOTAL indiriliyor ..."
                curl -fL -C - --retry 5 -o "$WORK_DIR/$part" "$BASE_URL/$part" \
                    || error "Parça indirilemedi: $part. İnternet bağlantısını kontrol edip komutu yeniden çalıştırın; indirme kaldığı yerden sürer."
                printf '%s  %s\n' "$hash" "$part" | (cd "$WORK_DIR" && sha256sum -c --quiet - 2>/dev/null) \
                    || { rm -f "$WORK_DIR/$part"; error "İndirilen parça bozuk: $part. Komutu yeniden çalıştırın; indirme kaldığı yerden sürer."; }
            fi
        done < "$WORK_DIR/PARTS.sha256"

        echo "Parçalar birleştiriliyor ..."
        TMP_PKG="$FULL_PKG.tmp"
        : > "$TMP_PKG"
        while read -r hash part; do
            [ -n "${part:-}" ] || continue
            cat "$WORK_DIR/$part" >> "$TMP_PKG" \
                || error "Parçalar birleştirilemedi. Disk alanını kontrol edip komutu yeniden çalıştırın."
        done < "$WORK_DIR/PARTS.sha256"
        mv "$TMP_PKG" "$FULL_PKG"

        if ! (cd "$WORK_DIR" && sha256sum -c --quiet "$PACKAGE_NAME.sha256"); then
            rm -f "$FULL_PKG" "$WORK_DIR/$PACKAGE_NAME.part-"*
            error "Birleştirilen paket doğrulanamadı: $PACKAGE_NAME. Komutu yeniden çalıştırın; paket baştan indirilir. Sorun sürerse yayıncıya bildirin."
        fi
        rm -f "$WORK_DIR/$PACKAGE_NAME.part-"*
        echo "Parçalar silindi (disk alanı kazanmak için)."
    fi

    # Açma yarıda kalırsa "tamam" satırı yazılmaz; sonraki çalıştırma paketi yeniden açar.
    echo "Arşiv açılıyor ..."
    atomik_yaz "$ACILAN" "$YENI"
    # Yalnız paketin kendi klasörü açılır: henüz doğrulanmamış arşiv kurulu sürümün dosyalarını ezemez.
    tar -xzf "$FULL_PKG" -C "$TARGET_FOLDER" "$YENI" \
        || error "Arşiv açılamadı: $PACKAGE_NAME. Disk alanını ve yazma iznini kontrol edip komutu yeniden çalıştırın."
    [ -f "$TARGET_FOLDER/$YENI/demo-kur.sh" ] \
        || error "Paketin içinde $YENI/demo-kur.sh bulunamadı. Yayıncıdan doğru paketi isteyin."
    atomik_yaz "$ACILAN" "$YENI" tamam
    rm -f "$FULL_PKG"
    echo "Kurulum paketi silindi (disk alanı kazanmak için)."
}

# --- Paket imzası ---

# Reddedilen paketin betikleri silinir: çalıştırılamaz ve sonraki deneme paketi baştan indirir.
imza_hatasi() {
    find "$paket" ! -type d \( -name demo-kur.sh -o -name '*.py' -o -name '*.pyc' -o -name '*.so' \) \
        -exec rm -f {} + 2>/dev/null || true
    error "Paket imzası doğrulanamadı ($YENI: $1). Paket bozulmuş ya da değiştirilmiş olabilir; çalıştırılmadı. Kurulu uygulamaya ve verilere dokunulmadı. Komutu yeniden çalıştırın, paket baştan indirilir. Sorun sürerse $DESTEK adresine yazın."
}

ed25519_anahtari() {
    printf '%s\n' "$1" | grep -Eq '^MCowBQYDK2VwAyEA[A-Za-z0-9+/]{43}=$'
}

# Açılmış YENI paketini, içinden herhangi bir şey (demo-kur.sh, imaj) çalışmadan önce doğrular.
# demo-kur.sh aynı denetimi yineler; ama o betik paketin içindedir ve veri ön denetiminden sonra çalışır.
paket_dogrula() {
    paket="$TARGET_FOLDER/$YENI"
    echo "Paketin imzası ve özetleri doğrulanıyor (birkaç dakika sürebilir) ..."
    if [ -L "$paket" ]; then rm -f "$paket"; imza_hatasi "klasör yerine bağlantı var"; fi
    [ -f "$paket/SHA256SUMS" ] || imza_hatasi "özet listesi yok"
    if [ "$YENI" = "$SURUM_100" ] && [ "$(sha256sum < "$paket/SHA256SUMS" | cut -c1-64)" = "$SURUM_100_OZET" ]; then
        sonuc="Paket, yayımlanan 1.0.0 paketiyle aynı."
    else
        command -v openssl >/dev/null 2>&1 \
            || error "OpenSSL bulunamadı; paket imzası denetlenemiyor. Kurulu uygulamaya ve verilere dokunulmadı. Ubuntu'da 'sudo apt install openssl' ile kurup komutu yeniden çalıştırın."
        [ -f "$paket/SHA256SUMS.sig" ] || imza_hatasi "imza yok"
        if ed25519_anahtari "$PAKET_ACIK_ANAHTAR"; then
            anahtar=$PAKET_ACIK_ANAHTAR
            sonuc="Paketin ÇOLBAN imzası doğrulandı."
        else
            anahtar=$(sed -n "s/^PAKET_ACIK_ANAHTAR='\(.*\)'\$/\1/p" "$paket/demo-kur.sh")
            ed25519_anahtari "$anahtar" || imza_hatasi "imza anahtarı yok"
            sonuc="Paketin imzası ve özetleri birbirini tutuyor; yayıncısı ayrıca doğrulanmadı."
        fi
        printf '%s\n' '-----BEGIN PUBLIC KEY-----' "$anahtar" '-----END PUBLIC KEY-----' > "$WORK_DIR/imza-acik" \
            || error "Dosya yazılamadı: $WORK_DIR/imza-acik. Disk alanını ve yazma iznini kontrol edip komutu yeniden çalıştırın."
        openssl pkeyutl -verify -pubin -inkey "$WORK_DIR/imza-acik" -rawin -in "$paket/SHA256SUMS" \
            -sigfile "$paket/SHA256SUMS.sig" >/dev/null 2>&1 || imza_hatasi "imza tutmuyor"
        rm -f "$WORK_DIR/imza-acik"
    fi
    for dosya in image.tar demo-kur.sh demo_identity.py; do
        grep -Eq "^[0-9a-f]{64}  $dosya\$" "$paket/SHA256SUMS" || imza_hatasi "$dosya özet listesinde yok"
    done
    (cd "$paket" && sha256sum -c --quiet SHA256SUMS >/dev/null 2>&1) || imza_hatasi "dosya özetleri tutmuyor"
    # sha256sum listede olmayan dosyayı görmez; Python ise betiğin yanındaki json.py gibi bir dosyayı çalıştırır.
    cut -c67- "$paket/SHA256SUMS" > "$WORK_DIR/imzali-dosyalar"
    fazla=$(cd "$paket" && find . ! -type d \( -name '*.py' -o -name '*.pyc' -o -name '*.so' \) | sed 's|^\./||' \
        | grep -Fxv -f "$WORK_DIR/imzali-dosyalar" || true)
    rm -f "$WORK_DIR/imzali-dosyalar"
    [ -z "$fazla" ] || imza_hatasi "listede olmayan dosya: $(printf '%s\n' "$fazla" | head -n 1)"
    echo "$sonuc"
}

# --- Verilerin yeni sürümle denetimi ---

# Denetim çıktısını okur: her kayıt "ok" ise 0; değilse okunamayan dosyaları yazar.
# shellcheck disable=SC2016  # Python kodu; kabuk değişkeni içermez
DENETIM_OKU='
import json, sys
TUR = {"project": "Proje", "cameras": "Kamera listesi", "camera_ids": "Kamera kimlikleri",
       "identity": "Kullanıcılar", "licence": "Lisans", "mode": "Çalışma modu", "model": "Model",
       "results": "Sonuç veritabanı", "calibration": "Kalibrasyon", "audit": "Denetim kayıtları",
       "save_requests": "Kaydetme kayıtları"}
try:
    kayitlar = json.loads(sys.stdin.read())
    if not isinstance(kayitlar, list):
        raise ValueError
    kotu = [(k["kind"], k["path"]) for k in kayitlar if k["verdict"] != "ok"]
except (ValueError, KeyError, TypeError):
    sys.exit(2)
for tur, yol in kotu:
    print("  - " + TUR.get(tur, "Veri") + ": " + yol)
sys.exit(1 if kotu else 0)
'

# Yalnız paket_dogrula geçtikten sonra çağrılır. Yeni sürümün imajı verileri salt okunur açar.
# Çalışan sürüm bu sırada durdurulmaz; tek bir kayıt bile okunamazsa yükseltme başlamaz. Çalışan sürüm o an yazıyorsa okuma yanılabilir: üç kez denenir.
veri_denetle() {
    birim_oku
    if [ "$BIRIM_VAR" = 0 ]; then return 0; fi
    echo "Verilerinizin yeni sürümle okunabildiği denetleniyor (birkaç dakika sürebilir; verileriniz değişmez) ..."
    yeni_imaj=$(docker load -i "$TARGET_FOLDER/$YENI/image.tar" 2>/dev/null | sed -n 's/^Loaded image: //p' | tail -n 1)
    [ -n "$yeni_imaj" ] || error "Yeni sürümün imajı yüklenemedi; hiçbir şey değiştirilmedi. Docker disk alanını kontrol edip komutu yeniden çalıştırın. Sorun sürerse $DESTEK adresine yazın."
    deneme=1
    while :; do
        denetim=$(docker run --rm --pull never --network none --read-only -v /tmp \
            --cap-drop ALL --security-opt no-new-privileges \
            --mount "type=volume,source=$AD-data,target=/var/lib/vision-runtime,readonly,volume-nocopy" \
            "$yeni_imaj" --check-upgrade-data </dev/null 2>/dev/null) || true
        denetim_kod=0
        okunamayan=$(printf '%s\n' "$denetim" | python3 -c "$DENETIM_OKU") || denetim_kod=$?
        if [ "$denetim_kod" = 0 ]; then
            echo "Verileriniz yeni sürümle okunabiliyor."
            return 0
        fi
        if [ "$deneme" -ge 3 ]; then break; fi
        deneme=$((deneme + 1))
        sleep "${HEZARFEN_KUR_BEKLE:-3}"
    done
    if [ "$denetim_kod" = 1 ]; then
        echo "Yeni sürümün okuyamadığı veriler:" >&2
        printf '%s\n' "$okunamayan" >&2
        error "Yükseltme başlatılmadı; hiçbir şey değiştirilmedi. Projeyi kurulu sürümde açıp yeniden kaydedin ya da bu listeyi $DESTEK adresine gönderin, sonra komutu yeniden çalıştırın."
    fi
    error "Verilerin denetimi çalıştırılamadı; hiçbir şey değiştirilmedi. Komutu yeniden çalıştırın. Sorun sürerse $DESTEK adresine yazın."
}

# --- Yedek ---

# Veri birimini salt okunur bağlayan, ağsız ve yetkisi kısıtlı yardımcı: yardimci KOMUT ARGÜMAN...
yardimci() {
    yardimci_komut=$1; shift
    docker run --rm --pull never --network none --read-only \
        --cap-drop ALL --cap-add DAC_READ_SEARCH --security-opt no-new-privileges --user 0 \
        --mount "type=volume,source=$AD-data,target=/veri,readonly,volume-nocopy" \
        --entrypoint "$yardimci_komut" "$YEDEK_IMAJ" "$@" </dev/null
}

# Yedek alınırken uygulama kapalıdır. Arşiv, yedekleme kılavuzundaki adlar ve biçimle yazılır.
# Bir adım başarısız olursa betik durur; çıkış temizliği eski kapsayıcıları yeniden başlatır.
yedek_al() {
    YEDEK=""
    birim_oku
    if [ "$BIRIM_VAR" = 0 ]; then
        if [ -n "$KURULU" ]; then echo "Veri birimi ($AD-data) yok; yedek adımı atlanıyor."; fi
        return 0
    fi

    YEDEK_IMAJ=$(docker inspect --type container -f '{{.Image}}' "$AD" 2>/dev/null || true)
    if [ -z "$YEDEK_IMAJ" ]; then
        YEDEK_IMAJ=$(docker images --format '{{.Repository}}:{{.Tag}}' 2>/dev/null | grep '^vision/runtime:musteri-' | head -n 1 || true)
    fi
    if [ -z "$YEDEK_IMAJ" ]; then
        if [ -z "$KURULU" ]; then
            echo "UYARI: Önceki kurulumun verileri bulundu ($AD-data) ama yedeği alınamıyor; veriler yeni sürümle kullanılacak." >&2
            return 0
        fi
        error "Yedek alınamadı: kurulu sürümün imajı bulunamadı. Önce betiği --guncelle olmadan çalıştırıp kurulu sürümü başlatın, sonra yükseltmeyi yeniden deneyin."
    fi

    veri_kb=$(yardimci du -sk /veri 2>/dev/null | awk 'NR==1 {print $1}')
    case "$veri_kb" in
        ''|*[!0-9]*) error "Yedek alınamadı: verilerin boyutu ölçülemedi. Kurulu sürüm değiştirilmedi. Docker'ın çalıştığını kontrol edip komutu yeniden çalıştırın; sorun sürerse $DESTEK adresine yazın." ;;
    esac
    gerekli_kb=$((veri_kb + veri_kb / 50 + 1048576))
    bos_kb
    if [ "$BOS_KB" -lt "$gerekli_kb" ]; then
        error "Yedek için yer yok: $((gerekli_kb / 1048576 + 1)) GB gerekiyor, boş alan $((BOS_KB / 1048576)) GB ($TARGET_FOLDER). Kurulu sürüm değiştirilmedi. Yer açıp komutu yeniden çalıştırın."
    fi

    { mkdir -p "$YEDEK_KOK" && chmod 700 "$YEDEK_KOK"; } \
        || error "Yedek klasörü hazırlanamadı: $YEDEK_KOK. Kurulu sürüm değiştirilmedi. Yazma iznini kontrol edip komutu yeniden çalıştırın."
    rm -rf "$YEDEK_KOK"/.yarim-*
    YARIM_YOL=$(umask 077 && mktemp -d "$YEDEK_KOK/.yarim-XXXXXX") \
        || error "Yedek klasörüne yazılamadı: $YEDEK_KOK. Kurulu sürüm değiştirilmedi. Yazma iznini kontrol edip komutu yeniden çalıştırın."

    echo "Uygulama durduruluyor ..."
    for kapsayici in "$AD-ag" "$AD"; do
        if kapsayici_calisiyor "$kapsayici"; then
            DURAN="$kapsayici $DURAN"
            docker stop -t 30 "$kapsayici" >/dev/null \
                || error "Uygulama durdurulamadı ($kapsayici); yükseltme yapılmadı. 'docker ps' çıktısını kontrol edip komutu yeniden çalıştırın."
        fi
    done

    echo "Verilerin yedeği alınıyor ..."
    arsiv="$YARIM_YOL/istasyon-verisi.tar.gz"
    if ! (umask 077 && yardimci tar --numeric-owner -C /veri -czf - . > "$arsiv") \
        || ! tar -tzf "$arsiv" >/dev/null 2>&1 \
        || ! (cd "$YARIM_YOL" && umask 077 && sha256sum istasyon-verisi.tar.gz > istasyon-verisi.tar.gz.sha256); then
        error "Yedek alınamadı; yükseltme yapılmadı. Disk alanını kontrol edip komutu yeniden çalıştırın; sorun sürerse $DESTEK adresine yazın."
    fi
    sync "$arsiv" 2>/dev/null || true
    YEDEK="$YEDEK_KOK/$1_$(date +%Y%m%d-%H%M%S)"
    if [ -e "$YEDEK" ]; then YEDEK="$YEDEK-$$"; fi
    mv "$YARIM_YOL" "$YEDEK" \
        || error "Yedek kaydedilemedi: $YEDEK; yükseltme yapılmadı. Yazma iznini kontrol edip komutu yeniden çalıştırın."
    YARIM_YOL=""
    echo "Yedek alındı: $YEDEK"
}

# Kurulu lisansın bağlı olduğu bilgisayar kimliğini yeni pakete kopyalar; yeni demo-kur.sh onu doğrular.
kimlik_tasi() {
    if [ -n "${HEZARFEN_DEMO_IDENTITY:-}" ] || [ -z "$KURULU" ]; then return 0; fi
    eski_kimlik="$TARGET_FOLDER/$KURULU/host-identity.json"
    yeni_kimlik="$TARGET_FOLDER/$YENI/host-identity.json"
    if [ ! -f "$eski_kimlik" ] \
        || ! { cp "$eski_kimlik" "$yeni_kimlik.tmp" && chmod 0444 "$yeni_kimlik.tmp" && mv -f "$yeni_kimlik.tmp" "$yeni_kimlik"; } 2>/dev/null; then
        rm -f "$yeni_kimlik.tmp" 2>/dev/null || true
        echo "UYARI: Bilgisayar kimliği dosyası taşınamadı; kurulum onu yeniden oluşturacak. Açılışta lisans uyarısı görürseniz $DESTEK adresine yazın." >&2
    fi
}

# --- Çalıştırma ve temizlik ---

# demo-kur.sh'ı çalıştırır, çıkış kodunu KOD'a yazar. Başarılıysa işaret bu sürüme döner.
# Girdi kapalıdır: betik boru ile çalışırken alt komutlar betiğin kalanını okuyamaz.
demo_kur() {
    cd "$TARGET_FOLDER/$1"
    KOD=0
    if [ "$AG" = 1 ]; then
        atomik_yaz "$ERISIM" "$PORT" ag
        echo "Kurulum başlatılıyor: sh demo-kur.sh --ag $PORT"
        sh demo-kur.sh --ag "$PORT" </dev/null || KOD=$?
    else
        atomik_yaz "$ERISIM" "$PORT" yerel
        echo "Kurulum başlatılıyor: sh demo-kur.sh $PORT"
        sh demo-kur.sh "$PORT" </dev/null || KOD=$?
    fi
    if [ "$KOD" -eq 0 ]; then
        atomik_yaz "$MARKER" "$1.tar.gz"
        rm -f "$ERISIM"
    fi
}

# Yalnız hedef klasörün doğrudan altındaki, adı paket desenine uyan gerçek klasörü siler.
paket_sil() {
    if [ -z "$1" ] || [ "$1" = "$2" ] || ! paket_adi_gecerli "$1"; then return 0; fi
    silinecek="$TARGET_FOLDER/$1"
    if [ ! -d "$silinecek" ] || [ -L "$silinecek" ]; then return 0; fi
    case "${HEZARFEN_DEMO_IDENTITY:-}" in
        "$silinecek"/*) echo "Eski sürüm klasörü silinmedi; bilgisayar kimliği dosyanız orada: $silinecek"; return 0 ;;
    esac
    if rm -rf "$silinecek" 2>/dev/null; then
        echo "Eski sürüm klasörü silindi: $silinecek"
    else
        echo "UYARI: Eski sürüm klasörü tümüyle silinemedi: $silinecek. Uygulama çalışıyor; klasörü daha sonra yönetici olarak silebilirsiniz." >&2
    fi
}

# Bitmemiş yükseltmenin kaydını okur. Yeni sürüm verilere hiç dokunmadıysa kayıt geçersizdir.
yarim_oku() {
    YARIM=$(satir "$DURUM" 1)
    YARIM_YEDEK=$(satir "$DURUM" 3)
    if [ -z "$YARIM" ]; then return 0; fi
    yarim_id=$(satir "$DURUM" 2)
    birim_oku
    if ! paket_adi_gecerli "$YARIM" || [ "$BIRIM_VAR" = 0 ]; then
        :
    elif [ "$YARIM" = "$ISARET" ]; then
        paket_sil "$(satir "$DURUM" 4)" "$ISARET"
    elif [ -n "$yarim_id" ] && [ "$yarim_id" = "$(kapsayici_id "$AD")" ]; then
        rm -f "$ERISIM"
    else
        return 0
    fi
    YARIM=""
    YARIM_YEDEK=""
    rm -f "$DURUM"
}

yedek_yeri() {
    if [ -n "$1" ]; then echo "Yükseltme öncesi verilerinizin yedeği: $1" >&2; fi
}

# Çıkışta (hata ve Ctrl+C dahil) çalışır. Kapsayıcı kimliği değişmediyse yeni sürüm hiç
# başlamamıştır; durdurulan eski kapsayıcı yeniden başlatılır. Yeni sürüm başladıysa eskisi AÇILMAZ.
# shellcheck disable=SC2317  # trap ile çağrılır
cikis_temizligi() {
    cikis=$?
    trap - EXIT INT TERM HUP
    if [ -n "$YARIM_YOL" ]; then rm -rf "$YARIM_YOL"; fi
    if [ "$cikis" -eq 0 ] || [ "$BITTI" = 1 ]; then exit "$cikis"; fi

    dokunulmadi=0
    if [ "$TEKRAR" = 0 ] && docker info >/dev/null 2>&1 && [ "$(kapsayici_id "$AD")" = "$ESKI_ID" ]; then
        dokunulmadi=1
        if [ "$DURUM_YAZILDI" = 1 ]; then
            rm -f "$ERISIM"
            if [ -n "$YARIM" ]; then
                atomik_yaz "$DURUM" "$YARIM" - "$YARIM_YEDEK" "$KURULU"
            else
                rm -f "$DURUM"
            fi
        fi
        for kapsayici in $DURAN; do
            if docker start "$kapsayici" >/dev/null; then
                echo "Önceki sürüm yeniden başlatıldı: $kapsayici" >&2
            else
                echo "UYARI: Önceki sürüm başlatılamadı. Şu komutu çalıştırın: docker start $kapsayici" >&2
            fi
        done
    fi
    if [ "$DURUM_YAZILDI" = 1 ] || [ -n "$YEDEK" ]; then
        if [ "$dokunulmadi" = 1 ]; then
            echo "Yükseltme yapılmadı; yeni sürüm verilerinize dokunmadı." >&2
        else
            echo "Yükseltme tamamlanamadı. Eski sürüm klasörü ve yedek duruyor; eski sürüm yeni verilerle kendiliğinden açılmaz." >&2
        fi
        yedek_yeri "$YEDEK"
        echo "Yeniden denemek için: $(yukseltme_komutu)" >&2
        echo "Sorun sürerse $DESTEK adresine yazın." >&2
    fi
    exit "$cikis"
}

# --- Ana akış ---
# Gövde fonksiyon içindedir: boru ile yarım inen betik hiçbir şey çalıştırmaz.
main() {

SURUM_TAG=""
PORT=""
GUNCELLE=0
TARGET_FOLDER="$HOME/hezarfen"

while [ $# -gt 0 ]; do
    case "$1" in
        --guncelle) GUNCELLE=1 ;;
        --surum)
            [ $# -ge 2 ] || error "--surum seçeneği bir değer istiyor (örn. v1.1.2-443114cc). Komutu düzeltip yeniden çalıştırın."
            SURUM_TAG=$2; shift ;;
        --port)
            [ $# -ge 2 ] || error "--port seçeneği bir değer istiyor (1-65535 arası tam sayı). Komutu düzeltip yeniden çalıştırın."
            port_gecerli "$2" || error "Port geçersiz: '$2'. 1-65535 arası bir tam sayı girin."
            PORT=$2; shift ;;
        --klasor)
            [ $# -ge 2 ] || error "--klasor seçeneği bir değer istiyor (var olan bir klasör yolu). Komutu düzeltip yeniden çalıştırın."
            TARGET_FOLDER=$2; shift ;;
        -h|--help) usage; exit 0 ;;
        *) error "Bilinmeyen seçenek: $1. Yardım için --help kullanın." ;;
    esac
    shift
done

# a. İşletim sistemi denetimi
UNAME_S=${HEZARFEN_KUR_UNAME:-$(uname -s)}
[ "$UNAME_S" = "Linux" ] || error "Bu betik yalnız Linux üzerinde çalışır. Ubuntu kurun ya da Windows 11 üzerinde WSL2 ile Ubuntu kullanın."

# WSL1 denetimi: WSL2 çekirdeği "microsoft-standard-WSL2" yazar, WSL1 yazmaz.
PROC_VERSION=${HEZARFEN_KUR_PROC_VERSION:-/proc/version}
if [ -r "$PROC_VERSION" ] && grep -qi microsoft "$PROC_VERSION"; then
    if ! grep -qi wsl2 "$PROC_VERSION"; then
        error "WSL1 algılandı, WSL2 gerekli. Windows PowerShell'de 'wsl --set-version Ubuntu 2' komutunu çalıştırın, bitince kurulumu WSL2 içinde yeniden çalıştırın."
    fi
fi

# b. Docker denetimi (kur.sh hiç sudo çalıştırmaz)
command -v docker >/dev/null 2>&1 || error 'Docker bulunamadı. Docker Engine (Ubuntu) veya Docker Desktop + WSL2 (Windows) kurun.'
if ! docker info >/dev/null 2>&1; then
    error "Docker çalışmıyor ya da bu kullanıcının erişimi yok. Docker Desktop'u başlatın veya 'sudo systemctl start docker' komutunu çalıştırın; erişim için kullanıcınızı docker grubuna ekleyin ('sudo usermod -aG docker \$USER'), oturumu kapatıp açıp yeniden deneyin."
fi

# c. Gerekli araçlar
command -v python3 >/dev/null 2>&1 || error 'Python 3 bulunamadı. Ubuntu ortamında python3 paketini kurup betiği yeniden çalıştırın.'
for tool in curl sha256sum tar cat; do
    command -v "$tool" >/dev/null 2>&1 || error "$tool bulunamadı. Ubuntu'da 'sudo apt install $tool' ile kurup komutu yeniden çalıştırın."
done

# d. Hedef klasör ve çalışma klasörü
mkdir -p "$TARGET_FOLDER" || error "Hedef klasör oluşturulamadı: $TARGET_FOLDER. Yazma iznini kontrol edin veya --klasor ile başka bir yol seçin."
TARGET_FOLDER=$(cd "$TARGET_FOLDER" && pwd) || error "Hedef klasör açılamadı. İznini kontrol edin veya --klasor ile başka bir yol seçin."
WORK_DIR="$TARGET_FOLDER/.indirme"
mkdir -p "$WORK_DIR" || error "İndirme klasörü oluşturulamadı: $WORK_DIR. Yazma iznini kontrol edin veya --klasor ile başka bir yol seçin."
MARKER="$WORK_DIR/acildi"
ACILAN="$WORK_DIR/acilan"
ERISIM="$WORK_DIR/erisim"
DURUM="$WORK_DIR/yukseltme"
YEDEK_KOK="$TARGET_FOLDER/yedek"
MIN_GB=${HEZARFEN_KUR_MIN_GB:-40}
AD=${HEZARFEN_DEMO_NAME:-hezarfen-demo}

# e. İndirme adresi
BASE_URL=${HEZARFEN_KUR_URL:-}
if [ -z "$BASE_URL" ]; then
    if [ -z "$SURUM_TAG" ]; then
        BASE_URL="$SURUM_ADRES/latest/download"
    else
        BASE_URL="$SURUM_ADRES/download/$SURUM_TAG"
    fi
fi

# f. Kurulu sürüm: önce işaret; işaret yoksa klasörler ve Docker'daki izler.
ISARET=$(satir "$MARKER" 1)
ISARET=${ISARET%.tar.gz}
paket_adi_gecerli "$ISARET" || ISARET=""
KURULU=$ISARET
yarim_oku

if [ -z "$KURULU" ]; then
    son_acilan=$(satir "$ACILAN" 1)
    if [ -n "$son_acilan" ] && [ -d "$TARGET_FOLDER/$son_acilan" ]; then
        # Bu betiğin başlattığı ilk kurulum yarıda kalmış; demo-kur.sh denendiyse kurulu sayılır.
        if [ -f "$ERISIM" ]; then KURULU=$son_acilan; fi
    else
        aday=""
        sayi=0
        for klasor in "$TARGET_FOLDER"/hezarfen-musteri-*; do
            if [ -f "$klasor/demo-kur.sh" ] && paket_adi_gecerli "${klasor##*/}"; then
                aday=${klasor##*/}
                sayi=$((sayi + 1))
            fi
        done
        if [ "$sayi" -gt 1 ]; then
            error "$TARGET_FOLDER içinde birden fazla sürüm klasörü var ve hangisinin kurulu olduğu belli değil. Kullanmadığınız hezarfen-musteri-... klasörünü başka bir yere taşıyıp komutu yeniden çalıştırın (yedek klasörüne dokunmayın)."
        fi
        if [ "$sayi" -eq 1 ]; then
            birim_oku
            if [ "$BIRIM_VAR" = 1 ] || [ -n "$(kapsayici_id "$AD")" ]; then KURULU=$aday; fi
        fi
    fi
fi

# g. Kurulu sürüm var ve yükseltme istenmedi: sürüm değişmez.
if [ "$GUNCELLE" = 0 ] && [ -n "$KURULU" ]; then
    if [ -n "$YARIM" ]; then
        yedek_yeri "$YARIM_YEDEK"
        error "Yarıda kalmış bir yükseltme var ($YARIM). Verileriniz yeni sürümle açılmış olabileceği için eski sürüm başlatılmadı. Yükseltmeyi sürdürmek için şunu çalıştırın: $(yukseltme_komutu)"
    fi
    if [ ! -f "$TARGET_FOLDER/$KURULU/demo-kur.sh" ]; then
        error "Kurulu sürümün klasörü eksik: $TARGET_FOLDER/$KURULU. Verileriniz Docker içinde duruyor. En son sürümle onarmak için şunu çalıştırın: $(yukseltme_komutu)"
    fi
    bildir=""
    if curl -fsSL --connect-timeout 10 --max-time 20 -o "$WORK_DIR/SURUM.yeni" "$BASE_URL/SURUM" 2>/dev/null \
        && surum_oku "$WORK_DIR/SURUM.yeni"; then
        if [ "$YENI" = "$KURULU" ]; then
            # İşareti olmayan klasörün eksiksiz açıldığı bilinmez; paket yeniden açılır.
            if [ -z "$ISARET" ]; then indir_ve_ac; paket_dogrula; fi
        elif [ "$(paket_tarihi "$YENI")" -ge "$(paket_tarihi "$KURULU")" ]; then
            bildir=$YENI
        fi
    else
        echo "Yeni sürüm olup olmadığı denetlenemedi (internet bağlantısı olmayabilir); kurulu sürümle devam ediliyor."
    fi
    rm -f "$WORK_DIR/SURUM.yeni"
    echo "Kurulum zaten tamamlanmış ($KURULU); kurulu sürüm yeniden başlatılıyor."
    erisim_bul
    demo_kur "$KURULU"
    if [ -n "$bildir" ]; then
        echo
        echo "Yeni bir sürüm var: $bildir (kurulu: $KURULU). Kurulu sürüm değiştirilmedi."
        lisans_notu
        echo "Yükseltmek için: $(yukseltme_komutu)"
    fi
    exit "$KOD"
fi

# h. İlk kurulum ya da yükseltme
surum_al
if [ -z "$KURULU" ]; then
    if [ "$GUNCELLE" = 1 ]; then
        echo "Bu klasörde kurulu sürüm bulunamadı ($TARGET_FOLDER); normal kurulum yapılıyor."
    elif [ -n "$(kapsayici_id "$AD")" ]; then
        error "Bu bilgisayarda Hezarfen zaten kurulu ama kurulum klasörü burada değil ($TARGET_FOLDER). Kurulumun klasörünü --klasor ile gösterin. Klasör artık yoksa verileri yedekleyip en son sürümü kurmak için şunu çalıştırın: $(yukseltme_komutu)"
    fi
elif [ -z "$YARIM" ] && [ "$YENI" = "$KURULU" ]; then
    echo "Hezarfen zaten güncel ($KURULU)."
    if [ -z "$ISARET" ] || [ ! -f "$TARGET_FOLDER/$KURULU/demo-kur.sh" ]; then indir_ve_ac; paket_dogrula; fi
    erisim_bul
    demo_kur "$KURULU"
    exit "$KOD"
else
    taban=${YARIM:-$KURULU}
    if [ "$YENI" = "$KURULU" ] || [ "$(paket_tarihi "$YENI")" -lt "$(paket_tarihi "$taban")" ]; then
        yedek_yeri "$YARIM_YEDEK"
        error "İstenen sürüm ($YENI) bu bilgisayardakinden ($taban) eski. Verileriniz eski sürümle güvenle açılamayacağı için hiçbir şey değiştirilmedi. Daha yeni bir sürüm seçin; yardım için $DESTEK adresine yazın."
    fi
    echo "Yükseltme: $KURULU -> $YENI"
    lisans_notu
    # İşareti silinmiş kurulumda eski sürüm, yeni klasör açılmadan önce kaydedilir.
    if [ -z "$ISARET" ]; then atomik_yaz "$MARKER" "$KURULU.tar.gz"; fi
fi

onceki_acilan=$(satir "$ACILAN" 1)
indir_ve_ac
paket_dogrula

# i. Buradan sonra çalışan uygulamaya dokunulur.
erisim_bul
ESKI_ID=$(kapsayici_id "$AD")
YEDEK=""
YARIM_YOL=""
DURAN=""
TEKRAR=0
DURUM_YAZILDI=0
BITTI=0
trap cikis_temizligi EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
trap 'exit 129' HUP

if [ -n "$YARIM" ] && [ "$YARIM" = "$YENI" ]; then
    TEKRAR=1
    DURUM_YAZILDI=1
    YEDEK=$YARIM_YEDEK
    echo "Yarıda kalan yükseltme sürdürülüyor; ilk denemede alınan yedek kullanılacak${YEDEK:+: $YEDEK}"
else
    veri_denetle
    yedek_al "${YARIM:-${KURULU:-onceki}}"
    if [ -n "$KURULU" ]; then
        # Önceki yükseltme de yarım kaldıysa kimlik yazılmaz: veri zaten yeni sürümle açılmış olabilir.
        kayit_id=$ESKI_ID
        if [ -n "$YARIM" ]; then kayit_id=-; fi
        DURUM_YAZILDI=1
        atomik_yaz "$DURUM" "$YENI" "$kayit_id" "$YEDEK" "$KURULU"
    fi
fi
kimlik_tasi

demo_kur "$YENI"
if [ "$KOD" -ne 0 ]; then exit "$KOD"; fi
BITTI=1

for klasor in "$KURULU" "$YARIM" "$onceki_acilan"; do
    paket_sil "$klasor" "$YENI"
done
rm -f "$DURUM"
if [ -n "$KURULU" ]; then
    echo "Yükseltme tamamlandı: $YENI"
    if [ -n "$YEDEK" ]; then
        echo "Yükseltme öncesi yedek: $YEDEK"
        echo "Yedek parola özetlerini ve lisansı içerir; başkasıyla paylaşmayın."
    fi
fi
}

main "$@"; exit $?
