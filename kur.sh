#!/bin/sh
# HEZARFEN kurulum betiği: paketi indiren, doğrulayan, açan ve demo-kur.sh betiğini çalıştıran betik.
# Kullanım: sh kur.sh [--surum TAG] [--port 8080] [--klasor ~/hezarfen]
# Boru ile de çalışır: curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kur.sh | sh
set -eu

usage() {
    cat <<'EOF'
Kullanım: sh kur.sh [SEÇENEKLER]

Seçenekler:
  --surum TAG     Belirli bir sürümü kurar (örn. v1.0.0-abcdef12). Verilmezse en son sürüm kurulur.
  --port PORT     Uygulamanın portu (1-65535, varsayılan: 8080).
  --klasor DIR    Kurulum hedef klasörü (varsayılan: ~/hezarfen).
  -h, --help      Bu yardımı gösterir.

Örnek:
  curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kur.sh | sh
EOF
}

error() {
    echo "HATA: $1" >&2
    exit 1
}

SURUM_TAG=""
PORT=8080
TARGET_FOLDER="$HOME/hezarfen"

while [ $# -gt 0 ]; do
    case "$1" in
        --surum)
            [ $# -ge 2 ] || error "--surum seçeneği bir değer istiyor (örn. v1.0.0-abcdef12). Komutu düzeltip yeniden çalıştırın."
            SURUM_TAG=$2; shift ;;
        --port)
            [ $# -ge 2 ] || error "--port seçeneği bir değer istiyor (1-65535 arası tam sayı). Komutu düzeltip yeniden çalıştırın."
            PORT=$2; shift ;;
        --klasor)
            [ $# -ge 2 ] || error "--klasor seçeneği bir değer istiyor (var olan bir klasör yolu). Komutu düzeltip yeniden çalıştırın."
            TARGET_FOLDER=$2; shift ;;
        -h|--help) usage; exit 0 ;;
        *) error "Bilinmeyen seçenek: $1. Yardım için --help kullanın." ;;
    esac
    shift
done

# Port doğrulaması: 1-65535 arası tam sayı
case "$PORT" in
    ''|*[!0-9]*) error "Port geçersiz: '$PORT'. 1-65535 arası bir tam sayı girin." ;;
esac
if [ "$PORT" -lt 1 ] || [ "$PORT" -gt 65535 ]; then
    error "Port geçersiz: '$PORT'. 1-65535 arası bir tam sayı girin."
fi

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
WORK_DIR="$TARGET_FOLDER/.indirme"
mkdir -p "$WORK_DIR" || error "İndirme klasörü oluşturulamadı: $WORK_DIR. Yazma iznini kontrol edin veya --klasor ile başka bir yol seçin."
MARKER="$WORK_DIR/acildi"
MIN_GB=${HEZARFEN_KUR_MIN_GB:-40}

# e. İndirme adresi
BASE_URL=${HEZARFEN_KUR_URL:-}
if [ -z "$BASE_URL" ]; then
    if [ -z "$SURUM_TAG" ]; then
        BASE_URL="https://github.com/colban/hezarfen/releases/latest/download"
    else
        BASE_URL="https://github.com/colban/hezarfen/releases/download/$SURUM_TAG"
    fi
fi

