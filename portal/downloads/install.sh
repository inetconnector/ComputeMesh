#!/usr/bin/env bash
# ==============================================================================
# ComputeMesh NodeOS: Automated Appliance Installer (Native AMD + NVIDIA Support)
# Supports: Mixed NVIDIA + AMD rigs, HiveOS, Ubuntu 22.04/24.04, Debian 12/13.
# Usage: curl -fsSL https://get.computemesh.net/install.sh | sudo bash
# ==============================================================================

set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
CYAN='\033[0;36m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${CYAN}"
cat << "EOF"
  ____                            _         __  __           _     
 / ___|___  _ __ ___  _ __  _   _| |_ ___  |  \/  | ___  ___| |__  
| |   / _ \| '_ ` _ \| '_ \| | | | __/ _ \ | |\/| |/ _ \/ __| '_ \ 
| |__| (_) | | | | | | |_) | |_| | ||  __/ | |  | |  __/\__ \ | | |
 \____\___/|_| |_| |_| .__/ \__,_|\__\___| |_|  |_|\___||___/_| |_|
                     |_|  NodeOS Provider Appliance (AMD + NVIDIA Native)
EOF
echo -e "${NC}"

if [ "$(id -u)" -ne 0 ]; then
    echo -e "${RED}[ERROR] This installer must be run as root (use sudo).${NC}"
    exit 1
fi

INSTALL_DIR="/opt/computemesh"
if [ -e "$INSTALL_DIR" ] || [ -L "$INSTALL_DIR" ]; then
    echo "[ERROR] $INSTALL_DIR already exists. Preserve it and use the signed update workflow."
    exit 1
fi

echo -e "${GREEN}[1/6] Detecting operating system and GPU hardware...${NC}"
IS_HIVEOS=false
if [ -f /hive/bin/hive ] || [ -d /hive-config ]; then
    IS_HIVEOS=true
    echo -e "${YELLOW}--> HiveOS environment detected! Applying non-destructive coexistence mode.${NC}"
fi

echo -e "${GREEN}[2/6] Installing base tools & multi-vendor driver dependencies...${NC}"
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq \
    curl \
    ca-certificates \
    pciutils \
    lshw \
    python3 \
    python3-venv \
    python3-pip \
    python3-cryptography \
    libgomp1 \
    mesa-vulkan-drivers \
    vulkan-tools \
    libvulkan1 \
    xz-utils \
    jq > /dev/null

# Detect GPU vendors after installing pciutils
HAS_NVIDIA=false
HAS_AMD=false
HAS_INTEL=false

if lspci -nn | grep -Ei "vga|3d|display" | grep -qi "10de:"; then
    HAS_NVIDIA=true
    echo -e "${GREEN}--> Detected NVIDIA GPU hardware!${NC}"
fi
if lspci -nn | grep -Ei "vga|3d|display" | grep -qi "1002:"; then
    HAS_AMD=true
    echo -e "${RED}--> Detected AMD Radeon GPU hardware (Polaris/Vega/RDNA)!${NC}"
fi
if lspci -nn | grep -Ei "vga|3d|display" | grep -qi "8086:"; then
    HAS_INTEL=true
    echo -e "${BLUE}--> Detected Intel GPU hardware!${NC}"
fi

# Install AMD-specific driver packages if AMD cards present
if [ "$HAS_AMD" = true ] && [ "$IS_HIVEOS" = false ]; then
    echo -e "${YELLOW}--> Installing AMD Vulkan/ROCm driver packages...${NC}"
    apt-get install -y -qq \
        libdrm-amdgpu1 \
        mesa-va-drivers \
        radeontop || true
fi

# Install NVIDIA-specific utilities if NVIDIA cards present
if [ "$HAS_NVIDIA" = true ] && [ "$IS_HIVEOS" = false ]; then
    echo -e "${YELLOW}--> Ensuring NVIDIA utilities & CUDA libraries are available...${NC}"
    apt-get install -y -qq \
        nvidia-utils-535 \
        nvidia-cuda-toolkit || true
fi

echo -e "${GREEN}[3/6] Deploying ComputeMesh Appliance into /opt/computemesh...${NC}"
mkdir -p "/etc/computemesh"
mkdir -p "/var/log/computemesh"
mkdir -p "/var/lib/computemesh/models"

WORK_DIR=$(mktemp -d)
STAGE=$(mktemp -d /opt/.computemesh-stage.XXXXXXXX)
trap 'rm -rf -- "$WORK_DIR" "$STAGE"' EXIT

# The installer is distributed as a single file. Authenticate the manifest
# against pinned keys before downloading or extracting any executable content.
cat > "$WORK_DIR/verify.py" <<'PY'
import hashlib
import json
import re
import sys
import tarfile
from pathlib import Path, PurePosixPath
from urllib.request import HTTPRedirectHandler, build_opener

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

