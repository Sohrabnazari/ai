#!/usr/bin/env python3
"""Regression tests for portable machine profiles and bundles."""
import io,json,sys,tarfile,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT/"installer")); import machine

def sample(): return json.loads((ROOT/"profiles"/"claude-max.json").read_text(encoding="utf-8"))

class MachineTests(unittest.TestCase):
 def test_profile_validates(self): self.assertEqual(machine.validate_profile(sample())["id"],"claude-max-portable")
 def test_secret_fields_rejected(self):
  with self.assertRaises(machine.MachineError): machine.reject_secrets({"accessToken":"not-portable"})
 def test_export_import_round_trip(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d); src=root/"profile.json"; src.write_text(json.dumps(sample())); bundle=root/"profile.tar.gz"
   machine.create_bundle(src,bundle); installed=machine.install_bundle(bundle,root/"config")
   self.assertEqual(json.loads(installed.read_text())["id"],"claude-max-portable")
 def test_existing_profile_is_not_overwritten(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d); src=root/"profile.json"; src.write_text(json.dumps(sample())); bundle=root/"profile.tar.gz"
   machine.create_bundle(src,bundle); config=root/"config"; machine.install_bundle(bundle,config)
   with self.assertRaises(machine.MachineError): machine.install_bundle(bundle,config)
 def test_checksum_is_verified(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d); src=root/"profile.json"; src.write_text(json.dumps(sample())); bundle=root/"profile.tar.gz"; machine.create_bundle(src,bundle)
   corrupt=root/"bad.tar.gz"
   with tarfile.open(bundle,"r:gz") as a: entries={m.name:a.extractfile(m).read() for m in a.getmembers()}
   entries["profile.json"]+=b" "
   with tarfile.open(corrupt,"w:gz") as a:
    for name,data in entries.items():
     info=tarfile.TarInfo(name); info.size=len(data); a.addfile(info,io.BytesIO(data))
   with self.assertRaises(machine.MachineError): machine.read_bundle(corrupt)
 def test_unexpected_archive_members_are_rejected(self):
  with tempfile.TemporaryDirectory() as d:
   bundle=Path(d)/"bad.tar.gz"
   with tarfile.open(bundle,"w:gz") as a:
    data=b"x"; info=tarfile.TarInfo("../outside"); info.size=1; a.addfile(info,io.BytesIO(data))
   with self.assertRaises(machine.MachineError): machine.read_bundle(bundle)

if __name__=="__main__": unittest.main()
