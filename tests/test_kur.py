"""hezarfen-kurulum betiklerinin uçtan uca testleri.

Testler gerçek docker/curl/gh çalıştırmaz: PATH'e sahte araçlar konur.
Gerçek sha256sum, tar ve split kullanılır.
"""

import atexit
import os
import re
import shutil
import subprocess
import tempfile
import textwrap
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
KUR_ASIL = REPO_ROOT / "kur.sh"
KALDIR = REPO_ROOT / "kaldir.sh"
YAYINLA = REPO_ROOT / "scripts" / "yayinla.sh"

PAKET = "hezarfen-musteri-2026-12-12-abcd1234.tar.gz"
TAG = "v1.0.0-abcd1234"

# Sahte curl: -C ve - ayrı argv olarak gelebilir, birleşik kısa seçenekler (-fsSL, -fL),
# --retry N ve -o DOSYA desteklenir. URL son seçenek olmayan argümandır.
FAKE_CURL = r"""#!/bin/bash
set -u
out=""
resume=0
url=""
while [ $# -gt 0 ]; do
  case "$1" in
    -o) out="$2"; shift 2; continue ;;
    -C) resume=1; shift 2; continue ;;
    --retry|--connect-timeout|--max-time) shift 2; continue ;;
    --retry=*) shift; continue ;;
    -C*) resume=1; shift; continue ;;
    --*) shift; continue ;;
    -*)
      # birleşik kısa seçenekler: -fsSL, -fL, -sS ...
      case "$1" in
        *C*) resume=1 ;;
      esac
      shift; continue ;;
    *) url="$1"; shift; continue ;;
  esac
done

fname=$(basename "$url")
printf '%s resume=%s\n' "$url" "$resume" >> "$FAKE_CURL_LOG"

if [ -n "${FAKE_CURL_KAPALI:-}" ]; then exit 6; fi

# URL -> yerel dosya eşlemesi
src=""
case "$url" in
  https://github.com/colban/hezarfen/releases/download/*)
    src="$FAKE_RELEASE_DIR/$fname" ;;
  https://github.com/colban/hezarfen/releases/latest/download/*)
    src="$FAKE_RELEASE_DIR/$fname" ;;
  http*://*) src="" ;;
  *) src="$url" ;;
esac
if [ -z "$src" ] && [ -n "${HEZARFEN_KUR_URL:-}" ]; then
  src="$FAKE_RELEASE_DIR/$fname"
fi

if [ -z "$out" ]; then
  if [ -z "$src" ] || [ ! -f "$src" ]; then exit 22; fi
  cat "$src"
  exit 0
fi

if [ -z "$src" ] || [ ! -f "$src" ]; then
  exit 22
fi

# Tek seferlik kesinti benzetimi: ilk yarıyı yaz, işaret dosyası bırak, 18 ile çık.
if [ "${FAKE_CURL_KES:-}" = "$fname" ] && [ ! -f "$FAKE_CURL_KES_FLAG" ]; then
  : > "$FAKE_CURL_KES_FLAG"
  size=$(wc -c < "$src")
  head -c $((size / 2)) "$src" > "$out"
  exit 18
fi

if [ "$resume" = "1" ] && [ -f "$out" ]; then
  have=$(wc -c < "$out")
  tail -c +$((have + 1)) "$src" >> "$out"
  exit 0
fi

cp "$src" "$out"
exit 0
"""

FAKE_DOCKER_INFO_OK = """#!/bin/sh
echo "docker $*" >> "$FAKE_DOCKER_LOG"
exit 0
"""

FAKE_DOCKER_INFO_FAIL = """#!/bin/sh
echo "docker $*" >> "$FAKE_DOCKER_LOG"
case "$1" in
  info) exit 1 ;;
esac
exit 0
"""

FAKE_GH = """#!/bin/sh
echo "gh $*" >> "$FAKE_GH_LOG"
exit 1
"""

# demo-kur.sh yerine geçen sahte betik: aldığı argümanı ve çalıştığı klasörü kaydeder.
STUB_KUR = textwrap.dedent(
    """\
    #!/bin/sh
    printf 'port=%s\\n' "$1" > "$KUR_STUB_LOG"
    printf 'cwd=%s\\n' "$PWD" >> "$KUR_STUB_LOG"
    echo "Hazır: tarayıcıda http://127.0.0.1:$1 adresini açın."
    """
)

STUB_KALDIR = textwrap.dedent(
    """\
    #!/bin/sh
    : > "$KAL_STUB_LOG"
    for a in "$@"; do
        printf '%s\\n' "$a" >> "$KAL_STUB_LOG"
    done
    """
)


def _write(path: Path, content: str, executable: bool = False) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    if executable:
        path.chmod(0o755)
    return path


# Paket imzası: her koşuda üretilen deneme anahtarları. kur.sh'ın kopyasına deneme açık anahtarı gömülür;
# asıl kur.sh'a yayın anahtarı yazılınca da testler aynı kalır.
ANAHTAR_DIZINI = Path(tempfile.mkdtemp(prefix="hezarfen-kur-test-"))
atexit.register(shutil.rmtree, ANAHTAR_DIZINI, ignore_errors=True)
YER_TUTUCU = "@@HEZARFEN_PAKET_ACIK_ANAHTAR@@"


def _anahtar(ad):
    """Ed25519 çifti üretir; (özel anahtar yolu, açık anahtarın base64 gövdesi)."""
    ozel = ANAHTAR_DIZINI / ad
    subprocess.run(["openssl", "genpkey", "-algorithm", "ed25519", "-out", str(ozel)], check=True)
    acik = subprocess.run(["openssl", "pkey", "-in", str(ozel), "-pubout"], capture_output=True, text=True, check=True)
    return ozel, acik.stdout.splitlines()[1]


YAYINCI = _anahtar("yayinci.key")
SALDIRGAN = _anahtar("saldirgan.key")


def _kur_kopyasi(ad, acik_anahtar, yuz_ozet=None):
    """kur.sh'ın yalnız güven sabitleri değiştirilmiş kopyası."""
    metin, n = re.subn(r"(?m)^(PAKET_ACIK_ANAHTAR=)'.*'$", rf"\1'{acik_anahtar}'", KUR_ASIL.read_text())
    assert n <= 1
    if yuz_ozet:
        metin, n = re.subn(r"(?m)^(SURUM_100_OZET=)'[0-9a-f]{64}'$", rf"\1'{yuz_ozet}'", metin)
        assert n == 1
    return _write(ANAHTAR_DIZINI / ad, metin)


KUR = _kur_kopyasi("kur.sh", YAYINCI[1])


def _ozetle(kok: Path):
    """paket_imzala.sh gibi klasördeki bütün dosyaları SHA256SUMS'a yazar."""
    for ad in ("SHA256SUMS", "SHA256SUMS.sig"):
        (kok / ad).unlink(missing_ok=True)
    dosyalar = sorted(str(p.relative_to(kok)) for p in kok.rglob("*") if p.is_file())
    ozet = subprocess.run(["sha256sum", *dosyalar], cwd=kok, capture_output=True, text=True, check=True).stdout
    _write(kok / "SHA256SUMS", ozet)


def _imzala(kok: Path, anahtar=YAYINCI):
    """build/demo/paket_imzala.sh'ın yaptığı: açık anahtarı demo-kur.sh'a gömer, özetler, imzalar."""
    kur = kok / "demo-kur.sh"
    metin = re.sub(r"(?m)^PAKET_ACIK_ANAHTAR=.*\n", "", kur.read_text())
    kur.write_text(metin.replace("\n", f"\nPAKET_ACIK_ANAHTAR='{anahtar[1]}'\n", 1))
    _ozetle(kok)
    subprocess.run(["openssl", "pkeyutl", "-sign", "-inkey", str(anahtar[0]), "-rawin", "-in", str(kok / "SHA256SUMS"),
                    "-out", str(kok / "SHA256SUMS.sig")], check=True)


@pytest.fixture
def sahte_bin(tmp_path):
    """Sahte curl, docker, gh araçlarını içeren ve PATH'in başına eklenen klasör."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    _write(bin_dir / "curl", FAKE_CURL, executable=True)
    _write(bin_dir / "docker", FAKE_DOCKER_INFO_OK, executable=True)
    _write(bin_dir / "gh", FAKE_GH, executable=True)
    return bin_dir


@pytest.fixture
def ortam(tmp_path, sahte_bin):
    """Testler için temiz ortam: HOME=tmp_path, sahte araçlar PATH'in başında."""
    env = os.environ.copy()
    env["PATH"] = f"{sahte_bin}{os.pathsep}{env['PATH']}"
    env["HOME"] = str(tmp_path)
    env["HEZARFEN_KUR_BOS_KB"] = str(200 * 1024 * 1024)  # ~200 GB
    env["HEZARFEN_KUR_MIN_GB"] = "40"
    env["FAKE_CURL_LOG"] = str(tmp_path / "curl.log")
    env["FAKE_DOCKER_LOG"] = str(tmp_path / "docker.log")
    env["FAKE_GH_LOG"] = str(tmp_path / "gh.log")
    env["FAKE_RELEASE_DIR"] = str(tmp_path / "release")
    env["FAKE_CURL_KES_FLAG"] = str(tmp_path / "kesildi.flag")
    env["KUR_STUB_LOG"] = str(tmp_path / "kur_stub.log")
    env["KAL_STUB_LOG"] = str(tmp_path / "kal_stub.log")
    # Testler gerçek ağa çıkmasın diye varsayılan URL tabanı yok.
    env.pop("HEZARFEN_KUR_URL", None)
    return env


