#!/usr/bin/env python3
"""Exercise P1.1 discovery output using harmless command stubs."""

from __future__ import annotations

import os
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "examples" / "second-brain-storage-discover.sh"
FAKE_UUID = "12345678-1234-1234-1234-123456789abc"


class StorageDiscoveryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.target = self.root / "existing-directory"
        self.target.mkdir()
        self._stub(
            "lsblk",
            """#!/usr/bin/env bash
printf 'lsblk %s\\n' "$*" >> "$DISCOVERY_CALL_LOG"
if [[ "$*" == *UUID* ]]; then
  printf 'NAME SIZE FSTYPE LABEL MOUNTPOINTS UUID\\ndisk 1T ext4 data /mnt/data %s\\n' "$FAKE_UUID"
else
  printf 'NAME SIZE FSTYPE LABEL MOUNTPOINTS\\ndisk 1T ext4 data /mnt/data\\n'
fi
""",
        )
        self._stub(
            "findmnt",
            """#!/usr/bin/env bash
printf 'findmnt %s\\n' "$*" >> "$DISCOVERY_CALL_LOG"
if [[ "$1" == '--mountpoint' ]]; then
  exit 1
fi
if [[ "$*" == *UUID* ]]; then
  printf 'TARGET SOURCE FSTYPE OPTIONS UUID\\n/mnt/data /dev/sdb1 ext4 rw %s\\n' "$FAKE_UUID"
else
  printf 'TARGET SOURCE FSTYPE OPTIONS\\n/mnt/data /dev/sdb1 ext4 rw\\n'
fi
""",
        )
        self._stub(
            "df",
            """#!/usr/bin/env bash
printf 'df %s\\n' "$*" >> "$DISCOVERY_CALL_LOG"
printf 'Filesystem Type Size Used Avail Use%% Mounted on\\n/dev/sdb1 ext4 1T 100G 900G 10%% /mnt/data\\n'
""",
        )
        self.call_log = self.root / "calls.log"

    def tearDown(self) -> None:
        self.temp.cleanup()

    def _stub(self, name: str, content: str) -> None:
        path = self.bin / name
        path.write_text(content, encoding="utf-8")
        path.chmod(0o755)

    def _run(self, *args: str) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["PATH"] = f"{self.bin}:{env['PATH']}"
        env["DISCOVERY_CALL_LOG"] = str(self.call_log)
        env["FAKE_UUID"] = FAKE_UUID
        return subprocess.run(
            ["bash", str(SCRIPT), *args],
            check=False,
            capture_output=True,
            text=True,
            env=env,
        )

    def test_default_report_redacts_uuid_and_is_read_only(self) -> None:
        result = self._run("--target", str(self.target))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("UUID visibility: redacted", result.stdout)
        self.assertNotIn(FAKE_UUID, result.stdout)
        self.assertIn("not an exact mount point", result.stdout)
        self.assertIn("Capacity and filesystem type", result.stdout)
        calls = self.call_log.read_text(encoding="utf-8")
        self.assertIn("NAME,SIZE,FSTYPE,LABEL,MOUNTPOINTS", calls)
        self.assertIn("TARGET,SOURCE,FSTYPE,OPTIONS", calls)
        self.assertNotIn("UUID", calls)

    def test_uuid_is_only_shown_when_explicitly_requested(self) -> None:
        result = self._run("--target", str(self.target), "--show-uuid")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(FAKE_UUID, result.stdout)
        calls = self.call_log.read_text(encoding="utf-8")
        self.assertIn("UUID", calls)

    def test_missing_target_fails_before_inspecting_devices(self) -> None:
        missing = self.root / "does-not-exist"
        result = self._run("--target", str(missing))
        self.assertEqual(result.returncode, 2)
        self.assertIn("existing directory", result.stderr)
        self.assertFalse(self.call_log.exists())

    def test_target_can_be_supplied_by_environment(self) -> None:
        env = os.environ.copy()
        env["PATH"] = f"{self.bin}:{env['PATH']}"
        env["DISCOVERY_CALL_LOG"] = str(self.call_log)
        env["FAKE_UUID"] = FAKE_UUID
        env["SBC_DISCOVERY_TARGET"] = str(self.target)
        result = subprocess.run(
            ["bash", str(SCRIPT)],
            check=False,
            capture_output=True,
            text=True,
            env=env,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(str(self.target), result.stdout)


if __name__ == "__main__":
    unittest.main()
