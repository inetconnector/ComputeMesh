#!/usr/bin/env bash
# ==============================================================================
# ComputeMesh Plesk Portal Synchronization & SSOT Deployment Script
# Targets:
#   - mesh.inetconnector.com        (/var/www/vhosts/inetconnector.com/site2)
#   - computemesh.inetconnector.com (/var/www/vhosts/inetconnector.com/site2)
#   - inetconnector.com             (/var/www/vhosts/inetconnector.com/httpdocs)
# ==============================================================================
set -euo pipefail

REPO_DIR="/opt/computemesh"
RUNTIME_DIR="/root/ComputeMesh"
SITE2_DIR="/var/www/vhosts/inetconnector.com/site2"
HTTPDOCS_DIR="/var/www/vhosts/inetconnector.com/httpdocs"
APPS_DIR="/var/www/vhosts/inetconnector.com/apps.inetconnector.com"
TODAY_DIR="/var/www/vhosts/inetconnector.com/today.inetconnector.com"
PLESK_USER="inetconnector"
PLESK_GROUP="psacln"
PLESK_WEBROOT_GROUP="psaserv"
DOWNLOADS_SRC="${REPO_DIR}/portal/downloads"
BACKUP_MODE="${COMPUTEMESH_BACKUP_MODE:-host-managed}"
BACKUP_ROOT="/var/backups/computemesh_portal"
TS="$(date -u +"%Y%m%d_%H%M%S")"
SITE2_BACKUP="${BACKUP_ROOT}/site2_${TS}.tar.gz"
HTTPDOCS_BACKUP="${BACKUP_ROOT}/httpdocs_${TS}.tar.gz"

echo "================================================================="
echo "ComputeMesh Plesk Portal Synchronization (SSOT -> Production)"
echo "Timestamp: $(date -u +"%Y-%m-%dT%H:%M:%SZ")"
echo "================================================================="

# 1. Require explicit, verified release tag (Never deploy untagged main or ambiguous refs)
RELEASE_TAG="${1:-}"
if [ -z "${RELEASE_TAG}" ]; then
  echo "Error: Explicit release tag required as first parameter."
  echo "Usage: $0 <release-tag> (e.g., $0 v1.2.187)"
  echo "Silent fallbacks or unverified HEAD deployments are strictly prohibited."
  exit 1
fi