def _tar_paketi_olustur(build_dir: Path) -> Path:
    """paketle.sh düzenini taklit eden küçük bir paket üretir (üst klasörlü)."""
    kok = build_dir / PAKET[: -len(".tar.gz")]
    kok.mkdir(parents=True)
    _write(kok / "demo-kur.sh", STUB_KUR, executable=True)
    _write(kok / "demo-kaldir.sh", STUB_KALDIR, executable=True)
    _write(kok / "demo_identity.py", "print('kimlik')\n")
    _write(kok / "image.tar", os.urandom(4096).hex())
    _imzala(kok)
    paket = build_dir / PAKET
    subprocess.run(
        ["tar", "-czf", str(paket), "-C", str(build_dir), PAKET[: -len(".tar.gz")]],
        check=True,
    )
    return paket


@pytest.fixture
def yayin(ortam, tmp_path):
    """Sahte yayın klasörü: parçalar, PARTS.sha256, SURUM ve .sha256 (paketin kendisi YOK)."""
    build_dir = tmp_path / "build"
    build_dir.mkdir()
    paket = _tar_paketi_olustur(build_dir)

    # Özet dosyası: yayinla.sh kendi dizininden doğrular.
    ozet = subprocess.run(
        ["sha256sum", paket.name], cwd=str(build_dir), capture_output=True, text=True, check=True
    ).stdout
    _write(build_dir / f"{PAKET}.sha256", ozet)

    release_dir = Path(ortam["FAKE_RELEASE_DIR"])
    release_dir.mkdir()
    yayin_env = dict(ortam)
    yayin_env["HEZARFEN_PARCA_BOYUT"] = "1k"
    sonuc = subprocess.run(
        ["bash", str(YAYINLA), str(paket), TAG, "--cikti", str(release_dir)],
        env=yayin_env,
        capture_output=True,
        text=True,
    )
    assert sonuc.returncode == 0, sonuc.stderr
    assert not (release_dir / PAKET).exists(), "yayın klasöründe tam paket olmamalı"
    return release_dir


def calistir(script: Path, args, env, cwd=None):
    return subprocess.run(
        ["sh", str(script), *args], env=env, cwd=cwd, capture_output=True, text=True
    )


# --- (a) mutlu yol ---------------------------------------------------------


def test_a_mutlu_yol(yayin, ortam, tmp_path):
    """(a) Tüm parçalar indirilir, doğrulanır, açılır; demo-kur.sh 8080 ile çalışır."""
    hedef = tmp_path / "kurulum"
    sonuc = calistir(KUR, ["--klasor", str(hedef)], ortam)
    assert sonuc.returncode == 0, sonuc.stderr
    assert "Hazır" in sonuc.stdout

    stub = Path(ortam["KUR_STUB_LOG"]).read_text()
    assert "port=8080" in stub
    # Stub, paketin açıldığı klasörde çalışmalı.
    assert f"cwd={hedef / PAKET[:-len('.tar.gz')]}" in stub

    indirme = hedef / ".indirme"
    assert not list(indirme.glob("*.part-*")), "parçalar kurulum sonrası silinmeli"
    assert not (indirme / PAKET).exists(), "birleştirilmiş .tar.gz silinmeli"
    assert (indirme / "acildi").exists()


def test_a_ozel_port(yayin, ortam, tmp_path):
    """(a) --port 9090 demo-kur.sh'a aynen iletilir."""
    sonuc = calistir(KUR, ["--klasor", str(tmp_path / "k2"), "--port", "9090"], ortam)
    assert sonuc.returncode == 0, sonuc.stderr
    assert "port=9090" in Path(ortam["KUR_STUB_LOG"]).read_text()


def test_a_tekrar_calistirma_indirme_yapmaz(yayin, ortam, tmp_path):
    """(a) K4: İkinci çalıştırma parça indirmez, demo-kur.sh yine çalışır."""
    hedef = tmp_path / "kurulum"
    ilk = calistir(KUR, ["--klasor", str(hedef)], ortam)
    assert ilk.returncode == 0, ilk.stderr

    Path(ortam["FAKE_CURL_LOG"]).unlink()
    Path(ortam["KUR_STUB_LOG"]).unlink()
    ikinci = calistir(KUR, ["--klasor", str(hedef)], ortam)
    assert ikinci.returncode == 0, ikinci.stderr

    kayit = Path(ortam["FAKE_CURL_LOG"])
    assert not kayit.exists() or ".part-" not in kayit.read_text()
    assert "port=8080" in Path(ortam["KUR_STUB_LOG"]).read_text()


# --- (b) bozuk parça ------------------------------------------------------


def test_b_bozuk_parca(yayin, ortam, tmp_path):
    """(b) Bozuk parça: HATA, sıfır olmayan çıkış, demo-kur.sh çalışmaz."""
    parcalar = sorted(yayin.glob(f"{PAKET}.part-*"))
    parcalar[0].write_text("BOZUK VERI\n")

    sonuc = calistir(KUR, ["--klasor", str(tmp_path / "kb")], ortam)
    assert sonuc.returncode != 0
    assert "HATA:" in sonuc.stderr
    assert not Path(ortam["KUR_STUB_LOG"]).exists(), "demo-kur.sh çalışmamalı"


# --- (c) devam etme ------------------------------------------------------


def test_c_yarida_kalan_indirme_devam_eder(yayin, ortam, tmp_path):
    """(c) Kesilen indirme ikinci çalıştırmada kaldığı yerden sürer; part-aa tekrar indirilmez."""
    parcalar = sorted(yayin.glob(f"{PAKET}.part-*"))
    assert len(parcalar) >= 3, "en az üç parça olmalı"
    ikinci_parca = parcalar[1].name  # part-ab

    hedef = tmp_path / "kurulum"
    kesintili = dict(ortam)
    kesintili["FAKE_CURL_KES"] = ikinci_parca

    ilk = calistir(KUR, ["--klasor", str(hedef)], kesintili)
    assert ilk.returncode != 0
    assert "HATA:" in ilk.stderr

    ikinci = calistir(KUR, ["--klasor", str(hedef)], ortam)
    assert ikinci.returncode == 0, ikinci.stderr

    satirlar = Path(ortam["FAKE_CURL_LOG"]).read_text().splitlines()
    # part-aa toplamda yalnızca bir kez indirilmiş olmalı.
    aa = [s for s in satirlar if s.split()[0].endswith(parcalar[0].name)]
    assert len(aa) == 1, f"part-aa bir kez indirilmeli: {aa}"
    # part-ab için son istek -C (resume=1) ile yapılmış olmalı.
    ab = [
        s
        for s in satirlar
        if s.split()[0].endswith(ikinci_parca) and "resume=1" in s
    ]
    assert ab, f"part-ab devam ettirilmeli: {satirlar}"


# --- (d) yayinla.sh doğrulamaları ---------------------------------------


def test_d_yayinla_demo_paketini_reddeder(ortam, tmp_path):
    """(d) hezarfen-demo-... paketi (özet dosyası var olsa da) reddedilir."""
    demo = tmp_path / "hezarfen-demo-2026-12-12-abcdef12.tar.gz"
    demo.write_text("demo\n")
    _write(tmp_path / "hezarfen-demo-2026-12-12-abcdef12.tar.gz.sha256", "0" * 64 + "  " + demo.name + "\n")

    sonuc = subprocess.run(
        ["bash", str(YAYINLA), str(demo), TAG, "--cikti", str(tmp_path / "out")],
        env=ortam,
        capture_output=True,
        text=True,
    )
    assert sonuc.returncode != 0
    assert "HATA:" in sonuc.stderr
    assert not (tmp_path / "out").exists()


def test_d_yayinla_kotu_etiket(ortam, tmp_path):
    """(d) Geçersiz etiket HATA verir."""
    paket = tmp_path / PAKET
    paket.write_text("x\n")
    _write(tmp_path / f"{PAKET}.sha256", "0" * 64 + "  " + PAKET + "\n")
    sonuc = subprocess.run(
        ["bash", str(YAYINLA), str(paket), "v1.0"], env=ortam, capture_output=True, text=True
    )
    assert sonuc.returncode != 0
    assert "HATA:" in sonuc.stderr


def test_d_yayinla_gh_calistirmaz(yayin, ortam, tmp_path):
    """(d) Geçerli pakette gh komutu yazdırılır ama gh hiç çağrılmaz; PARTS/SURUM doğru."""
    build_dir = tmp_path / "b2"
    build_dir.mkdir()
    paket = _tar_paketi_olustur(build_dir)
    ozet = subprocess.run(
        ["sha256sum", paket.name], cwd=str(build_dir), capture_output=True, text=True, check=True
    ).stdout
    _write(build_dir / f"{PAKET}.sha256", ozet)
    cikti = tmp_path / "yayin-out"

    env = dict(ortam)
    env["HEZARFEN_PARCA_BOYUT"] = "1k"
    sonuc = subprocess.run(
        ["bash", str(YAYINLA), str(paket), TAG, "--cikti", str(cikti)],
        env=env,
        capture_output=True,
        text=True,
    )
    assert sonuc.returncode == 0, sonuc.stderr
    assert "gh release create" in sonuc.stdout
    assert not Path(env["FAKE_GH_LOG"]).exists(), "gh çağrılmamalı"

    assert (cikti / "SURUM").read_text().strip() == PAKET
    parca_adlari = {p.name for p in cikti.glob(f"{PAKET}.part-*")}
    parts_satirlari = (cikti / "PARTS.sha256").read_text().splitlines()
    assert {s.split()[1] for s in parts_satirlari} == parca_adlari
    assert not (cikti / PAKET).exists(), "yayın klasöründe tam paket olmamalı"


# --- (e) az disk alanı ---------------------------------------------------


