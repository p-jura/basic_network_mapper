# Poprawka blokady testowej Windows — rc2, rewizja zestawu r1

Zakres: usunięcie blokady natywnego budowania zgłoszonej przez operatora. Bez zmian kodu aplikacji, zależności, protokołów i numeru 0.5.0rc2. Baza źródeł: `dda80d89d901e2a4fee5dc074c6c507130821315`; brak commita/push/tag po stronie agenta.

## Przyczyna potwierdzona logiem

Instalacja lokalnych kół, narzędzi budowania i aplikacji zakończyła się poprawnie. `pip check`: bez konfliktów. Z 63 testów 21 zakończyło się niepowodzeniem, 1 pominięto. PyInstaller nie został jeszcze uruchomiony.

`ProtectedTest` blokował każde `socket.socket.connect`. Windowsowy asyncio przy tworzeniu ProactorEventLoop używa `socket.socketpair`, a CPython realizuje tę parę przez własny listener TCP na loopback i połączenie z nim. Blokada zatrzymywała tworzenie pętli zdarzeń. Komunikaty „coroutine was never awaited”, brak `_ssock` i PANEL_JOB_FAILED były następstwami tego błędu fixture'u. Log nie dowodzi 21 niezależnych defektów produktu.

Źródła implementacji: [CPython 3.13 socket.py](https://github.com/python/cpython/blob/3.13/Lib/socket.py), [proactor_events.py](https://github.com/python/cpython/blob/3.13/Lib/asyncio/proactor_events.py). Weryfikację lokalną wykonano na Python 3.13.0.

## Najmniejsza zmiana

W `tests/critical/test_stage2.py` wyjątek dotyczy wyłącznie wywołania z oryginalnego kodu CPython `_fallback_socketpair`, jego socketu `csock` oraz dokładnego adresu i portu należącego do jego listenera `lsock` na 127.0.0.1 lub ::1. Identyfikujemy obiekt kodu funkcji, nie samą nazwę. Zwykły connect pozostaje zablokowany również do loopback; connect_ex i sendto pozostają zablokowane. Nie wyłączono ochrony na czas pracy wątków.

Nie pominięto testów, nie zmieniono produkcyjnej polityki asyncio i nie usunięto blokady dostępu do LAN. Dodano dwa krytyczne sprawdzenia: uruchomienie asyncio/wątku z wymuszoną implementacją socketpair Windows i odrzucenie zwykłych połączeń/wysyłania do adresu dokumentacyjnego oraz loopback.

## Weryfikacja wykonana

| Próba na macOS/Python 3.13.0 | Wynik |
|---|---|
| Przed poprawką, pełne 63 testy z `socket.socketpair = socket._fallback_socketpair` | Dokładnie 21 niepowodzeń, odtworzenie wskazanej blokady |
| Po poprawce, wymuszony fallback, pełny zestaw | 65/65 OK, 1,609 s |
| Po poprawce, zwykły socketpair, pełny zestaw | 65/65 OK, 1,597 s |
| `python -m pip check` w istniejącym build-env | Bez konfliktów |
| Naprawa w syntetycznym katalogu: backup, ponowienie, zachowanie własnych zmian | OK |
| Kolejność wznowienia na atrapach subprocess: błąd testów blokuje build | OK |
| Istniejący natywny wynik nie zostaje nadpisany | OK |
| Natywne cmd/PyInstaller na Windows po poprawce | NIEWYKONANE — wymaga ponowienia przez operatora |

Początkowa próba w sandboxie została zatrzymana przez zakaz lokalnego bind. Właściwe odtworzenie i regresję wykonano po zezwoleniu na lokalny kanał IPC. Nie wykonano sond LAN ani połączeń do urządzeń. Wymuszony socketpair na macOS odtwarza konkretną przyczynę, lecz nie emuluje całego Windows/Proactor/DLL/NTFS.

Komendy regresji (interpreter istniejącego środowiska budowania):

```sh
PYTHONPATH=src python -m unittest discover -s tests/critical
PYTHONPATH=src python -c 'import socket,unittest,sys; socket.socketpair=socket._fallback_socketpair; r=unittest.TextTestRunner().run(unittest.defaultTestLoader.discover("tests/critical")); sys.exit(not r.wasSuccessful())'
python -m pip check
```

## Przekazanie

W `dist/etap-5a-2026-11-01/`:

- `mapper-sieci-0.5.0rc2-windows-test-fix-r1.zip`: mała poprawka i wznowienie z istniejącego work/build-env. Zawiera README, gotowy .cmd, Python stdlib, test i manifest hashy. Backup starego testu w old; brak reinstalacji bibliotek. Pierwotny SHA256SUMS zestawu pozostaje historyczny, zmiana ma osobny WINDOWS_TEST_FIX.json.
- `mapper-sieci-0.5.0rc2-windows-x64-build-kit-r1.zip`: pełny poprawiony zestaw dla nowego katalogu. Oryginalnego build-kit.zip nie nadpisano. Nie używaj go do nowej próby bez poprawki.
- Obok każdego ZIP jest `.zip.sha256`; zbiorczy `ARTEFAKTY.json` zawiera dokładne rozmiary i sumy. Źródłowe generatory: `packaging/standalone/create_windows_test_fix.py` oraz `create_windows_kit.py --revision r1`.

[Instrukcja operatora krok po kroku](BUDOWANIE_I_ODBIOR_WINDOWS.md#wznowienie-twojej-próby-po-błędzie-21-testów). Poprawka odmawia podmiany innego testu niż dokładny oryginał rc2 lub już poprawiony plik. Zatrzymanie po rozpoczęciu PyInstaller wymaga zachowania wyników i nowej osobnej próby; skrypt nie kasuje work ani dist.

**Otwarte:** ponowienie Windows, utworzenie i weryfikacja ZIP z Mapper.exe, a następnie odbiór tego samego ZIP na Windows 10 22H2 i Windows 11 x64, w tym bez systemowego Pythona. Wcześniejsze otwarte warunki Etapu 5A i licencji L01 pozostają aktualne.
