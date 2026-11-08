# Etap 5B — wdrożenie czytelnego panelu 0.5.0rc3

Wdrożenie zatwierdzone przez użytkownika słowami **„wdroz plan”**. Kod i paczki przygotowano 7 listopada, raport zamknięto 8 listopada 2026 r. B0–B6 wykonane w dostępnym zakresie; część odbiorów pozostaje jawnie otwarta. To nie jest zatwierdzenie całego MVP ani zakończenie 5A/5C.

[Instrukcja uruchomienia i obsługi](../poradniki/ETAP_5B_URUCHOMIENIE_I_OBSLUGA.md) · [karta prób](KARTA_ODBIORU_ETAP_5B.md) · [wyniki maszynowe](ODBIOR_2026-11-08.json) · [zatwierdzony plan](../poradniki/ETAP_5B_CZYTELNY_PANEL_I_KONFIGURACJA.md).

## Wynik

Panel ma trzy jawne sposoby odkrywania, formularze urządzeń i profili, opisane zakresy/limity, polskie komunikaty z następnym krokiem i rozwijanym kodem diagnostycznym. JSON pozostał opcją zaawansowaną. Sekrety nadal są wyłącznie w ENV; formularze zawierają nazwy zmiennych. Brak wymaganych ENV blokuje start, a nieużywane profile nie blokują lokalnego podglądu.

Zmiana trybu unieważnia podgląd i rozbraja powtarzanie. Aktywny plan zawiera tylko wybrane źródła. Niezastosowana edycja profilu/urządzenia blokuje przygotowanie także przy sfałszowanej fladze klienta. Szkic trwa w karcie do zmiany projektu/odświeżenia — panel uprzedza o konieczności zapisu. Nie ma localStorage ani nowego magazynu haseł.

Pomoc „i” jest lokalna i obsługiwana myszą oraz klawiaturą. Mapa oznacza komputer, segment i bramę według istniejących dowodów. Etykiety są projekcją UI, bez zmiany identyfikatorów i relacji eksportu. Wczytanie kadru czeka na rzeczywistą widoczność obszaru mapy; zwykły poll statusu i pozycje węzłów nie wymuszają ponownego układu.

Nie zmieniono protokołów, limitów domyślnych, SQLite ani formatów źródłowych. Nie dodano biblioteki, CI ani usługi. Kod CLI i jego format błędów pozostają stabilne; instrukcja tłumaczy m.in. błąd portu. OUI pozostaje nieustalone bez zweryfikowanej bazy. Nie uruchomiono nowego skanu ani odczytu SNMP/SSH.

## Najważniejsze pliki

- `src/mapper/ui/{layout,forms,messages,widgets}.py`: układ, formularze, walidacja i teksty.
- `ui/panel.py`, `ui/controller.py`, `ui/data.py`, `ui/graph.py`: integracja podglądu, użytych profili, statusów i projekcji mapy.
- `ui/assets/{panel.css,help.js,map_view.js}`: lokalna pomoc, układ i dopasowanie renderera. `map_view.js` używa publicznych metod pojedynczej instancji Cytoscape wystawianej przez przypięty dash-cytoscape 1.0.2; przy aktualizacji biblioteki powtórzyć odbiór pierwszego kadru i przeciągania. Bez zapytań sieciowych i logowania danych grafu.
- `tests/critical/test_stage5b.py`: sześć krytycznych grup; istniejące dwa oczekiwania komunikatów dostosowane w `test_lan_fixes.py`.
- `packaging/standalone/{create_windows_kit.py,start_windows_kit.py,BUDUJ_WINDOWS.cmd,START_TUTAJ.md}`: dynamiczna wersja/rewizja zestawu i aktualna instrukcja. Historyczny hotfix rc2 pozostał niezmieniony.

## Weryfikacja

W izolowanym lokalnym środowisku Python 3.13.0:

```sh
PYTHONPATH=src build-env/bin/python -m unittest discover -s tests/critical
build-env/bin/python -m pip check
node --check src/mapper/ui/assets/help.js
node --check src/mapper/ui/assets/map_view.js
```

**71 testów OK, 2,059 s**, pip check OK, obie kontrole składni JS OK. Testy używały atrap i blokady sieci; wyjątek stanowi wewnętrzna para socketpair asyncio na loopback. Zachowano wcześniejszą poprawkę Windows r1; nie oznacza to wykonania testów na Windows.

W przeglądarce przeszedł lokalny przepływ na FakeAdapter, błąd zakresu, profil SNMPv3 i urządzenie bez JSON, podgląd łączony, blokada brakujących ENV oraz lokalny podgląd z nieużywanym profilem. Brak odpytywania sprzętu. Odbiór wykrył i usunął opóźnione nadpisanie CIDR, zmianę niestandardowego portu przy edycji i pusty pierwszy kadr. Szczegóły hosta oraz pierwszy kadr potwierdzono również z nowego, rozpakowanego programu.