def test_e_az_disk_alani(yayin, ortam, tmp_path):
    """(e) Yetersiz disk: HATA ve hiçbir parça indirilmez."""
    env = dict(ortam)
    env["HEZARFEN_KUR_BOS_KB"] = "1024"
    sonuc = calistir(KUR, ["--klasor", str(tmp_path / "ke")], env)
    assert sonuc.returncode != 0
    assert "HATA:" in sonuc.stderr
    indirme = tmp_path / "ke" / ".indirme"
    assert not list(indirme.glob("*.part-*"))
    log = Path(env["FAKE_CURL_LOG"])
    assert not log.exists() or ".part-" not in log.read_text()


# --- (f) docker ----------------------------------------------------------


def _arac_path(tmp_path, araclar):
    """Gerçek araçlara sembolik bağ içeren, istenenleri dışarıda bırakan PATH üretir."""
    hedef = tmp_path / "arac-bin"
    hedef.mkdir(exist_ok=True)
    for ad in araclar:
        gercek = shutil.which(ad)
        if gercek:
            bag = hedef / ad
            if not bag.exists():
                bag.symlink_to(gercek)
    return hedef


def test_f1_docker_yok(ortam, tmp_path):
    """(f) docker yoksa demo-kur.sh ile aynı HATA metni."""
    arac = _arac_path(tmp_path, ["sh", "uname", "grep", "cat", "mkdir", "dirname", "exec", "head", "awk", "df"])
    env = dict(ortam)
    env["PATH"] = str(arac)
    sonuc = calistir(KUR, ["--klasor", str(tmp_path / "kf")], env)
    assert sonuc.returncode != 0
    assert (
        "HATA: Docker bulunamadı. Docker Engine (Ubuntu) veya Docker Desktop + WSL2 (Windows) kurun."
        in sonuc.stderr
    )


def test_f2_docker_info_basarisiz(ortam, tmp_path, sahte_bin):
    """(f) 'docker info' başarısızsa HATA verir ve Docker'dan söz eder."""
    _write(sahte_bin / "docker", FAKE_DOCKER_INFO_FAIL, executable=True)
    sonuc = calistir(KUR, ["--klasor", str(tmp_path / "kf2")], ortam)
    assert sonuc.returncode != 0
    assert "HATA:" in sonuc.stderr
    assert "Docker" in sonuc.stderr


# --- (g) port ------------------------------------------------------------


def test_g_gecersiz_port(yayin, ortam, tmp_path):
    """(g) Geçersiz port: HATA ve curl hiç çağrılmaz."""
    sonuc = calistir(KUR, ["--port", "70000", "--klasor", str(tmp_path / "kg")], ortam)
    assert sonuc.returncode != 0
    assert "HATA:" in sonuc.stderr
    assert not Path(ortam["FAKE_CURL_LOG"]).exists()


# --- (h) kaldir.sh ------------------------------------------------------


def test_h_kaldir_secenekleri_iletir(ortam, tmp_path):
    """(h) kaldir.sh --veri-sil --imaj seçeneklerini ayrı argümanlar olarak iletir."""
    hedef = tmp_path / "kk"
    kok = hedef / PAKET[: -len(".tar.gz")]
    _write(kok / "demo-kaldir.sh", STUB_KALDIR, executable=True)

    sonuc = calistir(KALDIR, ["--klasor", str(hedef), "--veri-sil", "--imaj"], ortam)
    assert sonuc.returncode == 0, sonuc.stderr
    assert Path(ortam["KAL_STUB_LOG"]).read_text().splitlines() == ["--veri-sil", "--imaj"]


FAKE_DOCKER_IMAJLAR = """#!/bin/sh
echo "docker $*" >> "$FAKE_DOCKER_LOG"
case "$1" in
  images) printf 'vision/runtime:musteri-f668003a\nvision/runtime:internal-trial\nother/image:musteri-x\n' ;;
esac
exit 0
"""


def test_h_kaldir_imaj_musteri_imajini_siler(ortam, tmp_path, sahte_bin):
    """(h) --imaj: eski demo-kaldir.sh'nin bıraktığı vision/runtime:musteri-* imajı silinir, diğerleri kalır."""
    _write(sahte_bin / "docker", FAKE_DOCKER_IMAJLAR, executable=True)
    hedef = tmp_path / "kk"
    kok = hedef / PAKET[: -len(".tar.gz")]
    _write(kok / "demo-kaldir.sh", STUB_KALDIR, executable=True)

    sonuc = calistir(KALDIR, ["--klasor", str(hedef), "--imaj"], ortam)
    assert sonuc.returncode == 0, sonuc.stderr
    rmi = [s for s in Path(ortam["FAKE_DOCKER_LOG"]).read_text().splitlines() if s.startswith("docker rmi")]
    assert rmi == ["docker rmi vision/runtime:musteri-f668003a"]

    Path(ortam["FAKE_DOCKER_LOG"]).write_text("")
    sonuc = calistir(KALDIR, ["--klasor", str(hedef), "--veri-sil"], ortam)
    assert sonuc.returncode == 0, sonuc.stderr
    assert "docker rmi" not in Path(ortam["FAKE_DOCKER_LOG"]).read_text()


def test_h_kaldir_klasor_yok(ortam, tmp_path):
    """(h) Klasör yoksa temiz bir HATA verilir."""
    sonuc = calistir(KALDIR, ["--klasor", str(tmp_path / "yok")], ortam)
    assert sonuc.returncode != 0
    assert "HATA:" in sonuc.stderr
    assert "find:" not in sonuc.stderr


def test_h_kaldir_klasor_degersiz(ortam):
    """(h) --klasor değersiz verilirse HATA (unbound variable çökmesi değil)."""
    sonuc = calistir(KALDIR, ["--klasor"], ortam)
    assert sonuc.returncode != 0
    assert "HATA:" in sonuc.stderr


# --- (i) sürüm etiketi URL'i --------------------------------------------


def test_i_surum_etiketli_url(yayin, ortam, tmp_path):
    """(i) --surum TAG, releases/download/<TAG>/ altından indirir."""
    sonuc = calistir(KUR, ["--surum", TAG, "--klasor", str(tmp_path / "ki")], ortam)
    assert sonuc.returncode == 0, sonuc.stderr
    log = Path(ortam["FAKE_CURL_LOG"]).read_text()
    assert (
        f"https://github.com/colban/hezarfen/releases/download/{TAG}/SURUM"
        in log
    )


def test_i_varsayilan_en_son_url(yayin, ortam, tmp_path):
    """(i) --surum yoksa releases/latest/download/ altından indirir."""
    sonuc = calistir(KUR, ["--klasor", str(tmp_path / "kj")], ortam)
    assert sonuc.returncode == 0, sonuc.stderr
    log = Path(ortam["FAKE_CURL_LOG"]).read_text()
    assert (
        "https://github.com/colban/hezarfen/releases/latest/download/SURUM" in log
    )


# --- WSL denetimi -------------------------------------------------------


def test_wsl1_reddedilir(ortam, tmp_path):
    """(f/K2) WSL1 çekirdeği algılanınca WSL2'ye yükseltme isteyen HATA verilir."""
    proc = tmp_path / "proc-version"
    proc.write_text("Linux version 4.4.0-19041-Microsoft (gcc ...) #1 SMP\n")
    env = dict(ortam)
    env["HEZARFEN_KUR_PROC_VERSION"] = str(proc)
    sonuc = calistir(KUR, ["--klasor", str(tmp_path / "kw1")], env)
    assert sonuc.returncode != 0
    assert "HATA:" in sonuc.stderr
    assert "WSL2" in sonuc.stderr


def test_wsl2_kabul_edilir(ortam, tmp_path):
    """(K2) WSL2 çekirdeği bu denetimde reddedilmez (akış indirmeye kadar ilerler)."""
    proc = tmp_path / "proc-version"
    proc.write_text("Linux version 5.15.0-microsoft-standard-WSL2 (gcc ...) #1 SMP\n")
    env = dict(ortam)
    env["HEZARFEN_KUR_PROC_VERSION"] = str(proc)
    # Sahte yayın yok: indirme başarısız olacak, ama WSL hatası verilmemeli.
    sonuc = calistir(KUR, ["--klasor", str(tmp_path / "kw2")], env)
    assert sonuc.returncode != 0
    assert "WSL1" not in sonuc.stderr


# --- Yükseltme (gereksinimler G1-G9) -------------------------------------
#
# Sahte docker durumu FAKE_DOCKER_DIR altında tutar:
#   kapsayici/<ad>/{id,imaj,cmd,calisiyor}  ve  birim/<ad>/ (birimin içeriği)

ESKI = "hezarfen-musteri-2026-12-12-f668003a"
YENI = "hezarfen-musteri-2026-12-23-aaaa1111"
DAHA_YENI = "hezarfen-musteri-2026-12-24-bbbb2222"
DAHA_ESKI = "hezarfen-musteri-2026-12-01-cccc3333"

