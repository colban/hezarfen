"""hezarfen-kurulum betiklerinin uçtan uca testleri.

Testler gerçek docker/curl/gh çalıştırmaz: PATH'e sahte araçlar konur.
Gerçek sha256sum, tar ve split kullanılır.
"""

import os
import shutil
import subprocess
import textwrap
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
KUR = REPO_ROOT / "kur.sh"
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
    --retry) shift 2; continue ;;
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
    _write(kok / "SHA256SUMS", "0000  image.tar\n")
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