# Kurulum klasöründe demo-kur.sh'ı hedef klasörde ya da bir alt klasörde arar (.indirme hariç).
find_kur_script() {
    KUR_SCRIPT=""
    KUR_COUNT=0
    for cand in "$TARGET_FOLDER"/demo-kur.sh "$TARGET_FOLDER"/*/demo-kur.sh; do
        [ -f "$cand" ] || continue
        case "$cand" in
            "$WORK_DIR"/*) continue ;;
        esac
        KUR_SCRIPT=$cand
        KUR_COUNT=$((KUR_COUNT + 1))
    done
}

# f-h. Aynı paket daha önce açıldıysa indirme/birleştirme/açma adımları atlanır.
if [ -f "$MARKER" ] && grep -Eq '^hezarfen-musteri-[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9a-f]{8}\.tar\.gz$' "$MARKER"; then
    MARKER_PKG=$(head -n 1 "$MARKER")
    find_kur_script
    if [ "$KUR_COUNT" -eq 0 ]; then
        error "$TARGET_FOLDER içinde demo-kur.sh bulunamadı. Klasörü silip kurulum komutunu yeniden çalıştırın."
    fi
    if [ "$KUR_COUNT" -gt 1 ]; then
        error "$TARGET_FOLDER içinde birden fazla demo-kur.sh bulundu. Klasörü temizleyip kurulum komutunu yeniden çalıştırın."
    fi
    echo "Kurulum zaten tamamlanmış ($MARKER_PKG); indirme ve açma adımları atlanıyor."
    cd "$(dirname "$KUR_SCRIPT")"
    exec sh demo-kur.sh "$PORT"
fi

# g. Disk alanı denetimi (paket zaten açılmışsa yukarıda atlanır)
BOS_KB=${HEZARFEN_KUR_BOS_KB:-}
if [ -z "$BOS_KB" ]; then
    BOS_KB=$(df -Pk "$TARGET_FOLDER" 2>/dev/null | awk 'NR==2 {print $4}')
fi
case "$BOS_KB" in
    ''|*[!0-9]*) error "Boş disk alanı ölçülemedi ($TARGET_FOLDER). 'df -Pk $TARGET_FOLDER' çıktısını kontrol edip komutu yeniden çalıştırın." ;;
esac
REQUIRED_KB=$((MIN_GB * 1024 * 1024))
if [ "$BOS_KB" -lt "$REQUIRED_KB" ]; then
    FREE_GB=$((BOS_KB / 1024 / 1024))
    error "Yetersiz disk alanı: en az ${MIN_GB} GB gerekiyor, boş alan ${FREE_GB} GB ($TARGET_FOLDER). Yer açın veya --klasor ile başka bir diskteki klasörü seçin."
fi

echo "Sürüm bilgisi alınıyor ..."
curl -fsSL --retry 5 -o "$WORK_DIR/SURUM" "$BASE_URL/SURUM" \
    || error "Sürüm bilgisi (SURUM) indirilemedi: $BASE_URL/SURUM. İnternet bağlantısını kontrol edip komutu yeniden çalıştırın."
curl -fsSL --retry 5 -o "$WORK_DIR/PARTS.sha256" "$BASE_URL/PARTS.sha256" \
    || error "Parça listesi (PARTS.sha256) indirilemedi: $BASE_URL/PARTS.sha256. İnternet bağlantısını kontrol edip komutu yeniden çalıştırın."

PACKAGE_NAME=$(head -n 1 "$WORK_DIR/SURUM")
echo "$PACKAGE_NAME" | grep -Eq '^hezarfen-musteri-[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9a-f]{8}(\.tar\.gz)?$' \
    || error "SURUM dosyasındaki paket adı geçersiz: '$PACKAGE_NAME'. Yayıncıdan doğru paketi isteyin."
case "$PACKAGE_NAME" in
    *.tar.gz) ;;
    *) PACKAGE_NAME="$PACKAGE_NAME.tar.gz" ;;
esac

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
            error "PARTS.sha256 içinde bozuk satır var. $WORK_DIR klasörünü boşaltıp komutu yeniden çalıştırın."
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
        cat "$WORK_DIR/$part" >> "$TMP_PKG"
    done < "$WORK_DIR/PARTS.sha256"
    mv "$TMP_PKG" "$FULL_PKG"

    if ! (cd "$WORK_DIR" && sha256sum -c --quiet "$PACKAGE_NAME.sha256"); then
        rm -f "$FULL_PKG"
        error "Birleştirilen paket doğrulanamadı: $PACKAGE_NAME. $WORK_DIR içindeki parçaları silip komutu yeniden çalıştırın."
    fi
    rm -f "$WORK_DIR/$PACKAGE_NAME.part-"*
    echo "Parçalar silindi (disk alanı kazanmak için)."
fi

# h. Arşivi aç
echo "Arşiv açılıyor ..."
tar -xzf "$FULL_PKG" -C "$TARGET_FOLDER" \
    || error "Arşiv açılamadı: $PACKAGE_NAME. $WORK_DIR içindeki dosyaları silip komutu yeniden çalıştırın."

find_kur_script
if [ "$KUR_COUNT" -eq 0 ]; then
    error "$TARGET_FOLDER içinde demo-kur.sh bulunamadı. Paket bozuk olabilir; klasörü silip kurulum komutunu yeniden çalıştırın."
fi
if [ "$KUR_COUNT" -gt 1 ]; then
    error "$TARGET_FOLDER içinde birden fazla demo-kur.sh bulundu ($KUR_COUNT adet). Klasörü temizleyip kurulum komutunu yeniden çalıştırın."
fi

printf '%s\n' "$PACKAGE_NAME" > "$MARKER"
rm -f "$FULL_PKG"
echo "Kurulum paketi silindi (disk alanı kazanmak için)."

# Kurulum betiğini çalıştır; çıkış kodu olduğu gibi aktarılır.
KUR_BASE=$(dirname "$KUR_SCRIPT")
cd "$KUR_BASE"
echo "Kurulum başlatılıyor: sh demo-kur.sh $PORT"
exec sh demo-kur.sh "$PORT"