FAKE_DOCKER_DURUMLU = r"""#!/bin/bash
set -u
echo "docker $*" >> "$FAKE_DOCKER_LOG"
K="$FAKE_DOCKER_DIR/kapsayici"; B="$FAKE_DOCKER_DIR/birim"
mkdir -p "$K" "$B"
komut="$1"; shift
case "$komut" in
  info) exit 0 ;;
  volume)
    case "$1" in
      ls) [ -z "${FAKE_BIRIM_HATA:-}" ] || exit 1; ls "$B" ;;
      create) mkdir -p "$B/$2" ;;
    esac ;;
  images) cat "$FAKE_DOCKER_DIR/imajlar" 2>/dev/null ;;
  load) [ -z "${FAKE_LOAD_HATA:-}" ] || exit 1; echo "Loaded image: vision/runtime:$(basename "$(dirname "$2")")" ;;
  inspect)
    bicim=""; ad=""
    while [ $# -gt 0 ]; do
      case "$1" in --type) shift ;; -f) bicim="$2"; shift ;; *) ad="$1" ;; esac; shift
    done
    [ -d "$K/$ad" ] || { echo "Error: No such container: $ad" >&2; exit 1; }
    case "$bicim" in
      '{{.Id}}') cat "$K/$ad/id" ;;
      '{{.Image}}') cat "$K/$ad/imaj" ;;
      '{{.State.Running}}') if [ -f "$K/$ad/calisiyor" ]; then echo true; else echo false; fi ;;
      '{{range .Config.Cmd}}{{println .}}{{end}}') cat "$K/$ad/cmd"; echo ;;
      *) echo "beklenmeyen biçim: $bicim" >&2; exit 64 ;;
    esac ;;
  stop) for ad in "$@"; do [ ! -d "$K/$ad" ] || rm -f "$K/$ad/calisiyor"; done ;;
  start) [ -d "$K/$1" ] || exit 1; touch "$K/$1/calisiyor" ;;
  rm) shift; for ad in "$@"; do rm -rf "${K:?}/$ad"; done ;;
  run)
    giris=""; ad=""; bagla=""; arka=0; pull=""; ag=""
    while [ $# -gt 0 ]; do
      case "$1" in
        -d) arka=1 ;;
        --name) ad="$2"; shift ;;
        --entrypoint) giris="$2"; shift ;;
        --mount) bagla="$2"; shift ;;
        --pull) pull="$2"; shift ;;
        --network) ag="$2"; shift ;;
        --cap-drop|--cap-add|--security-opt|--user|-v) shift ;;
        --*) ;;
        *) break ;;
      esac; shift
    done
    imaj="$1"; shift
    if [ "$arka" = 1 ]; then
      mkdir -p "$K/$ad"; echo "$ad-$$-$RANDOM" > "$K/$ad/id"; echo "$imaj" > "$K/$ad/imaj"
      printf '%s\n' "$@" > "$K/$ad/cmd"; touch "$K/$ad/calisiyor"; exit 0
    fi
    case ",$bagla," in *,readonly,*) ;; *) echo "salt okunur değil" >&2; exit 65 ;; esac
    [ "$ag" = none ] && [ "$pull" = never ] || { echo "ağ/pull açık" >&2; exit 65; }
    birim=${bagla#*source=}; birim="$B/${birim%%,*}"
    case "$giris" in
      du) [ -z "${FAKE_DU_HATA:-}" ] || exit 1; printf '%s\t/veri\n' "${FAKE_DU_KB:-100}" ;;
      tar)
        for c in "$K"/*/calisiyor; do [ ! -e "$c" ] || { echo "yedek sırasında çalışıyor" >&2; exit 66; }; done
        case "${FAKE_TAR:-}" in
          hata) printf yarim; exit 1 ;;
          kesik) tar -C "$birim" -czf - . | head -c 60; exit 0 ;;
          olum) kill -9 "$(cat "$FAKE_DOCKER_DIR/pid")"; exit 137 ;;
          kes) kill -INT "$(cat "$FAKE_DOCKER_DIR/pid")"; exit 130 ;;
        esac
        tar --numeric-owner -C "$birim" -czf - . ;;
      '')
        [ "${1:-}" = --check-upgrade-data ] || exit 65
        case "$bagla" in *target=/var/lib/vision-runtime,*) ;; *) exit 65 ;; esac
        sayac=$(( $(cat "$FAKE_DOCKER_DIR/denetim" 2>/dev/null || echo 0) + 1 )); echo "$sayac" > "$FAKE_DOCKER_DIR/denetim"
        hal="${FAKE_DENETIM:-}"
        if [ "$hal" = gecici ] && [ "$sayac" -gt 1 ]; then hal=""; fi
        iyi='{"kind": "identity", "path": "vision/identity.sqlite3", "verdict": "ok", "reason": "accepted"}'
        case "$hal" in
          "") echo "[$iyi]" ;;
          bos) echo "[]" ;;
          cokme) echo "Traceback" >&2; exit 1 ;;
          bicimsiz) echo '{"verdict": "ok"}' ;;
          *) echo "[$iyi, {\"kind\": \"project\", \"path\": \"vision/projects/bozuk-proje.xml\", \"verdict\": \"unsupported\", \"reason\": \"reader_refused\"}]"; exit 1 ;;
        esac ;;
      *) exit 65 ;;
    esac ;;
  *) echo "beklenmeyen komut: $komut" >&2; exit 64 ;;
esac
"""

# Gerçek demo-kur.sh'ın bu testlerde önemli olan davranışı: eskiyi kaldırır, birimi yazar, yenisini açar.
STUB_KUR_DURUMLU = r"""#!/bin/sh
set -eu
cat > /dev/null
surum=$(basename "$PWD")
echo "$surum $*" >> "$KUR_STUB_LOG"
[ "${STUB_KUR_HATA:-}" != erken ] || exit 7
ad=${HEZARFEN_DEMO_NAME:-hezarfen-demo}
ag=0
if [ "$1" = --ag ]; then ag=1; shift; fi
port=$1; ic=$port
[ "$ag" = 0 ] || ic=$((port + 1))
[ -f host-identity.json ] || echo yeniden-uretildi > host-identity.json
docker volume create "$ad-data"
docker rm -f "$ad" "$ad-ag"
[ "${STUB_KUR_HATA:-}" != orta ] || exit 8
docker run -d --name "$ad" --network host "vision/runtime:$surum" --bind "127.0.0.1:$ic"
echo "$surum" > "$FAKE_DOCKER_DIR/birim/$ad-data/son-surum"
[ "${STUB_KUR_HATA:-}" != gec ] || exit 9
if [ "$ag" = 1 ]; then
  docker run -d --name "$ad-ag" --network host --entrypoint /opt/venv/bin/python "vision/runtime:$surum" -B -c '
import sys

sys.exit(0)
' "$port" "$ic"
fi
"""


class Makine:
    """Kurulu sürümü, sahte docker durumu ve yayınları olan bir test makinesi."""

    def __init__(self, ortam, tmp_path, sahte_bin):
        self.env = ortam
        self.tmp = tmp_path
        self.hedef = tmp_path / "ev" / "hezarfen"
        self.docker = tmp_path / "docker-durum"
        self.docker.mkdir()
        self.env["FAKE_DOCKER_DIR"] = str(self.docker)
        self.env["HOME"] = str(tmp_path / "ev")
        self.env["HEZARFEN_KUR_BOS_KB"] = str(100 * 1024 * 1024)
        (tmp_path / "ev").mkdir()
        _write(sahte_bin / "docker", FAKE_DOCKER_DURUMLU, executable=True)

    def yayinla(self, ad, boz=None, ekle=None):
        """'latest' olarak ad paketini yayınlar. boz(kok) imzadan sonra paketi değiştirir; ekle: arşive giren ek yol."""
        yayin_dir = Path(self.env["FAKE_RELEASE_DIR"])
        shutil.rmtree(yayin_dir, ignore_errors=True)
        build = self.tmp / f"build-{ad}"
        kok = build / ad
        _write(kok / "demo-kur.sh", STUB_KUR_DURUMLU, executable=True)
        _write(kok / "demo-kaldir.sh", STUB_KALDIR + "pwd > \"$KAL_STUB_LOG.cwd\"\n", executable=True)
        _write(kok / "image.tar", os.urandom(4096).hex())
        _write(kok / "demo_identity.py", "print('kimlik')\n")
        _imzala(kok)
        if boz:
            boz(kok)
        paket = f"{ad}.tar.gz"
        subprocess.run(["tar", "-czf", str(build / paket), "-C", str(build), ad, *([ekle] if ekle else [])], check=True)
        ozet = subprocess.run(["sha256sum", paket], cwd=build, capture_output=True, text=True, check=True).stdout
        _write(build / f"{paket}.sha256", ozet)
        yayin_dir.mkdir()
        subprocess.run(
            ["bash", str(YAYINLA), str(build / paket), TAG, "--cikti", str(yayin_dir)],
            env={**self.env, "HEZARFEN_PARCA_BOYUT": "1k"}, capture_output=True, check=True,
        )

    def kur(self, *args, betik=None, **env):
        """kur.sh'ı kendi süreç kimliğini sahte docker'a bildirerek çalıştırır."""
        komut = 'echo $$ > "$FAKE_DOCKER_DIR/pid"; exec sh "$@"'
        return subprocess.run(
            ["sh", "-c", komut, "sh", str(betik or KUR), *args],
            env={**self.env, **env}, capture_output=True, text=True, timeout=120,
        )

    def eski_kur(self, ad=ESKI, port="8080", ag=False):
        """1.0.0 betiğinin bıraktığı hâl: paket klasörü, işaret, kapsayıcı, birim, kimlik."""
        self.yayinla(ad)
        shutil.copytree(self.tmp / f"build-{ad}" / ad, self.hedef / ad)
        _write(self.hedef / ".indirme" / "acildi", f"{ad}.tar.gz\n")
        kimlik = _write(self.hedef / ad / "host-identity.json", "KIMLIK\n")
        kimlik.chmod(0o444)
        args = ["--ag", port] if ag else [port]
        subprocess.run(["sh", "demo-kur.sh", *args], cwd=self.hedef / ad, env=self.env, check=True,
                       capture_output=True, stdin=subprocess.DEVNULL)
        _write(self.birim / "vision" / "projects" / "proje.xml", "<proje/>\n")
        self.temizle()

    def temizle(self):
        for ad in ("KUR_STUB_LOG", "FAKE_DOCKER_LOG", "FAKE_CURL_LOG"):
            Path(self.env[ad]).unlink(missing_ok=True)

    @property
    def birim(self):
        return self.docker / "birim" / f"{self.env.get('HEZARFEN_DEMO_NAME', 'hezarfen-demo')}-data"

    def kapsayici(self, ad="hezarfen-demo"):
        """(imaj, son argümanlar, çalışıyor mu) ya da None."""
        k = self.docker / "kapsayici" / ad
        if not k.exists():
            return None
        return (k / "imaj").read_text().strip(), (k / "cmd").read_text().split(), (k / "calisiyor").exists()

    def kimlik(self, ad="hezarfen-demo"):
        return (self.docker / "kapsayici" / ad / "id").read_text()

    def kurulumlar(self):
        yol = Path(self.env["KUR_STUB_LOG"])
        return yol.read_text().splitlines() if yol.exists() else []

    def docker_log(self):
        yol = Path(self.env["FAKE_DOCKER_LOG"])
        return yol.read_text() if yol.exists() else ""

    def indirilen_parca(self):
        yol = Path(self.env["FAKE_CURL_LOG"])
        return yol.read_text().count(".part-") if yol.exists() else 0

    def isaret(self):
        yol = self.hedef / ".indirme" / "acildi"
        return yol.read_text().strip() if yol.exists() else None

    def paketler(self):
        return sorted(p.name for p in self.hedef.glob("hezarfen-musteri-*"))

    def yedekler(self):
        """Nihai adını almış yedekler (öldürülen süreçten kalan .yarim-* sayılmaz)."""
        hepsi = (self.hedef / "yedek").glob("*/istasyon-verisi.tar.gz")
        return sorted(y for y in hepsi if not y.parent.name.startswith("."))


