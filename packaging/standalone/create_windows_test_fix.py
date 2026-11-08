"""Package the small offline repair for the original rc2 Windows build kit."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

from resume_windows_test_fix import ORIGINAL_SHA256, RELATIVE_TEST, REVISION

ROOT = Path(__file__).resolve().parents[2]


def create(output):
    output.mkdir(parents=True, exist_ok=True)
    payload = output / "poprawka-windows-r1"
    payload.mkdir()
    fixed = (ROOT / "tests/critical/test_stage2.py").read_bytes()
    (payload / "test_stage2.py").write_bytes(fixed)
    shutil.copy2(ROOT / "packaging/standalone/resume_windows_test_fix.py", payload)
    manifest = {"target": RELATIVE_TEST, "original_sha256": ORIGINAL_SHA256,
                "fixed_sha256": hashlib.sha256(fixed).hexdigest(), "revision": REVISION,
                "scope": "test fixture only; production application unchanged"}
    (payload / "patch.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (payload / "NAPRAW_I_WZNOW_WINDOWS.cmd").write_bytes(b'''@echo off\r
setlocal\r
set "KIT=%~dp0.."\r
if not exist "%KIT%\\work\\build-env\\Scripts\\python.exe" (\r
 echo Brak work\\build-env. Skopiuj folder poprawka-windows-r1 obok BUDUJ_WINDOWS.cmd w zestawie po bledzie testow.\r
 pause\r
 exit /b 2\r
)\r
"%KIT%\\work\\build-env\\Scripts\\python.exe" "%~dp0resume_windows_test_fix.py" --kit "%KIT%"\r
set "RESULT=%ERRORLEVEL%"\r
if not "%RESULT%"=="0" echo Wznowienie nieudane. Zachowaj komunikaty i caly katalog work.\r
if "%RESULT%"=="0" echo Sukces. ZIP aplikacji znajduje sie w katalogu dist zestawu.\r
pause\r
exit /b %RESULT%\r
''')
    (payload / "README.md").write_text('''# Poprawka testów Windows rc2 — r1

Dotyczy błędu „Tests must not open network connections” przy socket._fallback_socketpair,
21 niepowodzeń testów i zatrzymania BUDUJ_WINDOWS.cmd przed PyInstaller.
Biblioteki są już zainstalowane; nie instaluj ponownie Pythona i nie usuwaj work.

1. Skopiuj cały folder `poprawka-windows-r1` bezpośrednio do folderu istniejącego
   zestawu, obok `BUDUJ_WINDOWS.cmd`, `repo` i `work`.
2. W folderze poprawki uruchom dwuklikiem `NAPRAW_I_WZNOW_WINDOWS.cmd`.
   Nie twórz ani nie edytuj ręcznie plików .py. Okno pozostanie otwarte po zakończeniu.
3. Skrypt sprawdza hash oryginalnego testu i poprawki, zachowuje oryginał w
   `old/2026-11-01/windows-test-fix/`, zmienia tylko test i zapisuje WINDOWS_TEST_FIX.json.
   Oryginalny SHA256SUMS opisuje stan przed poprawką; nowy hash testu jest w tym receipt.
4. Ponownie wykonuje pip check i pełne testy, po ich sukcesie buduje Mapper.exe
   z istniejącego work/build-env. Bez instalowania bibliotek i bez sond LAN.
   Błąd testów zatrzymuje budowanie. Wcześniejszego wyniku PyInstaller nie nadpisuje.
5. Sukces: w `dist` zestawu powstaje `mapper-sieci-0.5.0rc2-windows-x64-standalone.zip`
   oraz suma SHA-256. Rozpakuj cały ZIP w nowym miejscu; Mapper.exe musi pozostać
   razem z _internal i resztą plików. Pierwszy odbiór bez sond: `Mapper.exe panel --offline`.
6. Jeśli jest błąd, zachowaj okno/komunikat i work. Nie omijaj testów, nie wyłączaj
   ochrony systemu. Ta poprawka obsługuje zatrzymanie przed rozpoczęciem PyInstaller.

Kod aplikacji, zależności, wersja 0.5.0rc2 i konfiguracja asyncio w produkcie bez zmian.
Poprawkę sprawdzono na macOS z wymuszonym mechanizmem socketpair Windows;
nie jest to odbiór natywnej aplikacji Windows 10/11. Pełny odbiór pozostaje otwarty.
''', encoding="utf-8")
    (payload / "LICENSE").write_bytes((ROOT / "LICENSE").read_bytes())
    sums = "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n"
                   for p in sorted(payload.iterdir()) if p.is_file())
    (payload / "SHA256SUMS").write_text(sums, encoding="utf-8")
    dest = output / "mapper-sieci-0.5.0rc2-windows-test-fix-r1.zip"
    with zipfile.ZipFile(dest, "x", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(payload.iterdir()):
            archive.write(path, payload.name + "/" + path.name)
    digest = hashlib.sha256(dest.read_bytes()).hexdigest()
    dest.with_suffix(".zip.sha256").write_text(digest + "  " + dest.name + "\n", encoding="utf-8")
    print(json.dumps({"file": dest.name, "bytes": dest.stat().st_size, "sha256": digest}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    create(parser.parse_args().output)
