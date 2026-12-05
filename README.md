# VADR Malcolm NetBox Excel Importer (`VADR-Malcolm-Netbox_Import`)

![Version](https://img.shields.io/badge/version-1.4.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-green.svg)
![NetBox](https://img.shields.io/badge/NetBox-v4.x-blue.svg)
![License](https://img.shields.io/badge/license-MIT-lightgrey.svg)

A self-contained Python CLI tool and spreadsheet generator for **VADR** environments to import IPAM subnet prefixes, devices, attached network interfaces (`1000base-t`), and primary IPv4 addresses into a **Malcolm-hosted NetBox** instance using configuration stored directly inside the Excel workbook.

> **Note:** The ICS311 Defend the Arch (DtA) tooling (`netbox-v2` reset, Day 1 KYE seeding, Day 4 reconciliation, 75-point scorer, and live split-screen dashboard) has been split out into its own dedicated folder (`DTA-Malcolm-Netbox-Tools`) in `311_DTA_Resources`.

---

## Versioning & Changelog

- **Current Version**: `1.4.0` (tracked in [`VERSION`](VERSION) and [`pyproject.toml`](pyproject.toml)).
- **Changelog**: See [`CHANGELOG.md`](CHANGELOG.md) for version history.

---

## Key Features

- **3-Sheet Excel Workflow** (all configuration lives inside the workbook):
  - **Sheet 1 (`Config`)**: Environment settings (`CONFIG_VERSION`, `NETBOX_HOST`, `NETBOX_PATH`, `NETBOX_TOKEN`, `SITE_NAME`, `DEVICE_ROLE`, `MANUFACTURER`, `DEVICE_TYPE`, `INTERFACE_NAME`, `DEFAULT_SUBNET_MASK`, `VERIFY_SSL`). `NETBOX_HOST` defaults to `localhost` if left blank.
  - **Sheet 2 (`Devices`)**: 3-column device inventory list: `Device Name`, `IP Address`, `Overwrite`.
  - **Sheet 3 (`Prefixes`)**: 4-column IPAM subnet list: `Prefix`, `Description`, `Site`, `Status`.
- **IPAM Subnet Prefixes (`Prefixes` Sheet)**: Automatically creates or verifies NetBox IPAM prefixes (e.g., `192.168.70.0/24`) and binds them to specified sites before device imports.
- **Forced Overwrite Feature (`Overwrite = TRUE`)**: Unbinds the IP from its former device, clears the former device's `primary_ip4`, and re-assigns the IP to the target device.
- **Dynamic CIDR Mask Parsing**: Appends the default subnet mask (e.g., `/24`) if omitted, or preserves explicit masks (e.g., `192.168.1.5/16`).
- **Pre-Flight Validation (`validate`)**: Checks for missing names/IPs, duplicate names/IPs, and malformed IPv4/CIDR syntax prior to any API connection.
- **Idempotency & Malcolm Integration**: Prevents duplicate devices, interfaces, prefixes, or IPs; supports Malcolm's `/netbox/api/` reverse proxy path and SSL verification toggle.
- **Self-Healing Air-Gapped / Offline Deployment**:
  - Pre-packages Linux binary wheels (`manylinux2014_x86_64`, `manylinux_2_17_x86_64`, `manylinux_2_28_x86_64`, `manylinux2014_aarch64`, `manylinux_2_17_aarch64`) and pure-Python universal wheels.
  - 3-tier self-healing `install.sh`: standard `venv`, bundled standalone `virtualenv`, or isolated `./lib` target fallback.

---

## Quick Start Guide

### 1. Installation

#### Online Installation
```bash
pip install -e .
```

#### Air-Gapped Offline Installation (Malcolm / Isolated Linux Host)
Copy `dist/netbox_importer_offline_bundle.tar.gz` (or `.zip`) to the target host, extract, and run:
```bash
tar -xvf netbox_importer_offline_bundle.tar.gz
./install.sh
```
*The installer generates direct `./netbox-excel-importer` and `./run.sh` executables.*

---

### 2. Generate a Template Workbook

Generate a sample 3-sheet Excel workbook pre-populated with default `Config`, 10 sample devices, and IPAM prefixes:

```bash
netbox-excel-importer generate-template test_devices.xlsx
```

---

### 3. Spreadsheet Structure

#### Sheet 1: `Config`
| Setting Name | Default Value | Notes |
| :--- | :--- | :--- |
| `CONFIG_VERSION` | `1.2.0` | Template compatibility |
| `NETBOX_HOST` | `192.168.1.172` | Host IP / domain (defaults to `localhost` if blank) |
| `NETBOX_PATH` | `/netbox` | URL path prefix for Malcolm |
| `NETBOX_TOKEN` | `<api_token>` | NetBox API Token |
| `SITE_NAME` | `Malcolm Site` | NetBox Site |
| `INTERFACE_NAME` | `eth0` | Default interface name |
| `DEFAULT_SUBNET_MASK` | `/24` | Default CIDR suffix |
| `VERIFY_SSL` | `False` | SSL certificate verification |

#### Sheet 2: `Devices`
| Device Name | IP Address | Overwrite | Notes |
| :--- | :--- | :--- | :--- |
| `srv-sensor-01` | `192.168.70.164` | `FALSE` | Standard creation/verification |
| `hmi-term-01` | `192.168.70.189/16` | `FALSE` | Custom CIDR subnet mask preserved |
| `srv-custom-01` | `192.168.70.27` | `TRUE` | Forces unassignment from old device & re-assignment |

#### Sheet 3: `Prefixes`
| Prefix | Description | Site | Status |
| :--- | :--- | :--- | :--- |
| `192.168.70.0/24` | `Lab Test Devices Subnet` | `Malcolm Site` | `active` |
| `192.168.1.0/16` | `Corporate Infrastructure Subnet` | `Malcolm Site` | `active` |

---

### 4. Validate & Import

```bash
# Pre-flight validation (no NetBox connection required)
netbox-excel-importer validate test_devices.xlsx

# Dry-run preview (no changes written to NetBox)
netbox-excel-importer import test_devices.xlsx --dry-run

# Live import
netbox-excel-importer import test_devices.xlsx
```

---

## Testing & Offline Bundle Build

```bash
# Run unit tests
python -m unittest discover -s tests

# Rebuild air-gapped deployment bundles (dist/netbox_importer_offline_bundle.{tar.gz,zip})
python build_offline_bundle.py
```