TRUSTED_KEYS = (
    "0f559b72426bc24e12bd67790af054b2dba713bf0deb1bcc2faf0dfa1200f2bc",
    "9c2ae05b7a41391a904978c4581cc0e6c24bfc8dd980adebaed22d803c076812",
)
BASE = "https://mesh.inetconnector.com"
FILENAME = "computemesh-linux-x86_64.tar.gz"


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Release downloads must not redirect")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def verify_manifest(raw, trusted_keys=TRUSTED_KEYS):
    manifest = json.loads(raw, object_pairs_hook=unique_object)
    signature = manifest.pop("signature", None)
    key = manifest.get("public_key")
    if not isinstance(key, str) or key.lower() not in trusted_keys:
        raise ValueError("Untrusted release key")
    if not isinstance(signature, str) or not re.fullmatch(r"[0-9a-fA-F]{128}", signature):
        raise ValueError("Invalid release signature")
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(key)).verify(
        bytes.fromhex(signature), json.dumps(manifest, sort_keys=True).encode("utf-8")
    )
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:-rc\.\d+)?", str(manifest.get("version", ""))):
        raise ValueError("Invalid release version")
    item = manifest["platforms"]["linux-x64"]
    if (item.get("filename") != FILENAME or item.get("url") != f"{BASE}/downloads/{FILENAME}"
            or not re.fullmatch(r"[0-9a-f]{64}", str(item.get("sha256", "")))
            or type(item.get("size_bytes")) is not int
            or not 0 < item["size_bytes"] <= 2 * 1024**3):
        raise ValueError("Invalid signed Linux artifact metadata")
    return manifest["version"], item


def verify_archive(path, item):
    if path.stat().st_size != item["size_bytes"]:
        raise ValueError("Linux archive size mismatch")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != item["sha256"]:
        raise ValueError("Linux archive SHA-256 mismatch")


def unpack_archive(path, destination):
    # The destination must be a newly created, private directory.
    seen = set()
    total = 0
    with tarfile.open(path, "r:gz") as archive:
        for member in archive:
            name = member.name.rstrip("/")
            parts = PurePosixPath(name).parts
            if (not parts or name.startswith("/") or "\\" in name or ":" in name
                    or any(part in (".", "..") for part in parts) or name in seen
                    or not (member.isdir() or member.isfile())):
                raise ValueError(f"Unsafe archive entry: {member.name}")
            seen.add(name)
            total += member.size
            if total > 4 * 1024**3 or len(seen) > 100000:
                raise ValueError("Archive exceeds extraction limits")
            target = destination.joinpath(*parts)
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                stream = archive.extractfile(member)
                if stream is None:
                    raise ValueError("Unreadable archive entry")
                with stream, target.open("xb") as output:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                        output.write(chunk)
                target.chmod(0o755 if member.mode & 0o111 else 0o644)
    for required in ("requirements-linux.lock", "tools/appliance/hardware_detector.py",
                     "services/appliance_dashboard/server.py"):
        if not (destination / required).is_file():
            raise ValueError(f"Missing required release file: {required}")


def main(work, destination):
    opener = build_opener(NoRedirect())
    with opener.open(f"{BASE}/updates/version.json", timeout=60) as response:
        raw = response.read(1024 * 1024 + 1)
    if len(raw) > 1024 * 1024:
        raise ValueError("Release manifest is too large")
    version, item = verify_manifest(raw)
    archive = work / FILENAME
    remaining = item["size_bytes"]
    with opener.open(item["url"], timeout=120) as response, archive.open("xb") as output:
        while chunk := response.read(min(1024 * 1024, remaining + 1)):
            remaining -= len(chunk)
            if remaining < 0:
                raise ValueError("Linux archive exceeds signed size")
            output.write(chunk)
    verify_archive(archive, item)
    unpack_archive(archive, destination)
    print(f"Verified ComputeMesh release {version}")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
PY
python3 "$WORK_DIR/verify.py" "$WORK_DIR" "$STAGE"
chmod 0755 "$STAGE"
mv -T -n -- "$STAGE" "$INSTALL_DIR"
if [ -e "$STAGE" ]; then
    echo "[ERROR] Installation directory appeared during staging. Aborting."
    exit 1
fi

echo -e "${GREEN}[4/6] Creating Python runtime virtual environment...${NC}"
python3 -m venv "${INSTALL_DIR}/.venv"
"${INSTALL_DIR}/.venv/bin/python" -m pip --isolated install --require-hashes \
    --only-binary=:all: --index-url https://pypi.org/simple \
    -r "${INSTALL_DIR}/requirements-linux.lock" -q