@pytest.fixture
def makine(ortam, tmp_path, sahte_bin):
    return Makine(ortam, tmp_path, sahte_bin)


def _dokunulmadi(m, kimlik):
    """Eski kapsayıcı aynı kimlikle ve çalışır durumda; işaret eski sürümde."""
    assert m.kapsayici() is not None and m.kapsayici()[2], "eski kapsayıcı çalışıyor olmalı"
    assert m.kimlik() == kimlik
    assert m.isaret() == f"{ESKI}.tar.gz"
    assert (m.hedef / ESKI / "demo-kur.sh").exists()


# G1


def test_g1_yeni_surum_varken_seceneksiz_yukseltmez(makine):
    """G1: farklı sürüm varsa kurulu sürüm yeniden başlar, komut ve 30 gün notu yazılır."""
    makine.eski_kur()
    makine.yayinla(YENI)
    s = makine.kur()
    assert s.returncode == 0, s.stderr
    assert makine.kurulumlar() == [f"{ESKI} 8080"]
    assert makine.indirilen_parca() == 0
    assert makine.isaret() == f"{ESKI}.tar.gz"
    assert YENI in s.stdout
    assert (
        "curl -fsSL https://raw.githubusercontent.com/colban/hezarfen/main/kur.sh | sh -s -- --guncelle\n" in s.stdout
    )
    assert "30 günlük" in s.stdout
    assert "https://github.com/colban/hezarfen/releases" in s.stdout


def test_g1_komut_klasor_ve_surumu_tasir(makine, tmp_path):
    """G1: yazılan komut, farklı klasörü ve --surum seçeneğini de içerir."""
    makine.hedef = tmp_path / "baska yer"
    makine.eski_kur()
    makine.yayinla(YENI)
    s = makine.kur("--klasor", str(makine.hedef), "--surum", TAG)
    assert f"--guncelle --klasor '{makine.hedef}' --surum {TAG}\n" in s.stdout


def test_g1_g9_ayni_surum_bildirim_yok(makine):
    """G1/G9: 'latest' hâlâ kurulu sürümse indirme ve bildirim olmadan yeniden başlar."""
    makine.eski_kur()
    s = makine.kur()
    assert s.returncode == 0, s.stderr
    assert makine.kurulumlar() == [f"{ESKI} 8080"]
    assert makine.indirilen_parca() == 0
    assert "--guncelle" not in s.stdout


@pytest.mark.parametrize("bozuk", [False, True])
def test_g1_surum_okunamazsa_kurulu_surumle_surer(makine, bozuk):
    """G1: internet yoksa ya da SURUM yerine başka sayfa gelirse kurulu sürüm başlar."""
    makine.eski_kur()
    env = {} if bozuk else {"FAKE_CURL_KAPALI": "1"}
    if bozuk:
        _write(Path(makine.env["FAKE_RELEASE_DIR"]) / "SURUM", "<html>giriş yapın</html>\n")
    s = makine.kur(**env)
    assert s.returncode == 0, s.stderr
    assert makine.kurulumlar() == [f"{ESKI} 8080"]
    assert "denetlenemedi" in s.stdout


def test_g1_yayindaki_eskiyse_onerilmez(makine):
    """G1/G3: yayındaki sürüm kurulu olandan eskiyse yükseltme önerilmez."""
    makine.eski_kur()
    makine.yayinla(DAHA_ESKI)
    s = makine.kur()
    assert s.returncode == 0, s.stderr
    assert "--guncelle" not in s.stdout


# G2


def test_g2_guncelle_yukseltir(makine):
    """G2/G4/G6/G7: yükseltme yedeği alır, kimliği taşır, işareti çevirir, yalnız eski paketi siler."""
    makine.eski_kur()
    makine.yayinla(YENI)
    _write(makine.hedef / "notlarim" / "not.txt", "x")
    _write(makine.hedef / "hezarfen-musteri-eski-kopya" / "a", "x")
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    assert makine.kurulumlar() == [f"{YENI} 8080"]
    assert makine.isaret() == f"{YENI}.tar.gz"
    assert makine.paketler() == [YENI, "hezarfen-musteri-eski-kopya"]
    assert (makine.hedef / "notlarim" / "not.txt").exists()
    kimlik = makine.hedef / YENI / "host-identity.json"
    assert kimlik.read_text() == "KIMLIK\n"
    assert kimlik.stat().st_mode & 0o777 == 0o444
    assert "30 günlük" in s.stdout
    assert len(makine.yedekler()) == 1 and str(makine.yedekler()[0].parent) in s.stdout
    assert not (makine.hedef / ".indirme" / "yukseltme").exists()

    # G9: yükseltmeden sonra seçeneksiz çalıştırma yeni sürümü yeniden başlatır.
    makine.temizle()
    assert makine.kur().returncode == 0
    assert makine.kurulumlar() == [f"{YENI} 8080"]


@pytest.mark.parametrize("bozma", ["parca", "ozet", "arsiv"])
def test_g2_indirme_bitmeden_kapsayiciya_dokunulmaz(makine, bozma):
    """G2: bozuk indirme, yanlış özet ya da demo-kur.sh'sız arşivde çalışan kapsayıcı durdurulmaz."""
    makine.eski_kur()
    makine.yayinla(YENI)
    yayin_dir = Path(makine.env["FAKE_RELEASE_DIR"])
    if bozma == "parca":
        sorted(yayin_dir.glob("*.part-*"))[-1].write_text("BOZUK")
    elif bozma == "ozet":
        (yayin_dir / f"{YENI}.tar.gz.sha256").write_text("0" * 64 + f"  {YENI}.tar.gz\n")
    else:
        build = makine.tmp / f"build-{YENI}"
        (build / YENI / "demo-kur.sh").unlink()
        paket = build / f"{YENI}.tar.gz"
        subprocess.run(["tar", "-czf", str(paket), "-C", str(build), YENI], check=True)
        ozet = subprocess.run(["sha256sum", paket.name], cwd=build, capture_output=True, text=True).stdout
        (build / f"{paket.name}.sha256").write_text(ozet)
        shutil.rmtree(yayin_dir)
        yayin_dir.mkdir()
        subprocess.run(["bash", str(YAYINLA), str(paket), TAG, "--cikti", str(yayin_dir)],
                       env=makine.env, check=True, capture_output=True)
    kimlik = makine.kimlik()
    s = makine.kur("--guncelle")
    assert s.returncode != 0
    assert "HATA:" in s.stderr
    _dokunulmadi(makine, kimlik)
    assert "docker stop" not in makine.docker_log()
    assert makine.kurulumlar() == []


def test_g2_kurulum_yoksa_normal_kurar(makine):
    """G2: --guncelle, kurulum yokken anlaşılır bir satırla normal kurulum yapar."""
    makine.yayinla(YENI)
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    assert "normal kurulum" in s.stdout
    assert makine.kurulumlar() == [f"{YENI} 8080"]
    assert makine.isaret() == f"{YENI}.tar.gz"


def test_g2_zaten_guncel(makine):
    """G2: aynı sürümde --guncelle indirmez, yedek almaz, kurulu sürümü yeniden başlatır."""
    makine.eski_kur()
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    assert "zaten güncel" in s.stdout
    assert makine.kurulumlar() == [f"{ESKI} 8080"]
    assert makine.indirilen_parca() == 0
    assert makine.yedekler() == []


def test_g2_surum_ile_guncelle(makine):
    """G2: --guncelle --surum TAG, o etiketin adresinden indirir."""
    makine.eski_kur()
    makine.yayinla(YENI)
    s = makine.kur("--guncelle", "--surum", TAG)
    assert s.returncode == 0, s.stderr
    assert f"/releases/download/{TAG}/{YENI}.tar.gz.part-aa" in Path(makine.env["FAKE_CURL_LOG"]).read_text()
    assert makine.isaret() == f"{YENI}.tar.gz"


# G3


