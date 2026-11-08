# Mapper 0.5.0rc3 — uruchomienie i sterowanie odkrywaniem

Ta instrukcja dotyczy panelu po Etapie 5B. Program nie rozpoczyna odczytów po samym uruchomieniu. Korzystaj z sieci, którą masz prawo badać. Raport wykonanych prób i otwarte warunki: [Etap 5B](../etap-5b/RAPORT_ETAP_5B.md).

## 1. Uruchomienie na MacBooku

1. Otwórz `dist/etap-5b-2026-11-07/` w głównym katalogu projektu. Wybierz `mapper-sieci-0.5.0rc3-macos-arm64-standalone.zip`. Plik obok z końcówką `.zip.sha256` zawiera sumę kontrolną.
2. Rozpakuj cały ZIP do nowego folderu. Zachowaj poprzednią wersję. Nie wyjmuj samego pliku `Mapper` ani nie usuwaj `_internal`.
3. Dwuklik `Uruchom Mapper.command` uruchamia program i otwiera jego lokalny adres w przeglądarce. Python i pip nie są potrzebne do pracy z tą paczką.
4. Zostaw okno terminala otwarte. Zatrzymasz serwer przez **Ctrl+C** w tym oknie. Zamknięcie samej karty przeglądarki nie zatrzymuje programu.

Pierwszą próbę bez odczytów wykonaj z Terminala w rozpakowanym folderze:

```sh
./Mapper panel --offline --port 8051
```

Do zwykłej pracy, z ręcznym startem odkrywania:

```sh
./Mapper panel --port 8051
```

Otworzy się `http://127.0.0.1:8051/`. Jeśli port jest zajęty, zakończ swoją wcześniejszą instancję lub wybierz np. `--port 8052`. Program nie zatrzymuje innego procesu. Kod `PANEL_PORT_UNAVAILABLE` w konsoli oznacza zajęty/niedostępny port; kody CLI zachowano dla diagnostyki. Po ponownym uruchomieniu serwera odśwież kartę, aby otrzymała nową sesję.

Dane domyślnie są w `~/Library/Application Support/MapperSieci/projects`. Jeżeli poprzednio wskazywano własny katalog, używaj go konsekwentnie:

```sh
./Mapper panel --port 8051 --data-dir "/pełna/ścieżka/do/prywatnych/projektów"
```

To przykład ścieżki — zastąp go istniejącym katalogiem swoich danych. Miejsce zapisu sprawdzisz u góry panelu. Dwie wersje nie powinny równocześnie pracować na jednym projekcie. Przed aktualizacją można wykonać spójny backup poleceniem opisanym w `START_TUTAJ.md` paczki.

## 2. Sprawdzenie mapy bez skanowania

Kliknij **Demo offline**, zaczekaj na utworzenie projektu, następnie **Pokaż zapisany wynik**. Aktualne demo pokazuje trzy węzły i dwie relacje: komputer, segment oraz host. Starsza próba komponentu miała inny przykład; liczba switchy/hostów nie jest kryterium tego demo. W razie potrzeby przewiń do obszaru mapy; pierwsze dopasowanie nastąpi, gdy będzie widoczna. Kliknięcie węzła otwiera szczegóły. Przeciągnięcie tła przesuwa mapę, kółko/gest zmienia powiększenie, **Dopasuj i ułóż** przywraca układ.

Ikona **i** opisuje konkretne pole lub działanie. Najechanie i fokus klawiatury pokazują pomoc; kliknięcie, Enter lub Spacja pozwalają ją otworzyć, Escape zamyka. Pomoc przy niedostępnym starcie jest osobnym przyciskiem.

## 3. Odkrywanie sieci tego komputera

1. Wpisz nazwę i kliknij **Utwórz projekt** albo wybierz zapisany projekt. Poczekaj na wczytanie formularza.
2. W **Co chcesz odkryć?** wybierz **Sieć tego komputera**.
3. Kliknij **Pokaż dostępne połączenia** i wybierz właściwe IPv4. Nazwa systemowa np. en0 nie oznacza automatycznie Wi-Fi. Lista podaje także adres i maskę.
4. Sprawdź **Zakres IPv4**. Puste pole otrzymuje propozycję wynikającą z maski. Zakres musi należeć do lokalnej sieci tego połączenia. Inna podsieć za routerem nie jest obsługiwana przez lokalny skaner.
5. Zostaw domyślne limity albo świadomie je zmień. Powtarzanie jest domyślnie wyłączone.
6. Kliknij **Sprawdź konfigurację — bez skanowania**. Operacja zapisuje aktywną konfigurację i pokazuje źródło, bramę, zakres, liczbę celów oraz budżet. Nie wysyła sond do hostów.
7. Sprawdź plan. Dopiero **Rozpocznij odkrywanie** wysyła sondy. Podgląd jest ważny 120 sekund i pozwala na jeden start. Zmiana ustawień wymaga ponownego sprawdzenia.
8. Postęp pokazuje odpowiedzi, brak odpowiedzi i błędy. **Przerwij bieżące odkrywanie** anuluje trwające zadanie; sprzątanie ograniczonych operacji może chwilę potrwać.

**Wyłącz kolejne uruchomienia** rozbraja powtarzanie, ale nie anuluje już trwającego cyklu. Zakończenie planu nie dowodzi znalezienia wszystkich hostów. Brak odpowiedzi ICMP nie oznacza braku urządzenia.

## 4. Routery, switche i pozostałe VLAN-y

