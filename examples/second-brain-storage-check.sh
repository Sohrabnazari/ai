#!/usr/bin/env bash
# Read-only workstation storage preflight. It never creates, deletes, or moves files.
set -euo pipefail

fail() {
  printf 'ERROR: %s\n' "$*" >&2
  exit 1
}

MOUNT_POINT="${SBC_HDD_MOUNT:-/mnt/brain-data}"
EXPECTED_UUID="${SBC_HDD_UUID:?Set SBC_HDD_UUID to the verified filesystem UUID}"
HDD_ROOT="${SBC_HDD_ROOT:-$MOUNT_POINT/second-brain}"
SSD_WORKSPACE="${SBC_SSD_WORKSPACE:?Set SBC_SSD_WORKSPACE to the SSD workspace}"
LINK="$SSD_WORKSPACE/storage/originals"
EXPECTED_ORIGINALS="$HDD_ROOT/originals"

command -v findmnt >/dev/null || fail "findmnt is required"
mountpoint -q "$MOUNT_POINT" || fail "HDD is not mounted at $MOUNT_POINT"

ACTUAL_TARGET="$(findmnt -nro TARGET --target "$MOUNT_POINT")"
[[ "$ACTUAL_TARGET" == "$MOUNT_POINT" ]] || fail "Expected exact mount at $MOUNT_POINT; found $ACTUAL_TARGET"

ACTUAL_FS="$(findmnt -nro FSTYPE --target "$MOUNT_POINT")"
[[ "$ACTUAL_FS" == "ext4" ]] || fail "Expected ext4; found $ACTUAL_FS"

ACTUAL_UUID="$(findmnt -nro UUID --target "$MOUNT_POINT")"
[[ "$ACTUAL_UUID" == "$EXPECTED_UUID" ]] || fail "Mounted UUID does not match configured HDD UUID"

[[ -d "$EXPECTED_ORIGINALS" ]] || fail "HDD originals directory is missing"
[[ -L "$LINK" ]] || fail "SSD-visible originals symlink is missing"

RESOLVED="$(readlink -f "$LINK")"
EXPECTED_RESOLVED="$(readlink -f "$EXPECTED_ORIGINALS")"
[[ "$RESOLVED" == "$EXPECTED_RESOLVED" ]] || fail "Originals symlink resolves to an unexpected location"

case "$RESOLVED/" in
  "$EXPECTED_RESOLVED/"*) ;;
  *) fail "Resolved originals path escapes configured HDD root" ;;
esac

[[ -r "$RESOLVED" ]] || fail "Originals directory is not readable"

printf 'Storage preflight passed.\n'
printf 'Mount: %s\nFilesystem: %s\nUUID: %s\nOriginals: %s\n' \
  "$MOUNT_POINT" "$ACTUAL_FS" "$ACTUAL_UUID" "$RESOLVED"