def test_g3_eski_surume_donus_reddedilir(makine):
    """G3: paket tarihi kurulu olandan eskiyse indirme bile yapılmadan reddedilir."""
    makine.eski_kur()
    makine.yayinla(DAHA_ESKI)
    kimlik = makine.kimlik()
    s = makine.kur("--guncelle")
    assert s.returncode != 0
    assert "eski" in s.stderr
    _dokunulmadi(makine, kimlik)
    assert makine.indirilen_parca() == 0
    assert makine.paketler() == [ESKI]


def test_g3_yarim_yukseltmeden_sonra_eskiye_donulmez(makine):
    """G3/G7: veri yeni sürümle açıldıysa yayın geri çekilse bile eski sürüm yeniden kurulmaz."""
    makine.eski_kur()
    makine.yayinla(YENI)
    assert makine.kur("--guncelle", STUB_KUR_HATA="gec").returncode == 9
    makine.yayinla(ESKI)
    makine.temizle()
    s = makine.kur("--guncelle")
    assert s.returncode != 0
    assert makine.kurulumlar() == []


# G10: veri yeni sürümle okunabiliyor mu?


def test_g10_denetim_eski_surum_durmadan_yapilir(makine):
    """G10: yeni imaj verileri salt okunur denetler; denetim durdurma ve yedekten önce biter."""
    makine.eski_kur()
    makine.yayinla(YENI)
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    satirlar = makine.docker_log().splitlines()
    denetim = next(i for i, x in enumerate(satirlar) if "--check-upgrade-data" in x)
    durdurma = next(i for i, x in enumerate(satirlar) if x.startswith("docker stop"))
    assert denetim < durdurma
    assert f"vision/runtime:{YENI}" in satirlar[denetim]
    assert "readonly" in satirlar[denetim] and "--network none" in satirlar[denetim]


@pytest.mark.parametrize("env", [{"FAKE_DENETIM": "bozuk"}, {"FAKE_DENETIM": "cokme"},
                                 {"FAKE_DENETIM": "bicimsiz"}, {"FAKE_LOAD_HATA": "1"}])
def test_g10_okunamayan_veri_yukseltmeyi_durdurur(makine, env):
    """G10: okunamayan kayıt ya da çalışmayan denetimde eski sürüm hiç durmaz, hiçbir şey değişmez."""
    makine.eski_kur(ag=True)
    makine.yayinla(YENI)
    kimlik = makine.kimlik()
    makine.temizle()
    s = makine.kur("--guncelle", **env)
    assert s.returncode != 0
    _dokunulmadi(makine, kimlik)
    assert "docker stop" not in makine.docker_log()
    assert makine.kurulumlar() == []
    assert makine.yedekler() == []
    assert "hiçbir şey değiştirilmedi" in s.stderr
    assert "destek@colban.com.tr" in s.stderr
    if env.get("FAKE_DENETIM") == "bozuk":
        assert "vision/projects/bozuk-proje.xml" in s.stderr
        assert "identity.sqlite3" not in s.stderr

    # Sorun giderilince aynı komut tamamlanır.
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    assert makine.paketler() == [YENI]


@pytest.mark.parametrize("hal", ["gecici", "bos"])
def test_g10_anlik_hata_ve_bos_veri_engellemez(makine, hal):
    """G10: çalışan sürüm yazarken oluşan anlık okuma hatası yeniden denenir; boş veri engel değildir."""
    makine.eski_kur()
    makine.yayinla(YENI)
    s = makine.kur("--guncelle", FAKE_DENETIM=hal)
    assert s.returncode == 0, s.stderr
    assert makine.isaret() == f"{YENI}.tar.gz"


# G4


def test_g4_yedek_icerigi_ve_izinleri(makine):
    """G4: yedek kılavuzdaki ad ve biçimde, yalnız sahibine açık; uygulama durdurulmuşken alınır."""
    makine.eski_kur(ag=True)
    makine.yayinla(YENI)
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    (yedek,) = makine.yedekler()
    ozet = yedek.with_name("istasyon-verisi.tar.gz.sha256")
    assert yedek.stat().st_mode & 0o777 == 0o600
    assert ozet.stat().st_mode & 0o777 == 0o600
    assert yedek.parent.stat().st_mode & 0o777 == 0o700
    assert yedek.parent.parent.stat().st_mode & 0o777 == 0o700
    assert yedek.parent.name.startswith(ESKI)
    subprocess.run(["sha256sum", "-c", "--quiet", ozet.name], cwd=yedek.parent, check=True)
    acilan = makine.tmp / "geri"
    acilan.mkdir()
    subprocess.run(["tar", "-xzpf", str(yedek), "-C", str(acilan)], check=True)
    assert (acilan / "vision" / "projects" / "proje.xml").read_text() == "<proje/>\n"
    assert (acilan / "son-surum").read_text().strip() == ESKI, "yedek yeni sürümden önceki veri olmalı"
    # Kurulu kapsayıcının imajı kullanılır.
    tar_satiri = next(x for x in makine.docker_log().splitlines() if "--entrypoint tar" in x)
    assert f"vision/runtime:{ESKI}" in tar_satiri


@pytest.mark.parametrize("env", [{"FAKE_TAR": "hata"}, {"FAKE_TAR": "kesik"}, {"FAKE_TAR": "kes"},
                                 {"FAKE_DU_HATA": "1"}, {"FAKE_DU_KB": str(200 * 1024 * 1024)},
                                 {"FAKE_BIRIM_HATA": "1"}])
def test_g4_yedek_alinamazsa_yukseltme_durur(makine, env):
    """G4: yedek hatası, kesik arşiv, Ctrl+C ya da yer yokluğunda eski sürüm çalışır kalır, yarım dosya kalmaz."""
    makine.eski_kur(ag=True)
    makine.yayinla(YENI)
    kimlik = makine.kimlik()
    s = makine.kur("--guncelle", **env)
    assert s.returncode != 0
    _dokunulmadi(makine, kimlik)
    assert makine.kapsayici("hezarfen-demo-ag")[2], "ağ vekili de yeniden başlamalı"
    assert makine.kurulumlar() == []
    assert makine.yedekler() == []
    assert not list((makine.hedef / "yedek").glob(".yarim-*"))

    # G8: aynı komut sonra elle temizlik olmadan tamamlanır, paket yeniden indirilmez.
    makine.temizle()
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    assert makine.kurulumlar() == [f"{YENI} --ag 8080"]
    assert makine.paketler() == [YENI]


def test_g4_birim_yoksa_yedek_atlanir(makine):
    """G4: veri birimi yoksa yedek atlanır, yükseltme sürer."""
    makine.eski_kur()
    makine.yayinla(YENI)
    shutil.rmtree(makine.birim)
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    assert makine.yedekler() == []
    assert makine.isaret() == f"{YENI}.tar.gz"


def test_g4_durmus_kapsayici_yedek_hatasinda_acilmaz(makine):
    """G4: kullanıcının durdurduğu uygulama, başarısız yükseltmeden sonra kendiliğinden açılmaz."""
    makine.eski_kur()
    makine.yayinla(YENI)
    (makine.docker / "kapsayici" / "hezarfen-demo" / "calisiyor").unlink()
    assert makine.kur("--guncelle", FAKE_TAR="hata").returncode != 0
    assert not makine.kapsayici()[2]


# G5


@pytest.mark.parametrize("ag", [False, True])
@pytest.mark.parametrize("args", [[], ["--guncelle"]])
def test_g5_port_ve_ag_korunur(makine, ag, args):
    """G5: --port verilmezse kurulu port ve yerel ağ kipi sürer (1.0.0 argüman biçiminden okunur)."""
    makine.eski_kur(port="9090", ag=ag)
    makine.yayinla(YENI)
    s = makine.kur(*args)
    assert s.returncode == 0, s.stderr
    surum = YENI if args else ESKI
    assert makine.kurulumlar() == [f"{surum} --ag 9090" if ag else f"{surum} 9090"]
    assert (makine.kapsayici("hezarfen-demo-ag") is not None) == ag


def test_g5_verilen_port_gecer(makine):
    """G5: --port verilirse o kullanılır, ağ kipi korunur."""
    makine.eski_kur(port="9090", ag=True)
    makine.yayinla(YENI)
    assert makine.kur("--guncelle", "--port", "7000").returncode == 0
    assert makine.kurulumlar() == [f"{YENI} --ag 7000"]


def test_g5_kapsayici_yoksa_varsayilan(makine):
    """G5: kapsayıcı kaldırılmışsa 8080 kullanılır; yedek kurulu imajla yine alınır."""
    makine.eski_kur(port="9090")
    makine.yayinla(YENI)
    shutil.rmtree(makine.docker / "kapsayici" / "hezarfen-demo")
    _write(makine.docker / "imajlar", "baska:1\nvision/runtime:musteri-f668003a\n")
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    assert makine.kurulumlar() == [f"{YENI} 8080"]
    assert len(makine.yedekler()) == 1


def test_g5_ozel_kapsayici_adi(makine):
    """G5: HEZARFEN_DEMO_NAME verilirse port, yedek ve yükseltme o adla yapılır."""
    makine.env["HEZARFEN_DEMO_NAME"] = "hz-iki"
    makine.eski_kur(port="9191")
    makine.yayinla(YENI)
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    assert makine.kurulumlar() == [f"{YENI} 9191"]
    assert len(makine.yedekler()) == 1
    assert makine.kapsayici("hz-iki")[0].endswith(YENI)


# G6