Próba sterowania systemowym Chrome przy końcowym odbiorze pobrań przekroczyła czas działania narzędzia i zresetowała sesję sterowania. Nie uznano pobrań/oględzin PNG i SVG za wykonane. Nie wyłączano Internetu ani ochrony systemu.

## Paczki

Katalog **`dist/etap-5b-2026-11-07/`** zawiera nowy standalone macOS ARM64 i nowy zestaw budowania Windows x64, pliki `.zip.sha256` oraz `ARTEFAKTY.json`. Nie nadpisano rc2 ani starszych prób.

- macOS: `mapper-sieci-0.5.0rc3-macos-arm64-standalone.zip`; SHA-256 `38b0728bdbd8cf7fd05f72b4f085b59b269783ea5c649b26e47a0528605c239f`.
- Windows kit: `mapper-sieci-0.5.0rc3-windows-x64-build-kit.zip`; SHA-256 `413d1279621d68553391a7ab3b9d960b678c75c3ce24f8d4982021855d028d7a`.

Build używa tych samych locków i materiałów co rc2. Brakujący macOS wheel PyInstaller 6.22.3 pobrano z oficjalnego PyPI z weryfikacją TLS i dokładnego hasha istniejącego locka; nie zaktualizowano bibliotek. Sprawdzono zgodność wszystkich 46 plików źródłowych obu pakietów z kodem roboczym i 482 sumy plików zestawu Windows.

Nowy ZIP macOS rozpakowano narzędziem systemowym zachowującym symlinki. `./Mapper verify`, `doctor`, `maintenance runtime-check`, `maintenance receipt --data-dir NOWY_KATALOG` przeszły: wersja 0.5.0rc3, dołączony Python 3.13.0, SQLite integralność OK, 0 błędów FK, 3 węzły/2 relacje, 5 eksportów danych. Panel offline otworzył właściwy adres 8053 w domyślnym Chrome. Drugi start na 8053 zwrócił kod 2/PANEL_PORT_UNAVAILABLE, pozostawiając pierwszy serwer. Odbiór faktycznej mapy wykonano w przeglądarce w aplikacji. Otwarcie adresu przez system nie potwierdza czystego OS bez Pythona.

Windows kit nie jest gotowym `.exe`. `BUILD_KIT.json` zawiera bieżącą wersję i jawny opis źródeł, a launcher przekazuje je do builda. Wspólny docelowy kod Windows 10 22H2/11 nie zastępuje odbioru obu systemów.

## Otwarte odbiory i przekazanie

Pozostają Windows/native build, rzeczywiste SNMP/SSH i wiele VLAN-ów, czysty OS bez Pythona, L01, pobrane PNG/SVG, fizyczny brak Internetu/cache, wąski ekran/dotyk i pełny pomiar RAM. Żaden z tych warunków nie został zamknięty samymi testami ani zmianą UI.

Zastane zmiany oraz prywatne dane LAN zachowano. Tymczasowa, niedostarczona próba builda sprzed poprawki mapy jest poza repozytorium w roboczym `/private/tmp`; nie zastąpiła żadnego wydanego ZIP. W repo nie usuwano elementów wymagających przeniesienia do `old/`. Brak commit/push/tag/publikacji. Następny merytoryczny etap: osobny plan próby 5C na wskazanych urządzeniach; to wdrożenie nie stanowi zgody na nowe sondy.

## Końcowe przekazanie — 8 listopada

Pliki przeniesiono do głównego repozytorium po sprawdzeniu hashy zastanego stanu, z zachowaniem wcześniejszych zmian. Lokalną instalację w venv podniesiono do rc3 bez pobierania zależności. Regresja z głównego katalogu: **71 testów OK, 2,160 s**; pip check i git diff --check OK. Nowe linki dokumentacji i sumy obu ZIP ponownie sprawdzone po skopiowaniu.

Panel testowy rc3 na 8053 zatrzymano Ctrl+C — kod 0/panel_closed. Zatrzymano również własne stare rc2 na 8051. Po verify przeniesionej paczki i spójnym backupie trzech dotychczasowych projektów uruchomiono rc3 na **http://127.0.0.1:8051/** z tym samym prywatnym katalogiem danych, bez --offline i bez automatycznej kolekcji. Nowa karta potwierdziła wersję rc3 i brak aktywnego zadania/powtarzania. Nie zmieniano zapisanych zakresów ani nie odnawiano zgód na skan.

Program do tego uruchomienia znajduje się w `dist/odbior-5b-macbook-2026-11-08/mapper-sieci-0.5.0rc3-macos-arm64-standalone/`; backupy i prywatne raporty są obok. Nowe ZIP-y pozostają osobno w `dist/etap-5b-2026-11-07/`. Zrzut poniżej pokazuje wyłącznie syntetyczny odbiór offline.

![Panel rc3 z danymi syntetycznymi](PANEL_RC3_SYNTETYCZNY.png)
