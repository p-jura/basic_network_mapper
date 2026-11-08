"""Generate a versioned Windows build kit from explicit local inputs."""
from pathlib import Path
import shutil,zipfile,hashlib,json,re
import argparse,tomllib

p=argparse.ArgumentParser(description=__doc__)
for name in ['previous-zip','build-wheels','runtime-materials','output','source-revision']:p.add_argument('--'+name,required=True)
p.add_argument('--revision',default='',help='Optional kit revision, e.g. r1; does not change app version.')
args=p.parse_args()
if not re.fullmatch(r'[A-Za-z0-9._+\-]{1,160}',args.source_revision):raise ValueError('INVALID_SOURCE_REVISION')
if args.revision and not re.fullmatch(r'[a-z0-9\-]{1,32}',args.revision):raise ValueError('INVALID_KIT_REVISION')
root=Path(__file__).resolve().parents[2]
version=tomllib.loads((root/'pyproject.toml').read_text(encoding='utf-8'))['project']['version']
output=Path(args.output).absolute();output.mkdir(parents=True,exist_ok=True)
suffix='-'+args.revision if args.revision else ''
kit=output/f'mapper-sieci-{version}-windows-x64-build-kit{suffix}';kit.mkdir()
repo=kit/'repo'
for name in ['src/mapper','packaging','tests','examples']:
 shutil.copytree(root/name,repo/name,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
for name in ['README.md','LICENSE','pyproject.toml']:shutil.copy2(root/name,repo/name)
shutil.copytree(Path(args.build_wheels),kit/'build-wheels')
shutil.copytree(Path(args.runtime_materials),kit/'runtime-materials')
with zipfile.ZipFile(Path(args.previous_zip)) as archive:
 prefix=archive.namelist()[0].split('/')[0]+'/'
 for name in archive.namelist():
  rel=name.removeprefix(prefix)
  if not name.startswith(prefix) or name.endswith('/'):continue
  if any(part in ('','..','.') for part in rel.split('/')) or '\\' in rel or ':' in rel:raise ValueError('INVALID_INPUT_ARCHIVE_PATH')
  if rel.startswith('wheelhouse/'):dest=kit/'runtime-wheels'/Path(rel).name
  elif rel.startswith(('licenses/','sources/')) or rel in ['THIRD_PARTY_NOTICES.md','license-review.json']:dest=kit/'materials'/rel
  else:continue
  dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(archive.read(name))
shutil.copy2(root/'packaging/standalone/BUDUJ_WINDOWS.cmd',kit/'BUDUJ_WINDOWS.cmd')
(kit/'BUILD_KIT.json').write_text(json.dumps({'version':version,'source_revision':args.source_revision,
 'kit_revision':args.revision,'type':'native Windows build kit; not ready executable'},indent=2)+'\n',encoding='utf-8')
(kit/'README.md').write_text(f'''# Zestaw budowania Windows x64 — {version}

Zestaw dla stanowiska budowania, bez gotowego Mapper.exe. Docelowy ZIP jest jeden dla Windows 10 22H2 x64 i Windows 11 x64; wymaga osobnego odbioru na obu systemach.

1. Przygotuj Python 3.13 x64 z launcherem py. Przyszły odbiorca Mapper.exe nie potrzebuje Pythona.
2. Rozpakuj cały zestaw do nowego lokalnego katalogu NTFS. Zachowaj wcześniejsze próby.
3. W cmd z tego folderu wykonaj BUDUJ_WINDOWS.cmd. Wersja i opis źródła są w BUILD_KIT.json.
4. Skrypt przygotuje materiały dokładnej wersji interpretera (możliwy HTTPS do oficjalnych źródeł), zainstaluje lokalne koła z hashami, wykona pip check i testy oraz zbuduje paczkę. Błąd testów zatrzyma build; nie omijaj go.
5. Wynik: dist/mapper-sieci-{version}-windows-x64-standalone.zip i suma SHA-256. Log PyInstaller: work/native/pyinstaller.log. W razie błędu zachowaj work i komunikat; nową próbę wykonaj w świeżym katalogu.
6. Rozpakuj cały wynikowy ZIP. Mapper.exe musi pozostać razem z _internal i innymi plikami. Pierwsze uruchomienie w cmd: Mapper.exe panel --offline. Instrukcja jest także w README/START_TUTAJ paczki.
7. Odbierz ten sam wynik osobno na Windows 10 i 11, w tym na stanowisku bez Pythona. Samo utworzenie zestawu na Macu nie oznacza natywnego builda Windows.

Panel {version}: wybierz projekt, sposób odkrywania i opisane formularze. Ikony i wyjaśniają ustawienia. Podgląd poprzedza jawny start; samo otwarcie programu nie skanuje sieci. Sekrety pozostają w ENV przygotowanym przed startem procesu; formularze zawierają wyłącznie nazwy tych zmiennych.

Kandydat wewnętrzny bez publicznego odbioru/podpisu. Nie wyłączaj ochrony systemu. L01 i sprzętowe odbiory pozostają otwarte. Nie przekazuj sekretów i danych LAN z logami. Poprawka socketpair jest już w testach tego zestawu; historyczny hotfix rc2 nie jest przeznaczony dla tej wersji.
''',encoding='utf-8')
files={x.relative_to(kit).as_posix():hashlib.sha256(x.read_bytes()).hexdigest() for x in kit.rglob('*') if x.is_file()}
(kit/'SHA256SUMS').write_text(''.join(f'{files[n]}  {n}\n' for n in sorted(files)),encoding='utf-8')
dest=output/(kit.name+'.zip')
with zipfile.ZipFile(dest,'x',zipfile.ZIP_DEFLATED) as archive:
 for path in sorted(kit.rglob('*')):
  if path.is_file():archive.write(path,kit.name+'/'+path.relative_to(kit).as_posix())
dest.with_suffix('.zip.sha256').write_text(hashlib.sha256(dest.read_bytes()).hexdigest()+'  '+dest.name+'\n',encoding='utf-8')
print(dest.name,dest.stat().st_size)