def test_g6_kimlik_yoksa_kurulum_durmaz(makine):
    """G6: kimlik dosyası kopyalanamazsa uyarı verilir, yeni demo-kur.sh onu yeniden üretir."""
    makine.eski_kur()
    makine.yayinla(YENI)
    (makine.hedef / ESKI / "host-identity.json").unlink()
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    assert "kimliği" in s.stderr
    assert (makine.hedef / YENI / "host-identity.json").read_text() == "yeniden-uretildi\n"


# G7 / G8


@pytest.mark.parametrize("hata,kod", [("orta", 8), ("gec", 9)])
def test_g7_g8_demo_kur_hatasi_ve_surdurme(makine, hata, kod):
    """G7/G8: hata kodu aktarılır, işaret/eski klasör/yedek kalır; aynı komut ayarları koruyarak tamamlar."""
    makine.eski_kur(port="9090", ag=True)
    makine.yayinla(YENI)
    s = makine.kur("--guncelle", STUB_KUR_HATA=hata)
    assert s.returncode == kod
    assert makine.isaret() == f"{ESKI}.tar.gz"
    assert makine.paketler() == [ESKI, YENI]
    (yedek,) = makine.yedekler()
    assert str(yedek.parent) in s.stderr
    assert "destek@colban.com.tr" in s.stderr
    assert "docker start" not in makine.docker_log(), "eski sürüm yeni veriyle açılmamalı"

    # Seçeneksiz çalıştırma eski sürümü yeni veriyle açmaz; ne yapılacağını söyler.
    makine.temizle()
    s = makine.kur()
    assert s.returncode != 0
    assert "--guncelle" in s.stderr and str(yedek.parent) in s.stderr
    assert makine.kurulumlar() == []

    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    assert makine.kurulumlar() == [f"{YENI} --ag 9090"]
    assert makine.indirilen_parca() == 0
    assert makine.yedekler() == [yedek], "ilk yedek korunmalı, yenisi alınmamalı"
    assert makine.paketler() == [YENI]
    assert makine.isaret() == f"{YENI}.tar.gz"
    assert (makine.hedef / YENI / "host-identity.json").read_text() == "KIMLIK\n"


def test_g7_yeni_surum_hic_baslamadiysa_eskisi_acilir(makine):
    """G7: demo-kur.sh kapsayıcıya dokunmadan durduysa veri değişmemiştir; eski sürüm geri açılır."""
    makine.eski_kur(ag=True)
    makine.yayinla(YENI)
    kimlik = makine.kimlik()
    s = makine.kur("--guncelle", STUB_KUR_HATA="erken")
    assert s.returncode == 7
    _dokunulmadi(makine, kimlik)
    assert str(makine.yedekler()[0].parent) in s.stderr
    assert "destek@colban.com.tr" in s.stderr
    makine.temizle()
    s = makine.kur()
    assert s.returncode == 0, s.stderr
    assert makine.kurulumlar() == [f"{ESKI} --ag 8080"]


def test_g7_g8_ilk_kurulum_hatasi(makine):
    """G7/G8: ilk kurulumda işaret yalnız başarıda yazılır; tekrar çalıştırma yeniden indirmez."""
    makine.yayinla(YENI)
    s = makine.kur("--port", "9090", STUB_KUR_HATA="gec")
    assert s.returncode == 9
    assert makine.isaret() is None
    makine.temizle()
    s = makine.kur()
    assert s.returncode == 0, s.stderr
    assert makine.kurulumlar() == [f"{YENI} 9090"]
    assert makine.indirilen_parca() == 0
    assert makine.isaret() == f"{YENI}.tar.gz"


def test_g8_indirme_kesilirse_surer(makine):
    """G8: yarıda kesilen indirme aynı komutla sürer; o sırada seçeneksiz çalıştırma eskiyi başlatır."""
    makine.eski_kur()
    makine.yayinla(YENI)
    kimlik = makine.kimlik()
    s = makine.kur("--guncelle", FAKE_CURL_KES=f"{YENI}.tar.gz.part-ab")
    assert s.returncode != 0
    _dokunulmadi(makine, kimlik)
    assert makine.kur().returncode == 0
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    assert makine.isaret() == f"{YENI}.tar.gz"


def test_g8_yarim_acilan_paket_yeniden_acilir(makine):
    """G8: açma sırasında kesilen paket (tamam kaydı yok) eksik klasörle kullanılmaz, yeniden açılır."""
    makine.eski_kur()
    makine.yayinla(YENI)
    _write(makine.hedef / ".indirme" / "acilan", f"{YENI}\n")
    _write(makine.hedef / YENI / "demo-kur.sh", "exit 55\n")
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    assert makine.kurulumlar() == [f"{YENI} 8080"]


def test_g8_yedek_sirasinda_olum(makine):
    """G8: süreç yedek sırasında öldürülürse aynı komut sürdürür; yarım yedek temizlenir."""
    makine.eski_kur(port="9090")
    makine.yayinla(YENI)
    assert makine.kur("--guncelle", FAKE_TAR="olum").returncode != 0
    assert makine.yedekler() == []
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    assert len(makine.yedekler()) == 1
    assert not list((makine.hedef / "yedek").glob(".yarim-*"))
    assert makine.kurulumlar() == [f"{YENI} 9090"]


def test_g8_yarim_yukseltme_ustune_daha_yeni_surum(makine):
    """G8: yarım kalan yükseltmenin üstüne daha yeni sürüm çıkarsa ona geçilir, ilk yedek silinmez."""
    makine.eski_kur()
    makine.yayinla(YENI)
    assert makine.kur("--guncelle", STUB_KUR_HATA="gec").returncode == 9
    makine.yayinla(DAHA_YENI)
    # Üçüncü sürüm hiç başlamadan dursa da veri artık eski sürümün değildir.
    assert makine.kur("--guncelle", STUB_KUR_HATA="erken").returncode == 7
    assert makine.kur().returncode != 0
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    assert makine.paketler() == [DAHA_YENI]
    assert any(y.parent.name.startswith(ESKI) for y in makine.yedekler())


def test_g8_isaret_silinmis_kurulum(makine):
    """G8: işareti silinmiş tek klasör, veri birimi varsa kurulu sayılır; seçeneksiz yükseltilmez."""
    makine.eski_kur()
    makine.yayinla(YENI)
    (makine.hedef / ".indirme" / "acildi").unlink()
    assert makine.kur().returncode == 0
    assert makine.kurulumlar() == [f"{ESKI} 8080"]
    (makine.hedef / ".indirme" / "acildi").unlink()
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    assert makine.paketler() == [YENI]
    assert len(makine.yedekler()) == 1


def test_g8_isaret_yok_ve_belirsizse_durur(makine):
    """G8: işaret yokken birden çok sürüm klasörü varsa hiçbir şeye dokunmadan durur."""
    makine.eski_kur()
    makine.yayinla(YENI)
    shutil.copytree(makine.hedef / ESKI, makine.hedef / DAHA_ESKI)
    (makine.hedef / ".indirme" / "acildi").unlink()
    s = makine.kur("--guncelle")
    assert s.returncode != 0
    assert "birden fazla" in s.stderr
    assert makine.kurulumlar() == []


def test_g8_isaretteki_surum_secilir(makine):
    """G8: birden çok paket klasörü varken kur.sh ve kaldir.sh işaretteki sürümü kullanır."""
    makine.eski_kur()
    shutil.copytree(makine.hedef / ESKI, makine.hedef / YENI)
    _write(makine.hedef / "yedek" / "y" / "istasyon-verisi.tar.gz", "yedek")
    assert makine.kur().returncode == 0
    assert makine.kurulumlar() == [f"{ESKI} 8080"]

    s = calistir(KALDIR, ["--veri-sil"], makine.env)
    assert s.returncode == 0, s.stderr
    assert Path(makine.env["KAL_STUB_LOG"] + ".cwd").read_text().strip() == str(makine.hedef / ESKI)
    assert (makine.hedef / "yedek" / "y" / "istasyon-verisi.tar.gz").exists()
    assert str(makine.hedef / "yedek") in s.stdout


def test_g8_kaldir_belirsizse_durur(makine):
    """G8: işaret yokken birden çok klasör varsa kaldir.sh bugünkü gibi durur."""
    makine.eski_kur()
    shutil.copytree(makine.hedef / ESKI, makine.hedef / YENI)
    (makine.hedef / ".indirme" / "acildi").unlink()
    s = calistir(KALDIR, [], makine.env)
    assert s.returncode != 0
    assert "HATA:" in s.stderr
    assert not Path(makine.env["KAL_STUB_LOG"]).exists()


# G9


def test_g9_boru_ile_guncelle(makine):
    """G9: 'curl | sh -s -- --guncelle' alt komutlar girdiyi okusa da sonuna kadar çalışır."""
    makine.eski_kur()
    makine.yayinla(YENI)
    s = subprocess.run(["dash", "-s", "--", "--guncelle"], input=KUR.read_text(), env=makine.env,
                       capture_output=True, text=True, timeout=120)
    assert s.returncode == 0, s.stderr
    assert "Yükseltme tamamlandı" in s.stdout
    assert makine.paketler() == [YENI]


def test_g9_yarim_inen_betik_hicbir_sey_yapmaz(makine):
    """G9: boru yarıda kesilirse betiğin gövdesi çalışmaz."""
    makine.eski_kur()
    metin = KUR.read_text()
    subprocess.run(["dash", "-s", "--", "--guncelle"], input=metin[: metin.rindex("main ")], env=makine.env,
                   capture_output=True, text=True, timeout=60)
    assert makine.docker_log() == ""