echo -e "${GREEN}[5/6] Scanning native GPU hardware (AMD + NVIDIA) & configuring layer split...${NC}"
"${INSTALL_DIR}/.venv/bin/python" "${INSTALL_DIR}/tools/appliance/hardware_detector.py" \
    --output "/etc/computemesh/inventory.json"

RIG_JSON="/etc/computemesh/inventory.json"
TOTAL_GPUS=$(jq -r '.total_gpus' "$RIG_JSON" 2>/dev/null || echo "0")
TOTAL_VRAM=$(jq -r '.total_vram_bytes' "$RIG_JSON" 2>/dev/null || echo "0")
TOTAL_VRAM_GB=$((TOTAL_VRAM / 1024 / 1024 / 1024))
VENDOR_NV=$(jq -r '.vendor_breakdown.nvidia // 0' "$RIG_JSON" 2>/dev/null || echo "0")
VENDOR_AMD=$(jq -r '.vendor_breakdown.amd // 0' "$RIG_JSON" 2>/dev/null || echo "0")

echo -e "${CYAN}--> Rig Scan Complete: ${TOTAL_GPUS} Total GPUs (${TOTAL_VRAM_GB} GB Aggregate VRAM)${NC}"
echo -e "    • NVIDIA GPUs: ${CYAN}${VENDOR_NV}${NC}"
echo -e "    • AMD GPUs:    ${RED}${VENDOR_AMD}${NC}"

# Auto-Update Preference Prompt (Ed25519 Cryptographic Verification)
ENABLE_AUTO_UPDATE=true
if [ -t 0 ]; then
    read -r -p "Möchtest du automatische kryptografisch signierte Sicherheits- & Leistungsupdates aktivieren? [Y/n]: " update_choice || true
    if [[ "$update_choice" =~ ^[Nn]$ ]]; then
        ENABLE_AUTO_UPDATE=false
    fi
fi

python3 - "$ENABLE_AUTO_UPDATE" <<'PY'
import json
import os
import sys
import tempfile
from pathlib import Path

path = Path("/etc/computemesh/config.json")
data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
if not isinstance(data, dict):
    raise ValueError("Existing configuration must be a JSON object")
data["auto_update"] = sys.argv[1] == "true"
with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as tmp:
    json.dump(data, tmp, indent=2)
    tmp.write("\n")
os.replace(tmp.name, path)
PY

echo -e "${GREEN}[6/6] Installing systemd service units & desktop tray launcher...${NC}"

if [ -f "${INSTALL_DIR}/deploy/appliance/systemd/computemesh-node.service" ]; then
    cp -f "${INSTALL_DIR}/deploy/appliance/systemd/computemesh-node.service" /etc/systemd/system/computemesh-node.service
fi

cat << EOF > /etc/systemd/system/computemesh-dashboard.service
[Unit]
Description=ComputeMesh NodeOS Web Dashboard
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=${INSTALL_DIR}
ExecStart=${INSTALL_DIR}/.venv/bin/python ${INSTALL_DIR}/services/appliance_dashboard/server.py --host 127.0.0.1 --port 8080
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

if [ -f "${INSTALL_DIR}/deploy/appliance/desktop/computemesh-tray.desktop" ]; then
    mkdir -p /etc/xdg/autostart /usr/share/applications
    cp -f "${INSTALL_DIR}/deploy/appliance/desktop/computemesh-tray.desktop" /etc/xdg/autostart/computemesh-tray.desktop
    cp -f "${INSTALL_DIR}/deploy/appliance/desktop/computemesh-tray.desktop" /usr/share/applications/computemesh-tray.desktop
fi

systemctl daemon-reload
systemctl enable --now computemesh-dashboard.service
if [ -f /etc/systemd/system/computemesh-node.service ]; then
    systemctl enable --now computemesh-node.service
fi

echo ""
echo -e "${GREEN}================================================================${NC}"
echo -e "${GREEN}  ComputeMesh NodeOS (AMD + NVIDIA Native) is Online!           ${NC}"
echo -e "${GREEN}================================================================${NC}"
echo -e "  • Total GPUs Active:  ${CYAN}${TOTAL_GPUS} Cards${NC} (${VENDOR_NV} NVIDIA, ${VENDOR_AMD} AMD)"
echo -e "  • Cluster VRAM:       ${CYAN}${TOTAL_VRAM_GB} GB Total${NC}"
echo -e "  • Local Web Dashboard:${YELLOW} http://127.0.0.1:8080${NC}"
echo -e "  • Config File:        /etc/computemesh/config.json"
echo -e "${GREEN}================================================================${NC}"
echo ""
