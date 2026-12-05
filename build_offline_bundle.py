"""Script to download Linux & universal wheel dependencies and build an offline, air-gapped deployment bundle."""
import io
import os
import shutil
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

ROOT_DIR = Path(__file__).parent.resolve()
WHEELS_DIR = ROOT_DIR / "wheels"
DIST_DIR = ROOT_DIR / "dist"

CORE_PACKAGES = [
    "pynetbox>=7.0.0",
    "openpyxl>=3.1.0",
    "rich>=13.0.0",
    "requests>=2.28.0",
    "urllib3>=1.26.0",
    "setuptools",
    "wheel",
    "pip",
    "packaging",
    "certifi",
    "idna",
    "et_xmlfile",
    "markdown-it-py",
    "mdurl",
    "pygments",
    # Standalone virtual environment creation dependencies (for minimal OS without python3-venv)
    "virtualenv",
    "distlib",
    "filelock",
    "platformdirs",
    "python-discovery",
]

# Target Python floor supported across Malcolm / Linux hosts and CI (3.10-3.14)
MIN_PYTHON_VERSION = "3.10"
LINUX_PYTHON_VERSIONS = ["3.10", "3.11", "3.12", "3.13", "3.14"]
LINUX_PLATFORMS = [
    "manylinux2014_x86_64",
    "manylinux_2_17_x86_64",
    "manylinux_2_28_x86_64",
    "manylinux2014_aarch64",
    "manylinux_2_17_aarch64",
]


def _is_excluded(path: Path) -> bool:
    parts = path.parts
    if any(p == "__pycache__" or p.endswith(".egg-info") for p in parts):
        return True
    return path.name == ".DS_Store" or path.suffix in {".pyc", ".pyo"}


def _read_normalized_bytes(fp: Path) -> bytes:
    """Return file bytes, normalizing shell scripts to LF line endings for Linux."""
    data = fp.read_bytes()
    if fp.suffix == ".sh":
        data = data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return data


def download_wheels():
    pip_exe = sys.executable
    if WHEELS_DIR.exists():
        shutil.rmtree(WHEELS_DIR)
    WHEELS_DIR.mkdir(parents=True, exist_ok=True)

    print(f"[1/4] Downloading wheel dependencies for offline Linux installation (Python {MIN_PYTHON_VERSION}+)...")
    # 1. Download universal & Linux wheels compatible with MIN_PYTHON_VERSION through 3.14
    print(f"      -> Downloading universal & pure-python wheels targeting Python {MIN_PYTHON_VERSION}...")
    cmd_universal = [
        pip_exe, "-m", "pip", "download",
        "-d", str(WHEELS_DIR),
        "--only-binary=:all:",
        "--platform", "manylinux2014_x86_64",
        "--python-version", MIN_PYTHON_VERSION,
        "--implementation", "cp",
        "--abi", f"cp{MIN_PYTHON_VERSION.replace('.', '')}",
        *CORE_PACKAGES,
    ]
    subprocess.run(cmd_universal, check=True)

    # 2. Download Linux binary wheels (charset_normalizer) for Python 3.10-3.14, x86_64 & aarch64
    print("      -> Downloading Linux binary wheels for Python 3.10-3.14 (x86_64 & aarch64)...")
    for py_ver in LINUX_PYTHON_VERSIONS:
        ver_short = py_ver.replace(".", "")
        for plat in LINUX_PLATFORMS:
            cmd_linux = [
                pip_exe, "-m", "pip", "download",
                "-d", str(WHEELS_DIR),
                "--only-binary=:all:",
                "--platform", plat,
                "--python-version", py_ver,
                "--implementation", "cp",
                "--abi", f"cp{ver_short}",
                "charset-normalizer",
            ]
            subprocess.run(cmd_linux, capture_output=True, check=False)

    # Also include pure-python charset-normalizer fallback wheel if published
    subprocess.run(
        [
            pip_exe, "-m", "pip", "download",
            "-d", str(WHEELS_DIR),
            "--only-binary=:all:",
            "--platform", "any",
            "--python-version", MIN_PYTHON_VERSION,
            "--no-deps",
            "charset-normalizer",
        ],
        capture_output=True,
        check=False,
    )

    # 3. Build wheel for netbox-excel-importer itself using offline build deps from WHEELS_DIR
    print("[2/4] Building netbox-excel-importer wheel package...")
    cmd_build_pkg = [
        pip_exe, "-m", "pip", "wheel",
        "--no-deps",
        "--no-index",
        "--find-links", str(WHEELS_DIR),
        "-w", str(WHEELS_DIR),
        str(ROOT_DIR),
    ]
    subprocess.run(cmd_build_pkg, check=True)

    wheel_count = len(list(WHEELS_DIR.glob("*.whl")))
    print(f"      Total offline wheel packages assembled: {wheel_count}")


