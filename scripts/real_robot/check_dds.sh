#!/usr/bin/env bash
# Build a short-lived, subscriber-only probe against the selected Unitree SDK2.
set -euo pipefail
repo=$(cd -- "$(dirname -- "$(realpath -- "${BASH_SOURCE[0]}")")/../.." && pwd)
source "$repo/scripts/unitree_sdk2.sh"
select_unitree_sdk2
sdk=${UNITREE_SDK2_PREFIX:-/usr/local}
if [[ $# != 1 || ! $1 =~ ^[[:alnum:]_.-]{1,15}$ || $1 == lo || ! -f /sys/class/net/$1/operstate ]]; then
  echo "Usage: $0 <robot Ethernet interface>" >&2
  exit 2
fi
if [[ $(cat "/sys/class/net/$1/operstate") != up ]]; then
  echo "[FAIL] DDS: $1 link down. Check cable and network settings." >&2
  exit 1
fi
if ! unitree_sdk2_present "$sdk"; then
  echo "[FAIL] Unitree SDK2 missing in $sdk. Run ./boostup.sh first." >&2
  exit 1
fi
tmp=$(mktemp -d)
trap 'if [[ -f "$tmp/probe" ]]; then unlink "$tmp/probe"; fi; rmdir -- "$tmp"' EXIT
"${CXX:-c++}" -std=c++17 -pthread -I"$repo/anakin_env/include" \
  -I"$sdk/include" -I"$sdk/include/ddscxx" -L"$sdk/lib" -L"$sdk/lib64" \
  "$repo/scripts/real_robot/dds_probe.cpp" -lunitree_sdk2 -lddscxx -lddsc -o "$tmp/probe"
export LD_LIBRARY_PATH="$sdk/lib:$sdk/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export CYCLONEDDS_URI="<CycloneDDS><Domain><General><Interfaces><NetworkInterface name='$1'/></Interfaces></General></Domain></CycloneDDS>"
timeout -k 2s 12s "$tmp/probe" "$1"
