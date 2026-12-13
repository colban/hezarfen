#!/bin/sh
# HEZARFEN kaldırma betiği: seçenekleri paketteki demo-kaldir.sh betiğine olduğu gibi iletir.
# Kullanım: sh kaldir.sh [--klasor ~/hezarfen] [--veri-sil] [--imaj] [--kimlik-koru]
# Boru ile de çalışır:
#   curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kaldir.sh | sh -s -- --veri-sil
set -eu

usage() {
    cat <<'EOF'
Kullanım: sh kaldir.sh [SEÇENEKLER]

Seçenekler:
  --klasor DIR     Kurulum klasörü (varsayılan: ~/hezarfen).
  --veri-sil       Projeleri, kullanıcıları ve lisansı kalıcı olarak siler.
  --imaj           Uygulama imajlarını da siler.
  --kimlik-koru    Bilgisayar kimliği dosyasını silmez.
  -h, --help       Bu yardımı gösterir.

Boru ile kullanım:
  curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kaldir.sh | sh -s -- --veri-sil
EOF
}

error() {
    echo "HATA: $1" >&2
    exit 1
}

TARGET_FOLDER="$HOME/hezarfen"

# demo-kaldir.sh'a iletilecek seçenekler burada, arada boşlukla biriktirilir.
# Değerler sabit ve boşluksuz olduğu için aşağıda sözcüklere ayırmak güvenlidir.
ILET=""

while [ $# -gt 0 ]; do
    case "$1" in
        --klasor)
            [ $# -ge 2 ] || error "--klasor seçeneği bir değer istiyor (var olan bir klasör yolu). Komutu düzeltip yeniden çalıştırın."
            TARGET_FOLDER=$2
            shift ;;
        --veri-sil|--imaj|--kimlik-koru)
            ILET="$ILET $1" ;;
        -h|--help) usage; exit 0 ;;
        *) error "Bilinmeyen seçenek: $1. Yalnız --klasor, --veri-sil, --imaj ve --kimlik-koru kullanılabilir." ;;
    esac
    shift
done

# demo-kaldir.sh, kurulum klasörünün kökünde ya da bir alt klasöründe olabilir.
if [ ! -d "$TARGET_FOLDER" ]; then
    error "$TARGET_FOLDER klasörü bulunamadı. Kurulumu başka bir klasöre yaptıysanız --klasor seçeneği ile gösterin (örn. --klasor ~/hezarfen)."
fi

KALDIR_SCRIPT=""
KALDIR_COUNT=0
for cand in "$TARGET_FOLDER"/demo-kaldir.sh "$TARGET_FOLDER"/*/demo-kaldir.sh; do
    [ -f "$cand" ] || continue
    case "$cand" in
        "$TARGET_FOLDER"/\.[!.]*) continue ;;
    esac
    KALDIR_SCRIPT=$cand
    KALDIR_COUNT=$((KALDIR_COUNT + 1))
done

if [ "$KALDIR_COUNT" -eq 0 ]; then
    error "$TARGET_FOLDER klasöründe (veya bir alt klasöründe) demo-kaldir.sh bulunamadı. Başka bir klasöre kurduysanız --klasor seçeneği ile gösterin."
fi
if [ "$KALDIR_COUNT" -gt 1 ]; then
    error "$TARGET_FOLDER içinde birden fazla demo-kaldir.sh bulundu ($KALDIR_COUNT adet). Klasörü temizleyip komutu yeniden çalıştırın."
fi

# Seçenekleri ayrı argümanlar olarak yeniden kur (tek birleşik string DEĞİL).
# shellcheck disable=SC2086  # ILET yalnızca sabit, boşluksuz seçenek adları içerir.
set -- $ILET

cd "$(dirname "$KALDIR_SCRIPT")"
sh demo-kaldir.sh "$@"

# Eski paketlerdeki demo-kaldir.sh, --imaj ile yalnız demo-* imajlarını siler;
# müşteri imajı (vision/runtime:musteri-*) burada silinir.
case " $ILET " in
    *" --imaj "*)
        kalan=$(docker images --format '{{.Repository}}:{{.Tag}}' 2>/dev/null | grep '^vision/runtime:musteri-' || true)
        for t in $kalan; do
            docker rmi "$t" >/dev/null 2>&1 || error "Uygulama imajı silinemedi ($t). Bu imajı kullanan başka bir kapsayıcı varsa önce onu durdurun, sonra komutu yeniden çalıştırın."
            echo "Uygulama imajı silindi: $t"
        done ;;
esac