def _add_file_to_tar(tar: tarfile.TarFile, fp: Path, arcname: str) -> None:
    data = _read_normalized_bytes(fp)
    info = tar.gettarinfo(str(fp), arcname=arcname)
    info.size = len(data)
    if fp.suffix in {".sh", ".ps1"}:
        info.mode = 0o755
    else:
        info.mode = 0o644
    tar.addfile(info, io.BytesIO(data))


def _add_file_to_zip(zipf: zipfile.ZipFile, fp: Path, arcname: str) -> None:
    data = _read_normalized_bytes(fp)
    zinfo = zipfile.ZipInfo.from_file(fp, arcname=arcname)
    zinfo.create_system = 3  # Unix, so Linux unzip honors POSIX permissions
    zinfo.compress_type = zipfile.ZIP_DEFLATED
    if fp.suffix in {".sh", ".ps1"}:
        zinfo.external_attr = (0o100755 << 16)
    else:
        zinfo.external_attr = (0o100644 << 16)
    zipf.writestr(zinfo, data)


def build_offline_bundle():
    print("=== Building VADR NetBox Importer Offline Deployment Bundle ===")

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    # Download dependencies & build package wheel
    download_wheels()

    # Files and directories to include in the bundle
    bundle_files = [
        "VERSION",
        "pyproject.toml",
        "README.md",
        "CHANGELOG.md",
        "install.sh",
        "install.ps1",
        "test_devices.xlsx",
        "src",
    ]

    # Collect deterministic file list (wheels + bundle_files)
    archive_entries: list[tuple[Path, str]] = []
    for whl in sorted(WHEELS_DIR.glob("*.whl")):
        archive_entries.append((whl, f"wheels/{whl.name}"))

    for item in bundle_files:
        item_path = ROOT_DIR / item
        if item_path.is_dir():
            for root, dirs, files in os.walk(item_path):
                dirs[:] = [d for d in sorted(dirs) if d != "__pycache__" and not d.endswith(".egg-info")]
                for file in sorted(files):
                    fp = Path(root) / file
                    if _is_excluded(fp):
                        continue
                    rel = fp.relative_to(ROOT_DIR).as_posix()
                    archive_entries.append((fp, rel))
        elif item_path.is_file():
            archive_entries.append((item_path, item_path.relative_to(ROOT_DIR).as_posix()))

    # Create .tar.gz archive
    tar_path = DIST_DIR / "netbox_importer_offline_bundle.tar.gz"
    print(f"[3/4] Creating tarball archive: {tar_path}...")
    with tarfile.open(tar_path, "w:gz") as tar:
        for fp, arcname in archive_entries:
            _add_file_to_tar(tar, fp, arcname)

    # Create .zip archive
    zip_path = DIST_DIR / "netbox_importer_offline_bundle.zip"
    print(f"[4/4] Creating zip archive: {zip_path}...")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
        for fp, arcname in archive_entries:
            _add_file_to_zip(zipf, fp, arcname)

    print("\n=== Offline Bundle Created Successfully! ===")
    print(f"Tarball (.tar.gz): {tar_path} ({tar_path.stat().st_size / (1024*1024):.2f} MB)")
    print(f"Zipfile (.zip):   {zip_path} ({zip_path.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    build_offline_bundle()
