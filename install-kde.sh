#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
KDE_DIR="${SCRIPT_DIR}/kde"
THEMES=("BlueArchive" "BlueArchive-Mini" "BlueArchive-Millennium")

TARGET_DIR="${HOME}/.local/share/icons"
UNINSTALL=0

usage() {
    cat <<'EOF'
Usage: ./install-kde.sh [OPTIONS]

Install or uninstall the Blue Archive KDE Plasma Xcursor themes:
  - BlueArchive
  - BlueArchive-Mini
  - BlueArchive-Millennium

Options:
  --system     Install into /usr/share/icons/ instead of ~/.local/share/icons/
  --uninstall  Remove installed themes from the target icons directory
  -h, --help   Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --system)
            TARGET_DIR="/usr/share/icons"
            shift
            ;;
        --uninstall)
            UNINSTALL=1
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "Unknown option: $1" >&2
            usage >&2
            exit 1
            ;;
    esac
done

if [[ "${UNINSTALL}" -eq 1 ]]; then
    for theme in "${THEMES[@]}"; do
        dst="${TARGET_DIR}/${theme}"
        if [[ -e "${dst}" || -L "${dst}" ]]; then
            rm -rf "${dst}"
            echo "Removed: ${dst}"
        else
            echo "Not found (skipped): ${dst}"
        fi
    done
    exit 0
fi

for theme in "${THEMES[@]}"; do
    if [[ ! -d "${KDE_DIR}/${theme}" ]]; then
        echo "Missing theme directory: ${KDE_DIR}/${theme}" >&2
        echo "Run 'python3 scripts/build_kde_cursors.py' first." >&2
        exit 1
    fi
done

mkdir -p "${TARGET_DIR}"

for theme in "${THEMES[@]}"; do
    src="${KDE_DIR}/${theme}"
    dst="${TARGET_DIR}/${theme}"
    rm -rf "${dst}"
    cp -a "${src}" "${dst}"
    echo "Installed: ${dst}"
done

cat <<'EOF'

Done! To apply a cursor theme in KDE Plasma:
  1. Open System Settings -> Colors & Themes -> Cursors (or Appearance -> Cursors),
     then select "Blue Archive", "Blue Archive Mini", or "Blue Archive (Millennium Edition)".
  2. Or apply via CLI:
     plasma-apply-cursortheme BlueArchive
     plasma-apply-cursortheme BlueArchive-Mini
     plasma-apply-cursortheme BlueArchive-Millennium
EOF