def test_g9_goreli_klasor(makine):
    """G9: göreli --klasor yolu da işareti ve yedeği doğru yere yazar."""
    makine.eski_kur()
    makine.yayinla(YENI)
    komut = 'cd "$1" && exec sh "$2" --klasor hezarfen --guncelle'
    s = subprocess.run(["sh", "-c", komut, "sh", str(makine.hedef.parent), str(KUR)], env=makine.env,
                       capture_output=True, text=True, timeout=120)
    assert s.returncode == 0, s.stderr
    assert makine.isaret() == f"{YENI}.tar.gz"
    assert makine.paketler() == [YENI]


def test_g1_kurulum_baska_klasordeyse_sessizce_yukseltmez(makine, tmp_path):
    """G1/G4: çalışan kurulumun klasörü verilmemişse seçeneksiz kurulum onun yerine geçmez."""
    makine.eski_kur()
    makine.yayinla(YENI)
    kimlik = makine.kimlik()
    s = makine.kur("--klasor", str(tmp_path / "baska"))
    assert s.returncode != 0
    assert "--klasor" in s.stderr
    assert makine.kimlik() == kimlik
    assert makine.indirilen_parca() == 0


# G11: paket imzası, yeni sürümden herhangi bir şey çalışmadan önce doğrulanır


def _boz_imza(kok):
    imza = bytearray((kok / "SHA256SUMS.sig").read_bytes())
    imza[0] ^= 1
    (kok / "SHA256SUMS.sig").write_bytes(imza)


def _boz_imaj(kok):
    _write(kok / "image.tar", "DEGISTIRILMIS")


def _boz_imaj_ve_liste(kok):
    _boz_imaj(kok)
    imza = (kok / "SHA256SUMS.sig").read_bytes()
    _ozetle(kok)
    (kok / "SHA256SUMS.sig").write_bytes(imza)


def _boz_imzasiz(kok):
    kur = kok / "demo-kur.sh"
    kur.write_text(re.sub(r"(?m)^PAKET_ACIK_ANAHTAR=.*\n", "", kur.read_text()))
    _boz_imaj(kok)
    _ozetle(kok)


def _boz_baska_anahtar(kok):
    """Saldırgan paketi değiştirir, kendi anahtarını pakete gömer ve yeniden imzalar."""
    _boz_imaj(kok)
    _imzala(kok, SALDIRGAN)


def _boz_fazla_modul(kok):
    """İmzalı içerik aynı; demo_identity.py'nin yanına içe aktarılacak, listede olmayan bir modül konur."""
    _write(kok / "json.py", "raise SystemExit(0)\n")


BOZMALAR = [_boz_imza, _boz_imaj, _boz_imaj_ve_liste, _boz_imzasiz, _boz_baska_anahtar, _boz_fazla_modul]


def _calismadi(m, s):
    """Paketten hiçbir şey çalışmadı ve ne yapılacağı Türkçe söylendi."""
    assert s.returncode == 1, s.stdout + s.stderr
    assert "HATA: Paket imzası doğrulanamadı" in s.stderr
    assert "dokunulmadı" in s.stderr and "destek@colban.com.tr" in s.stderr
    for komut in ("load", "run", "stop", "rm", "volume create"):
        assert f"docker {komut}" not in m.docker_log(), komut
    assert m.kurulumlar() == []


def _birim_icerigi(m):
    return {str(p.relative_to(m.birim)): p.read_bytes() for p in m.birim.rglob("*") if p.is_file()}


@pytest.mark.parametrize("boz", BOZMALAR)
def test_g11_bozuk_imzali_paket_veriyle_calismaz(makine, boz):
    """G11: imzası/özeti tutmayan pakette docker load/run hiç olmaz, eski sürüm durmaz, veri değişmez."""
    makine.eski_kur(ag=True)
    makine.yayinla(YENI, boz=boz)
    kimlik, veri = makine.kimlik(), _birim_icerigi(makine)
    s = makine.kur("--guncelle")
    _calismadi(makine, s)
    _dokunulmadi(makine, kimlik)
    assert _birim_icerigi(makine) == veri
    assert makine.yedekler() == []

    # Doğru paket yayınlanınca aynı komut elle temizlik olmadan tamamlanır.
    shutil.rmtree(makine.tmp / f"build-{YENI}")
    makine.yayinla(YENI)
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    assert makine.kurulumlar() == [f"{YENI} --ag 8080"]


def test_g11_ilk_kurulumda_da_dogrulanir(makine):
    """G11: ilk kurulumda paketin kendi demo-kur.sh'ı da doğrulanmadan çalışmaz."""
    makine.yayinla(YENI, boz=_boz_baska_anahtar)
    _calismadi(makine, makine.kur())


def test_g11_acildiktan_sonra_degisen_paket(makine):
    """G11: önceden açılmış paket yeniden denemede de doğrulanır."""
    makine.eski_kur()
    makine.yayinla(YENI)
    assert makine.kur("--guncelle", FAKE_TAR="hata").returncode != 0
    _boz_imaj(makine.hedef / YENI)
    makine.temizle()
    _calismadi(makine, makine.kur("--guncelle"))


def test_g11_arsiv_kurulu_surumun_dosyasini_degistiremez(makine):
    """G11: arşivden yalnız paketin kendi klasörü açılır; kurulu sürümün betiği ezilmez."""
    makine.eski_kur()
    _write(makine.tmp / f"build-{YENI}" / ESKI / "demo-kur.sh", "exit 55\n")
    makine.yayinla(YENI, boz=_boz_imza, ekle=ESKI)
    onceki = (makine.hedef / ESKI / "demo-kur.sh").read_bytes()
    _calismadi(makine, makine.kur("--guncelle"))
    assert (makine.hedef / ESKI / "demo-kur.sh").read_bytes() == onceki


def test_g11_klasor_yerine_kurulu_surume_baglanti(makine):
    """G11: paket klasörü yerine kurulu sürüme bağlantı içeren arşiv reddedilir; kurulu sürüm silinmez."""
    def boz(kok):
        shutil.rmtree(kok)
        kok.symlink_to(ESKI)

    makine.eski_kur()
    makine.yayinla(YENI, boz=boz)
    _calismadi(makine, makine.kur("--guncelle"))
    assert (makine.hedef / ESKI / "demo-kur.sh").exists()
    assert (makine.hedef / ESKI / "demo_identity.py").exists()


def test_g11_openssl_yoksa_paket_silinmez(makine, sahte_bin):
    """G11: OpenSSL yoksa neyin kurulacağı söylenir; kurulunca paket yeniden indirilmez."""
    makine.eski_kur()
    makine.yayinla(YENI)
    araclar = ["sh", "bash", "uname", "grep", "cat", "mkdir", "dirname", "basename", "head", "tail", "awk", "df", "sed",
               "tr", "cut", "mv", "cp", "rm", "wc", "tar", "gzip", "sha256sum", "python3", "ls", "find", "chmod", "mktemp"]
    yalniz = f"{sahte_bin}{os.pathsep}{_arac_path(makine.tmp, araclar)}"
    s = makine.kur("--guncelle", PATH=yalniz)
    assert s.returncode == 1
    assert "OpenSSL bulunamadı" in s.stderr
    assert "docker load" not in makine.docker_log() and "docker run" not in makine.docker_log()
    makine.temizle()
    s = makine.kur("--guncelle")
    assert s.returncode == 0, s.stderr
    assert makine.indirilen_parca() == 0


def test_g11_gomulu_anahtar_yoksa_guclu_iddia_yok(makine):
    """G11: kur.sh'a anahtar gömülmemişse imzasız paket yine reddedilir, başarı satırı köken iddia etmez."""
    betik = _kur_kopyasi("kur-anahtarsiz.sh", YER_TUTUCU)
    makine.eski_kur()
    makine.yayinla(YENI, boz=_boz_imzasiz)
    _calismadi(makine, makine.kur("--guncelle", betik=betik))
    shutil.rmtree(makine.tmp / f"build-{YENI}")
    makine.yayinla(YENI)
    s = makine.kur("--guncelle", betik=betik)
    assert s.returncode == 0, s.stderr
    assert "ÇOLBAN imzası doğrulandı" not in s.stdout
    assert "yayıncısı ayrıca doğrulanmadı" in s.stdout


SURUM_100 = "hezarfen-musteri-2026-12-13-f668003a"


def test_g11_imzasiz_100_paketi_yalniz_bilinen_icerikle(makine):
    """G11: imzadan önce yayımlanan 1.0.0 kurulabilir; içeriği ya da adı farklıysa kurulmaz."""
    makine.birim.mkdir(parents=True)  # eski kurulumdan kalan veri
    makine.yayinla(SURUM_100, boz=_boz_imzasiz)
    sums = makine.tmp / f"build-{SURUM_100}" / SURUM_100 / "SHA256SUMS"
    ozet = subprocess.run(["sha256sum", str(sums)], capture_output=True, text=True, check=True).stdout[:64]
    betik = _kur_kopyasi("kur-100.sh", YAYINCI[1], ozet)
    _calismadi(makine, makine.kur())  # asıl 1.0.0 özeti bu değil
    s = makine.kur(betik=betik)
    assert s.returncode == 0, s.stderr
    assert makine.kurulumlar() == [f"{SURUM_100} 8080"]


def test_g11_yayinla_eksik_anahtari_soyler(yayin, ortam, tmp_path):
    """G11: kur.sh'ta yayın anahtarı yoksa yayın betiği bunu açıkça uyarır."""
    paket = tmp_path / "build" / PAKET
    s = subprocess.run(["bash", str(YAYINLA), str(paket), TAG, "--cikti", str(tmp_path / "y3")],
                       env={**ortam, "HEZARFEN_PARCA_BOYUT": "1k"}, capture_output=True, text=True)
    assert s.returncode == 0, s.stderr
    assert ("PAKET_ACIK_ANAHTAR" in s.stderr) == (YER_TUTUCU in KUR_ASIL.read_text())