1. Wybierz **Routery i switche**. Dla jednoczesnego lokalnego skanu wybierz **Sieć komputera oraz urządzenia**.
2. Rozwiń **Profile dostępu — dodaj lub edytuj**. Nadaj nazwę, wybierz SNMPv3, SNMPv2c albo obsługiwane SSH Cisco IOS. Wpisz **wyłącznie nazwy zmiennych ENV**, np. `MAPPER_SNMP_USER`; nigdy wartość loginu, community czy hasła. Dla SNMPv3 dostępne są SHA-256/SHA-1 i AES-128. Dla SSH przygotuj zweryfikowany plik `known_hosts`; weryfikacja klucza pozostaje obowiązkowa.
3. Wartości ENV przygotuj lokalnie poza panelem przed uruchomieniem procesu. Dwuklik z Findera może nie odziedziczyć ENV terminala — uruchom wtedy `./Mapper panel` z przygotowanego środowiska. Nie przesyłaj sekretów na czacie ani w raportach.
4. Kliknij **Zapisz profil**. W sekcji urządzeń podaj IPv4 zarządzania i wybierz profil. Port usługi to zwykle 161 dla SNMP lub 22 dla SSH, a nie fizyczne gniazdo switcha. Kliknij **Dodaj urządzenie**.
5. Wpisz **Dozwolone zakresy zarządzania** — po jednym prefiksie w wierszu. Muszą obejmować wskazane urządzenia. To ograniczenie adresów agentów, a nie polecenie pingowania wszystkich hostów tych podsieci.
6. LLDP jest opcjonalne. Włączenie odczytu kolejnych urządzeń wymaga dozwolonych zakresów i profilu dla sąsiadów.
7. Zapisz lub porzuć otwartą edycję. Kliknij **Sprawdź konfigurację — bez skanowania**. Podgląd pokazuje tylko aktywne źródła i dostępność wymaganych ENV. Brak zmiennych blokuje start.
8. Przejrzyj plan przed **Rozpocznij odkrywanie**. Statusy i **Historia i ograniczenia** pokazują brakujące/nieobsługiwane odczyty, zamiast sugerować pustą sieć.

Wspólny dostęp IP do agentów może pozwolić odczytać ARP/FDB/VLAN z wielu VLAN-ów. Nie wymaga przełączania laptopa do każdego VLAN-u, ale urządzenia muszą udostępnić właściwe tabele i uprawnienia. Sam dostęp administratora do WWW routera nie potwierdza SNMP/SSH. Szczegóły: [procedura wielu VLAN-ów](ODKRYWANIE_VLAN_Z_DOSTEPEM_DO_URZADZEN.md).

Nie wpisuj zmyślonego contextName ani nie oznaczaj wspólnego VRF bez dowodów. Brak kontekstu pozostaje niepewnością. Ta wersja nie dodaje aktywnego sondowania zdalnych podsieci ani automatycznej pełnej mapy routingu.

## 5. Edycja, błędy i zapis

Wybierz urządzenie/profil z listy, zmień pola i użyj właściwego **Zapisz edycję**/**Zapisz profil**. **Porzuć edycję** przywraca dane pozycji. Usunięcie dotyczy szkicu i od razu wyświetla informację; trwałą konfigurację zmienia dopiero **Zapisz konfigurację** albo sprawdzenie konfiguracji. Nie można usunąć profilu używanego przez urządzenie/LLDP.

Przełączenie sposobu odkrywania zachowuje ukryte pola w pamięci karty. Zapisywany/wykonywany plan zawiera tylko wybrane źródła. Zapisz przed zmianą projektu lub odświeżeniem karty; nieaktywny szkic nie jest trwale przechowywany. Sekcja JSON pozostaje opcją zaawansowaną. Zmiana JSON aktualizuje odpowiednie formularze; zwykłe użycie nie wymaga JSON.

Komunikat opisuje problem i następny krok. **Szczegóły diagnostyczne** zawierają kod do zgłoszenia. Przy błędnym zakresie porównaj pokazany zakres z lokalną podsiecią; przy zmianie VPN/połączenia wykonaj nowy podgląd. Timeout SNMP nie potwierdza błędnego hasła. Dotychczasowe wyniki nie są usuwane po błędzie odczytu.

## 6. Mapa i eksport

- **Ten komputer** oznacza źródło lokalnego skanu. **Sieć lokalna … VLAN nieustalony** to wspólny segment, nie laptop pełniący rolę switcha.
- **Brama domyślna** wynika z tras komputera. Linie logiczne nie dowodzą bezpośrednich kabli host–router. Port/VLAN wymagają dowodów infrastruktury.
- Wyszukiwanie i filtr VLAN zmieniają widok. **Wyczyść filtry** przywraca całość. Status podaje datę i pochodzenie zapisu.
- **PNG widoku**/**SVG widoku** pobierają aktualny kadr z filtrami. **Zapisz prywatny eksport** zapisuje wybrany pełny wynik do prywatnego katalogu projektu; **Pobierz kopię** daje kopię przez przeglądarkę. JSON/CSV nie są ograniczone do aktualnego kadru.

## 7. Windows

`mapper-sieci-0.5.0rc3-windows-x64-build-kit.zip` jest **zestawem do zbudowania aplikacji na Windows**, nie gotowym programem. W jego README jest instrukcja od rozpakowania do `BUDUJ_WINDOWS.cmd`. Stanowisko budowania potrzebuje Python 3.13 x64 i launchera `py`. Gotowy wynikowy ZIP standalone ma zawierać `Mapper.exe` i `_internal`; jego użytkownik nie potrzebuje Pythona.

Wersja/kod jest wspólny dla docelowych Windows 10 22H2 x64 i Windows 11 x64. Natywne budowanie oraz odbiór na obu systemach pozostają otwarte. Historycznego hotfixa rc2 nie stosuj do rc3.
