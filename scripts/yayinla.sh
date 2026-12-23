#!/bin/bash
# Yayın hazırlığı (yalnız ÇOLBAN personeli): Paketi parçalara ayırır ve yayın varlıklarını hazırlar.
# Kullanım: bash yayinla.sh <paket.tar.gz> <tag> [--cikti DIR]
# Bu betik gh komutunu asla kendisi çalıştırmaz; yalnızca çalıştırılacak komutu yazdırır.
set -eu

usage() {
    echo "Kullanım: bash yayinla.sh <paket.tar.gz> <tag> [--cikti DIR]" >&2
    echo "Örnek: bash yayinla.sh hezarfen-musteri-2026-12-23-e4fb32a6.tar.gz v1.1.0-e4fb32a6" >&2
}

if [ $# -lt 2 ]; then
    echo "HATA: Eksik argüman. Paket dosyası ve etiket (tag) birlikte verilmelidir." >&2
    usage
    exit 1
fi

paket=$1
tag_arg=$2
shift 2

cikti_dir=""
while [ $# -gt 0 ]; do
    case "$1" in
        --cikti)
            [ $# -ge 2 ] || { echo "HATA: --cikti bir dizin yolu istiyor." >&2; exit 1; }
            cikti_dir=$2; shift ;;
        -h|--help) usage; exit 0 ;;
        *) echo "HATA: Bilinmeyen seçenek: $1" >&2; usage; exit 1 ;;
    esac
    shift
done

basename_paket=$(basename "$paket")

# --- Doğrulamalar ---
if [ ! -f "$paket" ]; then
    echo "HATA: Paket dosyası bulunamadı: $paket" >&2; exit 1
fi
case "$basename_paket" in
    hezarfen-musteri-*) ;;
    *) echo "HATA: Paket adı 'hezarfen-musteri-' ile başlamalıdır (bulunan: $basename_paket). İç demo paketleri (hezarfen-demo-...) müşteriye yayınlanmaz." >&2; exit 1 ;;
esac
case "$basename_paket" in
    *.tar.gz) ;;
    *) echo "HATA: Paket '.tar.gz' ile bitmelidir (bulunan: $basename_paket)." >&2; exit 1 ;;
esac
if [ ! -f "${paket}.sha256" ]; then
    echo "HATA: Paketin özet dosyası yok: ${paket}.sha256. Paket ile aynı dizinde olmalıdır; paketlemeyi yeniden çalıştırın." >&2; exit 1
fi
if ! printf '%s\n' "$tag_arg" | grep -Eq '^v[0-9]+\.[0-9]+\.[0-9]+-[0-9a-f]{8}$'; then
    echo "HATA: Etiket biçimi geçersiz: '$tag_arg'. Beklenen biçim: v1.1.0-e4fb32a6" >&2; exit 1
fi

# Özet dosyası tam olarak bu paketi (yolsuz adıyla) içermeli, sonra doğrulanmalı.
if ! grep -Eq "^[0-9a-f]{64}  ${basename_paket}\$" "${paket}.sha256"; then
    echo "HATA: ${paket}.sha256 içinde '${basename_paket}' satırı yok. Özet dosyasını yeniden üretin." >&2; exit 1
fi
if ! (cd "$(dirname "$paket")" && sha256sum -c --quiet "${basename_paket}.sha256"); then
    echo "HATA: Paket doğrulanamadı: $basename_paket. Paketi yeniden üretip tekrar deneyin." >&2; exit 1
fi

# --- Çıktı klasörü ---
if [ -z "$cikti_dir" ]; then
    cikti_dir="$(dirname "$paket")/yayin-$tag_arg"
fi
mkdir -p "$cikti_dir"

# --- Parçalara ayır (part-aa, part-ab, ... harf sonekleri) ---
parca_boyut="${HEZARFEN_PARCA_BOYUT:-1900M}"
rm -f "$cikti_dir/$basename_paket.part-"*
split -b "$parca_boyut" -a 2 "$paket" "$cikti_dir/$basename_paket.part-"

# --- Özet dosyasını varlık listesinden ÖNCE kopyala ---
if [ "${paket}.sha256" != "$cikti_dir/$basename_paket.sha256" ]; then
    cp "${paket}.sha256" "$cikti_dir/$basename_paket.sha256"
fi

# --- PARTS.sha256 ve SURUM ---
(cd "$cikti_dir" && sha256sum "$basename_paket".part-* > PARTS.sha256)
printf '%s\n' "$basename_paket" > "$cikti_dir/SURUM"

# Anahtar yazılmadan yayımlanan kur.sh, paketin yayıncısını doğrulayamaz.
if grep -q "^PAKET_ACIK_ANAHTAR='@@" "$(dirname "${BASH_SOURCE[0]}")/../kur.sh"; then
    echo "UYARI: kur.sh içindeki PAKET_ACIK_ANAHTAR boş. Yayından önce paketi imzalayan anahtarın açık yarısını yazıp kur.sh'ı ana dala gönderin; yoksa kur.sh yeniden imzalanmış sahte paketi ayırt edemez." >&2
fi

echo "Yayın dosyaları hazır: $cikti_dir"
echo ""
echo "Aşağıdaki komutu elle çalıştırın (bu betik gh komutunu ÇALIŞTIRMAZ):"
printf 'gh release create %s --repo colban/hezarfen --title "HEZARFEN %s" --notes "HEZARFEN %s kurulum paketi"' "$tag_arg" "$tag_arg" "$tag_arg"
for f in "$cikti_dir/$basename_paket".part-* "$cikti_dir/PARTS.sha256" "$cikti_dir/SURUM" "$cikti_dir/$basename_paket.sha256"; do
    printf " '%s'" "$f"
done
printf '\n'