if [[ ! "${RELEASE_TAG}" =~ ^v[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  echo "Error: Release tag '${RELEASE_TAG}' must follow semantic versioning (vX.Y.Z)."
  exit 1
fi

if [ ! -d "${REPO_DIR}" ]; then
  echo "Error: Repository directory ${REPO_DIR} does not exist."
  exit 1
fi

cd "${REPO_DIR}"
git fetch origin --tags

if ! git rev-parse -q --verify "refs/tags/${RELEASE_TAG}" >/dev/null; then
  echo "Error: Release tag 'refs/tags/${RELEASE_TAG}' does not exist on origin or local tag index."
  echo "Production deployment requires an explicit, annotated release tag."
  exit 1
fi

REMOTE_TAG_OBJECT="$(git ls-remote --tags origin "refs/tags/${RELEASE_TAG}" | cut -f1)"
if [ -z "${REMOTE_TAG_OBJECT}" ] || [ "${REMOTE_TAG_OBJECT}" != "$(git rev-parse "refs/tags/${RELEASE_TAG}")" ]; then
  echo "Error: Local tag does not match the tag on origin."
  exit 1
fi
if ! git merge-base --is-ancestor "refs/tags/${RELEASE_TAG}^{commit}" refs/remotes/origin/main; then
  echo "Error: Release tag is not on origin/main."
  exit 1
fi
if [ -n "$(git status --porcelain --untracked-files=all -- . ':(exclude)portal/downloads')" ] || \
   [ -n "$(git status --porcelain --untracked-files=no)" ]; then
  echo "Error: Deployment checkout has local changes. Preserve them before deploying."
  exit 1
fi

echo "[1/8] Checking out verified release tag (${RELEASE_TAG})..."
git checkout --no-overwrite-ignore --detach "refs/tags/${RELEASE_TAG}"

PORTAL_SRC="${REPO_DIR}/portal"
if [ ! -d "${PORTAL_SRC}" ]; then
  echo "Error: Portal source directory ${PORTAL_SRC} not found."
  exit 1
fi

if [ "${BACKUP_MODE}" != "host-managed" ] && [ "${BACKUP_MODE}" != "server" ]; then
  echo "Error: COMPUTEMESH_BACKUP_MODE must be 'host-managed' or 'server'."
  exit 1
fi

if [ ! -d "${DOWNLOADS_SRC}" ]; then
  echo "Error: Immutable release download source ${DOWNLOADS_SRC} not found."
  exit 1
fi

python3 -m tools.release.verify_portal_bundle \
  --repo-root "${REPO_DIR}" --tag "${RELEASE_TAG}" --artifacts-dir "${DOWNLOADS_SRC}"
python3 -m tools.release.check_release_sbom --repo-root "${REPO_DIR}"

# Sync signed version.json from the checked-out release into downloads/ before verifying.
tr -d '\r' < "${PORTAL_SRC}/updates/version.json" > "${DOWNLOADS_SRC}/version.json"

REQUIRED_DOWNLOADS=(
  "ComputeMesh-Setup-x64.exe"
  "computemesh-linux-x86_64.tar.gz"
  "computemesh-nodeos-x86_64.iso"
  "computemesh-nodeos-x86_64.img.xz"
  "computemesh-nodeos-runtime-x86_64.tar.gz"
  "computemesh-nodeos-x86_64.provenance.json"
  "install.sh"
  "ComputeMesh-Android.apk"
  "ComputeMesh-Android.aab"
  "ComputeMesh-Android.json"
  "version.json"
)
for asset in "${REQUIRED_DOWNLOADS[@]}"; do
  if [ ! -s "${DOWNLOADS_SRC}/${asset}" ]; then
    echo "Error: Required immutable release asset missing or empty: ${DOWNLOADS_SRC}/${asset}"
    exit 1
  fi
done

# Fail-closed integrity check: every artifact in DOWNLOADS_SRC and provenance.json
# must match the exact SHA-256 and byte size pinned in the signed updates/version.json.
python3 - "${PORTAL_SRC}/updates/version.json" "${DOWNLOADS_SRC}" <<'PYEOF'
import hashlib, json, sys
from pathlib import Path

manifest_path = Path(sys.argv[1])
downloads_dir = Path(sys.argv[2])
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

for key, info in manifest.get("platforms", {}).items():
    fname = info["filename"]
    fpath = downloads_dir / fname
    if not fpath.is_file():
        raise SystemExit(f"Error: Missing download artifact {fname} ({key})")
    actual_size = fpath.stat().st_size
    if actual_size != info["size_bytes"]:
        raise SystemExit(
            f"Error: Size mismatch for {fname}: expected {info['size_bytes']}, got {actual_size}"
        )
    actual_sha = sha256_file(fpath)
    if actual_sha != info["sha256"].lower():
        raise SystemExit(
            f"Error: SHA-256 mismatch for {fname}: expected {info['sha256']}, got {actual_sha}"
        )

prov = json.loads((downloads_dir / "computemesh-nodeos-x86_64.provenance.json").read_text(encoding="utf-8"))
iso_info = manifest["platforms"]["nodeos-iso"]
img_info = manifest["platforms"]["nodeos-img"]
if prov.get("artifacts", {}).get("iso", {}).get("sha256") != iso_info["sha256"]:
    raise SystemExit("Error: NodeOS provenance.json ISO SHA-256 disagrees with signed version.json")
if prov.get("artifacts", {}).get("img_xz", {}).get("sha256") != img_info["sha256"]:
    raise SystemExit("Error: NodeOS provenance.json IMG.XZ SHA-256 disagrees with signed version.json")
print(f"Verified all {len(manifest['platforms'])} release artifacts + NodeOS provenance against signed version.json ({manifest['version']}).")
PYEOF

# Do not let a portal sync replace an existing installer or image. A differing
# approved artifact must be preserved and staged by the authorized release flow
# before any webroot is changed.
python3 "${REPO_DIR}/tools/release/check_download_retention.py" \
  --manifest "${PORTAL_SRC}/updates/version.json" \
  "${DOWNLOADS_SRC}" "${SITE2_DIR}/downloads" "${HTTPDOCS_DIR}/downloads"

# 2. Select rollback policy before modifying production webroots.
# The default is host-managed: the server/provider backup is authoritative and
# no additional backup archive is left on the live server.
if [ "${BACKUP_MODE}" = "server" ]; then
  mkdir -p "${BACKUP_ROOT}"
else
  echo "Server-local portal backups disabled; relying on host-managed backups."
fi

rollback_and_exit() {
  echo "================================================================="
  echo "CRITICAL: Healthcheck failed! Initiating automatic rollback..."
  echo "================================================================="
  if [ "${BACKUP_MODE}" = "server" ] && [ -f "${SITE2_BACKUP}" ] && [ -d "${SITE2_DIR}" ]; then
    echo "Restoring site2 from ${SITE2_BACKUP}..."
    tar --exclude='downloads' -xzf "${SITE2_BACKUP}" -C "${SITE2_DIR}" || true
    chown -R "${PLESK_USER}:${PLESK_GROUP}" "${SITE2_DIR}" || true
    chown "${PLESK_USER}:${PLESK_WEBROOT_GROUP}" "${SITE2_DIR}" || true
    chmod 0750 "${SITE2_DIR}" || true
  fi
  if [ "${BACKUP_MODE}" = "server" ] && [ -f "${HTTPDOCS_BACKUP}" ] && [ -d "${HTTPDOCS_DIR}" ]; then
    echo "Restoring httpdocs from ${HTTPDOCS_BACKUP}..."
    tar --exclude='downloads' -xzf "${HTTPDOCS_BACKUP}" -C "${HTTPDOCS_DIR}" || true
    chown -R "${PLESK_USER}:${PLESK_GROUP}" "${HTTPDOCS_DIR}" || true
    chown "${PLESK_USER}:${PLESK_WEBROOT_GROUP}" "${HTTPDOCS_DIR}" || true
    chmod 0750 "${HTTPDOCS_DIR}" || true
  fi
  if [ "$EUID" -eq 0 ]; then
    systemctl restart computemesh-gateway.service || true
  fi
  echo "Rollback completed. Exiting with failure status."
  exit 1
}

# 3. Synchronize to site2 (mesh.inetconnector.com)
echo "[2/7] Staging and synchronizing portal assets to site2 (${SITE2_DIR})..."
if [ ! -d "${SITE2_DIR}" ]; then
  echo "Error: ${SITE2_DIR} not found; refusing partial production synchronization."
  exit 1
fi
if [ -d "${SITE2_DIR}" ]; then
  if [ "${BACKUP_MODE}" = "server" ]; then
    echo "Backing up site2 -> ${SITE2_BACKUP}..."
    if ! tar --exclude='downloads' --exclude='.git' -czf "${SITE2_BACKUP}" -C "${SITE2_DIR}" .; then
      echo "Error: Backup of site2 failed! Aborting before modifying production webroot."
      exit 1
    fi
    test -s "${SITE2_BACKUP}" || { echo "Error: site2 backup archive is empty!"; exit 1; }
  fi

  rsync -rlptDv \
    --no-perms --no-owner --no-group \
    --chmod=Du=rwx,Dgo=rx,Fu=rw,Fgo=r \
    --exclude='.git' \
    --exclude='downloads' \
    --exclude='__pycache__' \
    --exclude='*.py' \
    --exclude='__upload_tmp__' \
    "${PORTAL_SRC}/" "${SITE2_DIR}/"

  # Remove legacy root-level Python scripts and obsolete unversioned static files after successful sync
  rm -f "${SITE2_DIR}"/fleet_accounts.py \
        "${SITE2_DIR}"/passkey_routes.py \
        "${SITE2_DIR}"/mail_dispatcher.py \
        "${SITE2_DIR}"/routes_*.py \
        "${SITE2_DIR}"/server_core.py \
        "${SITE2_DIR}"/server.py \
        "${SITE2_DIR}"/__init__.py \
        "${SITE2_DIR}"/app.js \
        "${SITE2_DIR}"/style.css
  rm -rf "${SITE2_DIR}"/__pycache__ "${SITE2_DIR}"/tests "${SITE2_DIR}"/__upload_tmp__

  mkdir -p "${SITE2_DIR}/downloads"
  chown -R "${PLESK_USER}:${PLESK_GROUP}" "${SITE2_DIR}"
  chown "${PLESK_USER}:${PLESK_WEBROOT_GROUP}" "${SITE2_DIR}"
  chmod 0750 "${SITE2_DIR}"
fi

# 4. Synchronize to httpdocs (inetconnector.com)
echo "[3/7] Staging and synchronizing portal assets to httpdocs (${HTTPDOCS_DIR})..."
if [ ! -d "${HTTPDOCS_DIR}" ]; then
  echo "Error: ${HTTPDOCS_DIR} not found; refusing partial production synchronization."
  exit 1
fi
if [ -d "${HTTPDOCS_DIR}" ]; then
  if [ "${BACKUP_MODE}" = "server" ]; then
    echo "Backing up httpdocs -> ${HTTPDOCS_BACKUP}..."
    if ! tar --exclude='downloads' --exclude='.git' -czf "${HTTPDOCS_BACKUP}" -C "${HTTPDOCS_DIR}" .; then
      echo "Error: Backup of httpdocs failed! Aborting before modifying production webroot."
      exit 1
    fi
    test -s "${HTTPDOCS_BACKUP}" || { echo "Error: httpdocs backup archive is empty!"; exit 1; }
  fi

  rsync -rlptDv \
    --no-perms --no-owner --no-group \
    --chmod=Du=rwx,Dgo=rx,Fu=rw,Fgo=r \
    --exclude='.git' \
    --exclude='downloads' \
    --exclude='__pycache__' \
    --exclude='*.py' \
    --exclude='__upload_tmp__' \
    "${PORTAL_SRC}/" "${HTTPDOCS_DIR}/"

  rm -f "${HTTPDOCS_DIR}"/fleet_accounts.py \
        "${HTTPDOCS_DIR}"/passkey_routes.py \
        "${HTTPDOCS_DIR}"/mail_dispatcher.py \
        "${HTTPDOCS_DIR}"/routes_*.py \
        "${HTTPDOCS_DIR}"/server_core.py \
        "${HTTPDOCS_DIR}"/server.py \
        "${HTTPDOCS_DIR}"/__init__.py \
        "${HTTPDOCS_DIR}"/app.js \
        "${HTTPDOCS_DIR}"/style.css
  rm -rf "${HTTPDOCS_DIR}"/__pycache__ "${HTTPDOCS_DIR}"/tests "${HTTPDOCS_DIR}"/__upload_tmp__

  mkdir -p "${HTTPDOCS_DIR}/downloads"
  chown -R "${PLESK_USER}:${PLESK_GROUP}" "${HTTPDOCS_DIR}"
  chown "${PLESK_USER}:${PLESK_WEBROOT_GROUP}" "${HTTPDOCS_DIR}"
  chmod 0750 "${HTTPDOCS_DIR}"
fi

# 5. Synchronize the complete immutable release asset tree to both webroots.
# Existing downloads are retained. Update only the explicitly listed metadata.
echo "[4/7] Synchronizing signed immutable release downloads..."
for destination in "${SITE2_DIR}/downloads" "${HTTPDOCS_DIR}/downloads"; do
  mkdir -p "${destination}"
  rsync -rlptDv --no-perms --no-owner --no-group --chmod=Du=rwx,Dgo=rx,Fu=rw,Fgo=r --ignore-existing "${DOWNLOADS_SRC}/" "${destination}/"
  for metadata in index.html install.sh version.json ComputeMesh-Android.json computemesh-nodeos-x86_64.provenance.json test_compumesh_gen.jpg; do
    if [ -f "${DOWNLOADS_SRC}/${metadata}" ]; then
      rsync -lptDv --no-perms --no-owner --no-group --chmod=Fu=rw,Fgo=r "${DOWNLOADS_SRC}/${metadata}" "${destination}/"
    fi
  done
done
chown -R "${PLESK_USER}:${PLESK_GROUP}" "${HTTPDOCS_DIR}/downloads" "${SITE2_DIR}/downloads"
find "${SITE2_DIR}/downloads" "${HTTPDOCS_DIR}/downloads" -type d -exec chmod 0755 {} +
find "${SITE2_DIR}/downloads" "${HTTPDOCS_DIR}/downloads" -type f -exec chmod 0644 {} +
chown "${PLESK_USER}:${PLESK_WEBROOT_GROUP}" "${SITE2_DIR}" "${HTTPDOCS_DIR}"
chmod 0750 "${SITE2_DIR}" "${HTTPDOCS_DIR}"

# 6. Synchronize companion subdomain static assets, Nginx vhost configs & runtime tree
echo "[5/8] Synchronizing subdomain assets, Nginx vhost configs & /root/ComputeMesh runtime..."
if [ -d "${REPO_DIR}/infra/subdomains/apps" ] && [ -d "${APPS_DIR}" ]; then
  # Copy root portal assets for apps.inetconnector.com WITHOUT --delete so sub-app directories remain untouched.
  rsync -rlptDv --no-perms --no-owner --no-group \
    --chmod=Du=rwx,Dgo=rx,Fu=rw,Fgo=r \
    --exclude='vhost_nginx.conf' \
    --exclude='security.txt' \
    "${REPO_DIR}/infra/subdomains/apps/" "${APPS_DIR}/"
  mkdir -p "${APPS_DIR}/.well-known"
  if [ -f "${REPO_DIR}/infra/subdomains/apps/security.txt" ]; then
    tr -d '\r' < "${REPO_DIR}/infra/subdomains/apps/security.txt" > "${APPS_DIR}/.well-known/security.txt"
  fi
  chown -R "${PLESK_USER}:${PLESK_GROUP}" "${APPS_DIR}/.well-known"
  for f in "${REPO_DIR}/infra/subdomains/apps"/*; do
    bn="$(basename "$f")"
    if [ "$bn" != "vhost_nginx.conf" ] && [ "$bn" != "security.txt" ] && [ -e "${APPS_DIR}/${bn}" ]; then
      chown "${PLESK_USER}:${PLESK_GROUP}" "${APPS_DIR}/${bn}"
    fi
  done
  chown "${PLESK_USER}:${PLESK_WEBROOT_GROUP}" "${APPS_DIR}"
  chmod 0711 "${APPS_DIR}"
fi

if [ -f "${REPO_DIR}/infra/subdomains/today/security.txt" ] && [ -d "${TODAY_DIR}" ]; then
  mkdir -p "${TODAY_DIR}/.well-known"
  tr -d '\r' < "${REPO_DIR}/infra/subdomains/today/security.txt" > "${TODAY_DIR}/.well-known/security.txt"
  chown -R "${PLESK_USER}:${PLESK_GROUP}" "${TODAY_DIR}/.well-known"
  chmod 0755 "${TODAY_DIR}/.well-known"
  chmod 0644 "${TODAY_DIR}/.well-known/security.txt"
fi

if [ "$EUID" -eq 0 ]; then
  if [ -d "${RUNTIME_DIR}" ]; then
    rsync -rlptDv --delete \
      --exclude='.git' \
      --exclude='.venv' \
      --exclude='venv' \
      --exclude='data' \
      --exclude='logs' \
      --exclude='state' \
      --exclude='portal/downloads' \
      --exclude='services/mcp/dynamic' \
      --exclude='__pycache__' \
      --exclude='*.pyc' \
      --exclude='*.db' \
      --exclude='*.db-*' \
      --exclude='*.sqlite3*' \
      "${REPO_DIR}/" "${RUNTIME_DIR}/"
  fi

  MANIFEST_VER="$(python3 -c 'import json; print(json.load(open("'"${PORTAL_SRC}/updates/version.json"'"))["version"])' 2>/dev/null || echo "1.2.193")"
  if [ -d /etc/systemd/system/computemesh-autoupdate.service.d ]; then
    cat > /etc/systemd/system/computemesh-autoupdate.service.d/30-version-1221.conf <<EOF
[Service]
WorkingDirectory=/root/ComputeMesh
ExecStart=
ExecStart=/root/ComputeMesh/.venv/bin/python services/updater/auto_updater.py --daemon --interval 300 --version ${MANIFEST_VER}
Restart=always
RestartSec=30
EOF
    systemctl daemon-reload
  fi

  for vdom in inetconnector.com mesh.inetconnector.com ai.inetconnector.com; do
    if [ -d "/var/www/vhosts/system/${vdom}/conf" ]; then
      NEED_VDOM_RECONF=0
      if [ ! -f "/var/www/vhosts/system/${vdom}/conf/vhost_nginx.conf" ]; then
        NEED_VDOM_RECONF=1
      fi
      tr -d '\r' < "${PORTAL_SRC}/vhost_nginx.conf" > "/var/www/vhosts/system/${vdom}/conf/vhost_nginx.conf"
      if [ -f "/var/www/vhosts/system/${vdom}/conf/vhost_nginx_local.conf" ]; then
        printf '\ninclude /var/www/vhosts/system/%s/conf/vhost_nginx_local.conf;\n' "${vdom}" >> "/var/www/vhosts/system/${vdom}/conf/vhost_nginx.conf"
      fi
      if [ "${NEED_VDOM_RECONF}" -eq 1 ] && command -v plesk >/dev/null 2>&1; then
        plesk sbin httpdmng --reconfigure-domain "${vdom}" || true
      fi
    fi
  done
  if [ -f "${REPO_DIR}/infra/subdomains/apps/vhost_nginx.conf" ] && [ -d /var/www/vhosts/system/apps.inetconnector.com/conf ]; then
    NEED_APPS_RECONF=0
    if [ ! -f /var/www/vhosts/system/apps.inetconnector.com/conf/vhost_nginx.conf ]; then
      NEED_APPS_RECONF=1
    fi
    tr -d '\r' < "${REPO_DIR}/infra/subdomains/apps/vhost_nginx.conf" > /var/www/vhosts/system/apps.inetconnector.com/conf/vhost_nginx.conf
    if [ "${NEED_APPS_RECONF}" -eq 1 ] && command -v plesk >/dev/null 2>&1; then
      plesk sbin httpdmng --reconfigure-domain apps.inetconnector.com || true
    fi
  fi
  if [ -f "${REPO_DIR}/infra/subdomains/today/vhost_nginx.conf" ] && [ -d /var/www/vhosts/system/today.inetconnector.com/conf ]; then
    tr -d '\r' < "${REPO_DIR}/infra/subdomains/today/vhost_nginx.conf" > /var/www/vhosts/system/today.inetconnector.com/conf/vhost_nginx.conf
  fi
  nginx -t
  systemctl reload nginx
fi

# 7. Restart services with strict exit code checking
echo "[6/8] Restarting backend services..."
if [ "$EUID" -eq 0 ]; then
  if ! systemctl restart computemesh-gateway.service; then
    echo "Error: Failed to restart computemesh-gateway.service"
    rollback_and_exit
  fi
  if ! systemctl restart computemesh-autoupdate.service; then
    echo "Warning: Failed to restart computemesh-autoupdate.service"
  fi
  if systemctl list-unit-files computemesh-node.service >/dev/null 2>&1; then
    if ! systemctl restart computemesh-node.service; then
      echo "Warning: Failed to restart computemesh-node.service"
    fi
  fi
  echo "Backend services refreshed successfully."
else
  echo "Notice: Non-root execution. Skipping systemctl reload."
fi

# 8. Local gateway health verification (fail-closed)
echo "[7/8] Verifying local gateway health..."
if command -v curl >/dev/null 2>&1; then
  HEALTH_STATUS="000"
  for retry in {1..15}; do
    HEALTH_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8000/v1/models || echo "000")
    if [ "${HEALTH_STATUS}" = "200" ]; then
      break
    fi
    sleep 1
  done
  if [ "${HEALTH_STATUS}" != "200" ]; then
    echo "Error: Gateway local healthcheck failed with HTTP ${HEALTH_STATUS}."
    rollback_and_exit
  fi
  echo "Local Gateway Health HTTP Code: ${HEALTH_STATUS} [OK]"
fi

# 9. Public endpoint verification (fail-closed)
echo "[8/8] Verifying public endpoint HTTP status codes..."
if command -v curl >/dev/null 2>&1; then
  for url in \
    "https://mesh.inetconnector.com" \
    "https://inetconnector.com" \
    "https://inetconnector.com/de/" \
    "https://inetconnector.com/en/" \
    "https://inetconnector.com/openai-alternative-dsgvo" \
    "https://inetconnector.com/gpu-vermieten" \
    "https://inetconnector.com/modelle" \
    "https://inetconnector.com/cra/" \
    "https://inetconnector.com/sbom/computemesh-suite.cdx.json" \
    "https://inetconnector.com/sbom/computemesh-nodeos-community.cdx.json" \
    "https://inetconnector.com/updates/version.json" \
    "https://inetconnector.com/barrierefreiheit" \
    "https://inetconnector.com/kuendigung" \
    "https://inetconnector.com/.well-known/security.txt" \
    "https://inetconnector.com/sitemap.xml" \
    "https://apps.inetconnector.com/" \
    "https://apps.inetconnector.com/.well-known/security.txt" \
    "https://today.inetconnector.com/.well-known/security.txt" \
    "https://ai.inetconnector.com"; do
    code=$(curl -s -o /dev/null -w "%{http_code}" -L "$url" || echo "000")
    if [ "$code" != "200" ] && [ "$code" != "301" ] && [ "$code" != "302" ]; then
      echo "Error: Public endpoint ${url} failed with HTTP ${code}."
      rollback_and_exit
    fi
    echo "Endpoint ${url} -> HTTP ${code} [OK]"
  done
fi

echo "[9/9] Verifying live release manifests, downloads, SBOMs and VEX bytes..."
if ! python3 -m tools.release.verify_live_downloads --repo-root "${REPO_DIR}"; then
  echo "Error: Live release verification failed."
  rollback_and_exit
fi

echo "================================================================="
echo "Portal Synchronization Complete! Verified Release: ${RELEASE_TAG}"
echo "================================================================="
