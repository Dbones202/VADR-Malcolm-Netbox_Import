# Changelog — VADR Malcolm NetBox Excel Importer

All notable changes to the **VADR Malcolm NetBox Excel Importer** (`VADR-Malcolm-Netbox_Import`) project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.4.0] - 2026-12-04

### Changed
- **Repository Split & Cleanup for VADR (`VADR-Malcolm-Netbox_Import`)**:
  - Split the ICS311 Defend the Arch (DtA) `netbox-v2` classroom suite (reset, Day 1 KYE seeding, Day 4 reconciliation, scorer, live dashboard, permissions, source materials, and offline bundles) out into `311_DTA_Resources/DTA-Malcolm-Netbox-Tools/`.
  - Renamed project documentation, workspace file, and repository to `VADR-Malcolm-Netbox_Import`, focusing cleanly on the Excel-to-Malcolm NetBox importer (`netbox-excel-importer`).
  - Synchronized package version to `1.4.0` across `VERSION`, `pyproject.toml`, and `src/netbox_importer/version.py`.
- **Offline Bundler & Template Hardening (`build_offline_bundle.py`, `template_generator.py`)**:
  - Replaced the hardcoded hex token in `template_generator.py` and `test_devices.xlsx` with `<your_netbox_api_token>`.
  - Normalized archived `.sh` scripts to LF line endings with `0755` executable mode in both `.tar.gz` and `.zip` archives, and added `.gitattributes` enforcing LF for shell scripts.
  - Targeted Python `3.10+` (`manylinux2014_x86_64` + `aarch64`) when downloading universal and binary wheels so offline installation resolves cleanly across Python 3.10–3.14.
  - Removed the DtA/Acme `Netbox_Worksheet.xlsx` file from bundle packaging, included `VERSION`, and filtered out `__pycache__` / `*.egg-info` artifacts before rebuilding `dist/netbox_importer_offline_bundle.{tar.gz,zip}`.

### Removed
- Removed all DtA / ICS311 `netbox_importer_v2` source code, tests, `deploy/dta-netbox-v2/`, `v2_reports/`, `v2_source_materials/`, `dta-netbox-v2-offline.*`, `build_dta_offline_bundle.py`, `netbox-v2.sh`, `Netbox_Worksheet.xlsx`, `.env.example`, `KYE_DAY1_CHALLENGE_AND_SCORING.md`, and `DAY4_RECONCILIATION.md`.

---

## [1.3.0] - 2026-08-20

### Added
- **Self-Healing Multi-Tier Offline Installer (`install.sh`)**:
  - Implemented 3-tier installation engine for air-gapped Linux environments: native `python3 -m venv`, bundled standalone `virtualenv`, or isolated `./lib` target fallback.
  - Automated executable wrapper creation (`netbox-excel-importer` and `run.sh`).
- **Enhanced Offline Bundler (`build_offline_bundle.py`)**:
  - Packages universal dependencies alongside multi-version Linux binary wheels (`manylinux2014_x86_64`, `manylinux_2_17_x86_64`, `manylinux_2_28_x86_64`, `manylinux2014_aarch64`, `manylinux_2_17_aarch64`) for Python 3.8 through 3.14, plus standalone `virtualenv`.

### Fixed
- Fixed relative package imports in unit test suite (`tests/test_validator.py`).
- Synchronized repository and package metadata across `VERSION`, `pyproject.toml`, and `src/netbox_importer/`.

---

## [1.2.0] - 2026-08-07

### Added
- **IPAM Prefixes Sheet (`Prefixes`)**:
  - Added Sheet 3 `Prefixes` to the template spreadsheet (`Prefix`, `Description`, `Site`, `Status`).
  - Pre-flight CIDR validation using `ipaddress.ip_network` and internal duplicate prefix detection.
  - Core importer creates or verifies NetBox IPAM prefixes prior to device imports.
- Updated `generate-template` command to output `Prefixes` sheet with `CONFIG_VERSION = 1.2.0`.

---

## [1.1.0] - 2026-08-07

### Added
- **`Overwrite` Column Support**:
  - Added a 3rd column `Overwrite` (`TRUE` / `FALSE`) to the `Devices` sheet to force-unbind and reassign existing IPs when needed.

---

## [1.0.0] - 2026-08-07

### Added
- **Initial Release of NetBox Excel Device Importer CLI (`v1.0.0`)**.
- Spreadsheet template generator (`generate-template`), pre-flight validator (`validate`), idempotent NetBox API importer (`import` with `--dry-run`), and air-gapped offline bundler (`build_offline_bundle.py`, `install.sh`, `install.ps1`).
