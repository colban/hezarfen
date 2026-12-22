#!/bin/sh
# HEZARFEN kaldırma betiği: seçenekleri paketteki demo-kaldir.sh betiğine olduğu gibi iletir.
# Kullanım: sh kaldir.sh [--klasor ~/hezarfen] [--veri-sil] [--imaj] [--kimlik-koru]
# Boru ile de çalışır:
#   curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kaldir.sh | sh -s -- --veri-sil
set -eu

PAKET_DESEN='hezarfen-musteri-[0-9]{4}-[0-9]{2}-[0-9]{2}-[0-9a-f]{8}'

usage() {
    cat <<'EOF'
Kullanım: sh kaldir.sh [SEÇENEKLER]

Seçenekler:
  --klasor DIR     Kurulum klasörü (varsayılan: ~/hezarfen).
  --veri-sil       Projeleri, kullanıcıları ve lisansı kalıcı olarak siler.
  --imaj           Uygulama imajlarını da siler.
  --kimlik-koru    Bilgisayar kimliği dosyasını silmez.
  -h, --help       Bu yardımı gösterir.

Yükseltme yedekleri (<klasör>/yedek) hiçbir seçenekle silinmez.

Boru ile kullanım:
  curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kaldir.sh | sh -s -- --veri-sil
EOF
}

error() {
    echo "HATA: $1" >&2
    exit 1
}

# Gövde fonksiyon içindedir: boru ile yarım inen betik hiçbir şey çalıştırmaz.
main() {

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

# Birden çok sürüm klasörü olabilir (yarıda kalmış yükseltme). Önce kur.sh'ın kurulu sürüm işareti,
# sonra son açılan paketin kaydı kullanılır; ikisi de yoksa tek klasör olmalıdır.
KALDIR_SCRIPT=""
for kayit in "$TARGET_FOLDER/.indirme/acildi" "$TARGET_FOLDER/.indirme/acilan"; do
    [ -f "$kayit" ] || continue
    paket=$(head -n 1 "$kayit")
    paket=${paket%.tar.gz}
    printf '%s\n' "$paket" | grep -Eq "^$PAKET_DESEN\$" || continue
    if [ -f "$TARGET_FOLDER/$paket/demo-kaldir.sh" ]; then
        KALDIR_SCRIPT="$TARGET_FOLDER/$paket/demo-kaldir.sh"
        break
    fi
done

if [ -z "$KALDIR_SCRIPT" ]; then
    KALDIR_COUNT=0
    for cand in "$TARGET_FOLDER"/demo-kaldir.sh "$TARGET_FOLDER"/*/demo-kaldir.sh; do
        [ -f "$cand" ] || continue
        KALDIR_SCRIPT=$cand
        KALDIR_COUNT=$((KALDIR_COUNT + 1))
    done
    if [ "$KALDIR_COUNT" -eq 0 ]; then
        error "$TARGET_FOLDER klasöründe (veya bir alt klasöründe) demo-kaldir.sh bulunamadı. Başka bir klasöre kurduysanız --klasor seçeneği ile gösterin."
    fi
    if [ "$KALDIR_COUNT" -gt 1 ]; then
        error "$TARGET_FOLDER içinde birden fazla sürüm klasörü var ($KALDIR_COUNT adet) ve hangisinin kurulu olduğu belli değil. Kullanmadığınız hezarfen-musteri-... klasörünü başka bir yere taşıyıp komutu yeniden çalıştırın (yedek klasörüne dokunmayın)."
    fi
fi
TARGET_FOLDER=$(cd "$TARGET_FOLDER" && pwd) || error "Kurulum klasörü açılamadı. İznini kontrol edip komutu yeniden çalıştırın."

# Seçenekleri ayrı argümanlar olarak yeniden kur (tek birleşik string DEĞİL).
# shellcheck disable=SC2086  # ILET yalnızca sabit, boşluksuz seçenek adları içerir.
set -- $ILET

(cd "$(dirname "$KALDIR_SCRIPT")" && sh demo-kaldir.sh "$@" </dev/null)

# Yarıda kalmış kurulumun port ve ağ kaydı artık geçersizdir.
rm -f "$TARGET_FOLDER/.indirme/erisim"

# Yarıda kalmış yükseltmenin klasöründe de bilgisayar kimliğinin bir kopyası olabilir.
case " $ILET " in
    *" --kimlik-koru "*) ;;
    *)
        for kimlik in "$TARGET_FOLDER"/hezarfen-musteri-*/host-identity.json; do
            [ -f "$kimlik" ] || continue
            rm -f "$kimlik" 2>/dev/null \
                || echo "UYARI: Bilgisayar kimliğinin kopyası silinemedi: $kimlik. Dosyayı yönetici olarak silebilirsiniz." >&2
        done ;;
esac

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

if [ -d "$TARGET_FOLDER/yedek" ]; then
    echo "Yükseltme yedekleri silinmedi: $TARGET_FOLDER/yedek"
    echo "Yedekler parola özetlerini ve lisansı içerir; gerekmiyorsa bu klasörü kendiniz silebilirsiniz."
fi
}

main "$@"; exit $?
