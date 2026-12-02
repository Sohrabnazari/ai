#!/usr/bin/env bash
# Read-only P1.1 storage discovery. No mount, filesystem, or file mutations.
set -euo pipefail

fail() {
  printf 'ERROR: %s\n' "$*" >&2
  exit 2
}

usage() {
  cat <<'USAGE'
Usage:
  second-brain-storage-discover.sh --target PATH [--show-uuid]

Collects read-only lsblk, findmnt, and df evidence for the filesystem that
contains PATH. UUIDs are omitted by default. --show-uuid reveals the actual
filesystem UUID in terminal output; treat that output as private host data.

No sudo is used. No disk, mount, file, or configuration is changed.
USAGE
}

TARGET="${SBC_DISCOVERY_TARGET:-}"
SHOW_UUID=false

while (($#)); do
  case "$1" in
    --target)
      (($# >= 2)) || fail "--target requires a path"
      TARGET="$2"
      shift 2
      ;;
    --show-uuid)
      SHOW_UUID=true
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      fail "unknown argument: $1"
      ;;
  esac
done

[[ -n "$TARGET" ]] || fail "provide --target PATH or SBC_DISCOVERY_TARGET"
[[ -d "$TARGET" ]] || fail "target must be an existing directory: $TARGET"

for required in lsblk findmnt df; do
  command -v "$required" >/dev/null 2>&1 || fail "$required is required"
done

LSBLK_COLUMNS="NAME,SIZE,FSTYPE,LABEL,MOUNTPOINTS"
FINDMNT_COLUMNS="TARGET,SOURCE,FSTYPE,OPTIONS"
if [[ "$SHOW_UUID" == true ]]; then
  LSBLK_COLUMNS+=",UUID"
  FINDMNT_COLUMNS+=",UUID"
fi

printf 'Second Brain Core — P1.1 storage discovery\n'
printf 'Target directory: %s\n' "$TARGET"
if [[ "$SHOW_UUID" == true ]]; then
  printf 'UUID visibility: enabled (keep this report private)\n'
else
  printf 'UUID visibility: redacted (default)\n'
fi

printf '\n== Block devices ==\n'
lsblk -o "$LSBLK_COLUMNS"

printf '\n== Filesystem containing target (findmnt --target) ==\n'
findmnt --target "$TARGET" -o "$FINDMNT_COLUMNS" ||
  fail "could not resolve the filesystem containing $TARGET"

printf '\n== Exact mount-point check ==\n'
if findmnt --mountpoint "$TARGET" -o "$FINDMNT_COLUMNS"; then
  printf 'Target is an exact mount point.\n'
else
  printf 'Target is a directory inside another mount; it is not an exact mount point.\n'
fi

printf '\n== Capacity and filesystem type ==\n'
df -hT -- "$TARGET"

printf '\nDiscovery completed. Review device, filesystem, UUID (if enabled), mount target, and available capacity before planning any change.\n'
