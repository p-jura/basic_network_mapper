"""Repair only the known rc2 test guard, then resume a pre-PyInstaller failure."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

# The original rc2 test file is deliberately the only accepted replacement base.
ORIGINAL_SHA256 = "cd268cf27df3a25cad776aed1fec973c4a1109b152308436e14790c2fe9ebe79"
RELATIVE_TEST = "repo/tests/critical/test_stage2.py"
REVISION = "dda80d89d901e2a4fee5dc074c6c507130821315+windows-test-fix-r1"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def apply_fix(kit, payload):
    manifest = json.loads((payload / "patch.json").read_text(encoding="utf-8"))
    fixed = (payload / "test_stage2.py").read_bytes()
    if (manifest["original_sha256"] != ORIGINAL_SHA256
            or manifest["target"] != RELATIVE_TEST
            or manifest["fixed_sha256"] != sha(fixed)):
        raise ValueError("PATCH_PAYLOAD_MISMATCH")
    target = kit / RELATIVE_TEST
    original = target.read_bytes()
    if sha(original) not in (ORIGINAL_SHA256, sha(fixed)):
        raise ValueError("TEST_FILE_CHANGED_KEEP_YOUR_CHANGES")
    if original != fixed:
        backup = kit / "old/2026-11-01/windows-test-fix/test_stage2.py"
        backup.parent.mkdir(parents=True, exist_ok=True)
        if backup.exists():
            if backup.read_bytes() != original:
                raise ValueError("BACKUP_ALREADY_EXISTS_WITH_DIFFERENT_CONTENT")
        else:
            with backup.open("xb") as stream:
                stream.write(original)
        target.write_bytes(fixed)
    # Original SHA256SUMS remains a record of the kit before this explicit patch.
    (kit / "WINDOWS_TEST_FIX.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kit", type=Path, required=True)
    args = parser.parse_args()
    kit = args.kit.resolve()
    if sys.platform != "win32" or sys.version_info[:2] != (3, 13):
        raise ValueError("RESUME_REQUIRES_WINDOWS_PYTHON_3_13")
    python = kit / "work/build-env/Scripts/python.exe"
    if not python.is_file():
        raise ValueError("EXISTING_BUILD_ENV_MISSING_USE_FRESH_FIXED_KIT")
    if ((kit / "work/native").exists()
            or (kit / "dist/mapper-sieci-0.5.0rc2-windows-x64-standalone").exists()
            or (kit / "dist/mapper-sieci-0.5.0rc2-windows-x64-standalone.zip").exists()):
        raise ValueError("BUILD_ALREADY_STARTED_KEEP_OUTPUT_USE_FRESH_FIXED_KIT")
    apply_fix(kit, Path(__file__).resolve().parent)
    env = {**os.environ, "PIP_NO_INDEX": "1", "PIP_DISABLE_PIP_VERSION_CHECK": "1",
           "PYTHONNOUSERSITE": "1"}
    def run(argv):
        subprocess.run([str(python), *map(str, argv)], cwd=kit / "repo", env=env, check=True)
    print("Poprawka testow zastosowana. Sprawdzanie istniejacego srodowiska...", flush=True)
    run(["-m", "pip", "check"])
    run(["-m", "unittest", "discover", "-s", kit / "repo/tests/critical"])
    print("Testy OK. Natywne budowanie Mapper.exe...", flush=True)
    run([kit / "repo/packaging/standalone/build.py", "--work", kit / "work/native",
         "--output", kit / "dist", "--materials", kit / "materials",
         "--runtime-materials", kit / "runtime-materials", "--source-revision", REVISION])
    print("Budowanie zakonczone. Wynikowy ZIP i suma: " + str(kit / "dist"), flush=True)


if __name__ == "__main__":
    main()
