# Plan wdrożenia — własny mapper z darmowych komponentów

Data aktualizacji: 28 listopada 2026 r. Etapy 0–2 mają zapisane wcześniejsze zatwierdzenia. Na bazie implementacji 0.3.1 użytkownik zatwierdził plan Etapu 4 słowami „masz zgode na dzialanie. Wdrazaj”. Wdrożono 0.4.0 i wykonano odbiór techniczny offline; użytkownik zatwierdził wynik 25 października 2026 r. Użytkownik osobno zatwierdził wdrożenie Etapu 5; przygotowano kandydata 0.5.0rc1, a odbiór całości pozostaje otwarty. Rzeczywiste SNMP/SSH i Windows/NTFS pozostają nieodebrane. Dokument nie zastępuje raportów sprzętowych i nie autoryzuje nowych sond.

**Nowe planowanie:** na polecenie „ok utworz plan dzialania” przygotowano [Etap 5A — paczki bez systemowego Pythona](poradniki/ETAP_5A_SAMODZIELNE_PACZKI_BEZ_PYTHONA.md), [propozycję ADR-009](decisions/ADR-009-samodzielne-paczki-z-interpreterem.md) i [kartę prób](etap-5a/KARTA_ODBIORU_ETAP_5A.md). Zatwierdzone do wdrożenia słowami „ok implementuj plan”. Wersja 0.5.0rc2: samodzielny macOS i zestaw natywnego budowania jednej paczki Windows x64 dla Windows 10 22H2/11; .exe i odbiór Windows jeszcze niewykonane. [Raport 5A](etap-5a/RAPORT_ETAP_5A.md) opisuje wyniki i otwarte warunki; historyczne rc1 zachowano.

**Etap 5B — zatwierdzony i wdrożony 0.5.0rc3 (7–8 listopada 2026 r.):** [Etap 5B — czytelny panel i konfiguracja](poradniki/ETAP_5B_CZYTELNY_PANEL_I_KONFIGURACJA.md). B0–B6 obejmuje komunikaty, formularze lokalne/zarządzające/łączone, podpowiedzi „i”, prezentację mapy, minimalną regresję i nowego kandydata 0.5.0rc3. Użytkownik zatwierdził wdrożenie słowami „wdroz plan”. [Raport](etap-5b/RAPORT_ETAP_5B.md) podaje 71 testów OK, nowy ZIP macOS, zestaw Windows i jawnie otwarte próby. Następnie osobny odbiór wielu VLAN-ów (5C), a dopiero po jego wynikach plan uzupełnień L3/routowanych sond (5D). Otwarte warunki Windows i Etapu 5A pozostają aktualne; brak autoryzacji nowych skanów.

**Aktualizacja planowania — 28 listopada 2026 r.:** na prośbę użytkownika dopisano [Etap 5D.1 — odkrywanie podsieci przez VPN](poradniki/ETAP_5D_1_ODKRYWANIE_PRZEZ_VPN.md), w tym Tailscale z OPNsense jako routerem podsieci, oraz [propozycję ADR-010](decisions/ADR-010-odkrywanie-sieci-routowanych-przez-vpn.md). Zapisanie wymagania nie zatwierdza implementacji, zmiany kolejności 5C/5D ani nowych sond. Bieżący kod 0.5.0rc3 nadal ogranicza podstawowe odkrywanie do lokalnej podsieci interfejsu.

## 1. Cel i granica wykorzystania istniejących rozwiązań

Budujemy jedną lokalną aplikację odkrywającą różne, wcześniej nieznane sieci IPv4. Podstawowy scenariusz: operator łączy laptop z siecią, uruchamia panel, wybiera interfejs i widoczny zakres, a następnie rozpoczyna odkrywanie. Nie musi znać marki routera, seedów, community ani haseł. Brak SNMP/SSH nie blokuje pracy.

Mapa ma dwa poziomy szczegółowości, korzystające z tego samego modelu obserwacji, bazy i panelu:

| Ścieżka | Dane wejściowe i wynik |
|---|---|
| Podstawowe odkrywanie — wymagane w MVP | Interfejs IPv4, trasy, systemowa tablica sąsiadów i ograniczone sondowanie. Lista dostępnych urządzeń, lokalne MAC tam, gdzie można je ustalić, brama według tras oraz mapa logiczna segmentu. Bez poświadczeń. |
| Rozszerzone mapowanie — wymagane w MVP tam, gdzie dostępne źródła | Opcjonalne seedy i profile SNMPv2c/v3 lub obsługiwane SSH. ARP/FDB/VLAN/IF-MIB/LLDP pozwalają przypisywać porty, VLAN-y i potwierdzać połączenia infrastruktury. |

Nie gwarantujemy wykrycia każdego hosta ani fizycznego kabla, gdy urządzenia nie udostępniają odpowiednich danych. Switch bez adresu zarządzającego może pozostać niewidoczny. Nazwa operatora, OUI lub adres bramy nie dowodzą modelu urządzenia. Połączenie host–segment nie oznacza kabla host–router.

Istniejące rozwiązania oznaczają biblioteki, funkcje systemu, parsery, bazę i renderer. Nie wykorzystujemy gotowego produktu mapowania jako silnika. Python realizuje brakującą integrację i reguły; nie piszemy silnika SNMP, SSH ani stosu pakietów. Odrębny projekt Flutter/Dart pozostaje niezależny.

Wymagane funkcje działają lokalnie, bez triali, ograniczonych edycji free, subskrypcji, płatnych dodatków i licencyjnych limitów urządzeń. Budżety pracy są regulowane i wynikają z obciążenia, nie z licencji.

## 2. Proponowane komponenty

| Zadanie | Komponent | Licencja / warunki | Zakres |
|---|---|---|---|
| Interfejsy IPv4 i maski | `psutil` — nowy kandydat do próby | BSD-3-Clause | `net_if_addrs`, `net_if_stats`; nie dostarcza kompletnej topologii ani tablicy bram |
| Trasy, sąsiedzi i sondy | Narzędzia dostarczone z Windows/macOS + `subprocess`, `ipaddress`, `asyncio` | Narzędzia systemu użytkownika; nie dołączamy ich binariów do paczki | Odczyty tras/ARP, systemowy ping, timeouty i limitowanie. Własny cienki adapter i normalizacja |
| SNMPv2c/v3 | PySNMP, linia 7.1 | BSD-2-Clause | Protokół, authPriv; własne zapytania i interpretacja tabel |
| SSH | Netmiko | MIT | Sesje odczytowe w ograniczonej puli |
| CLI | ntc-templates/TextFSM | ntc-templates: Apache-2.0; zależności oddzielnie | Istniejące parsery; adapter tylko dla rzeczywistej luki |
| Dane i historia | SQLite przez `sqlite3` | SQLite: domena publiczna | Lokalna baza i transakcje |
| Graf | NetworkX | BSD-3-Clause | Wybrane algorytmy; reguły dowodów pozostają własne |
| Panel i mapa | Dash open source, dash-cytoscape | MIT | Formularze, graf, szczegóły, PNG/SVG |
| JSON/CSV | Biblioteka standardowa Pythona | W ramach dystrybucji Pythona | Eksport modelu |

Źródła: [psutil — API](https://psutil.io/), [licencja psutil](https://github.com/giampaolo/psutil/blob/master/LICENSE), [PySNMP](https://docs.lextudio.com/pysnmp/v7.1/), [Netmiko](https://github.com/ktbyers/netmiko/blob/develop/LICENSE), [ntc-templates](https://github.com/networktocode/ntc-templates/blob/master/LICENSE), [SQLite](https://sqlite.org/copyright.html), [NetworkX](https://github.com/networkx/networkx/blob/main/LICENSE.txt), [Dash](https://github.com/plotly/dash/blob/dev/LICENSE), [dash-cytoscape](https://github.com/plotly/dash-cytoscape/blob/main/LICENSE).

W Etapie 1 sprawdzamy konkretne wersje, zależności pośrednie i warunki dystrybucji; zapisujemy `docs/THIRD_PARTY_NOTICES.md`. `psutil` jest dodatkiem do zatwierdzonego stosu proponowanym w tej aktualizacji, nie biblioteką już sprawdzoną na stanowisku. Podstawowa ścieżka nie wymaga Nmap, Npcap, raw socketów, sterownika przechwytywania ani uruchomienia całej aplikacji jako administrator. Ich ewentualne późniejsze użycie wymaga osobnej oceny potrzeby i warunków.

OUI, MIB-y i inne dane pomocnicze wymagają osobnego sprawdzenia. Producent pozostaje nieustalony, gdy brak zweryfikowanej bazy lub MAC jest lokalnie administrowany. Brak CDN, Dash Enterprise i płatnych API.

## 3. Architektura jednej aplikacji

```text
Przeglądarka → lokalny panel Dash + dash-cytoscape
                         │
               Projekty + kontroler cykli
                         │
             ┌───────────┴─────────────────┐
             │                             │
  Odkrywanie podstawowe           Mapowanie rozszerzone
  psutil + adapter OS             opcjonalne seedy/profile
  trasy/sąsiedzi/ping              PySNMP / Netmiko + parsery
             │                             │
             └───────────┬─────────────────┘
                         ▼
       Normalizacja → dowody → korelacja → graf
                         │
                SQLite + historia
                         │
                 JSON/CSV/SVG/PNG
```

Jeden proces Python 3.13 w venv, jeden operator, jeden aktywny cykl. Panel na `127.0.0.1:8050`, automatyczne otwarcie przeglądarki po potwierdzeniu gotowości własnego serwera; zmieniony port trafia do URL. Wiele projektów ma osobne konfiguracje, bazy i dane.

Pierwszy przekrój: macOS ARM, następnie krótki odbiór Windows 10 22H2 x64 i Windows 11 x64 zgodnie z D01. Linux później. Dostęp przez Ethernet albo Wi-Fi, bez zmieniania adresacji, tras, konfiguracji AP czy urządzeń.

Kontroler działa w tle. Procesy systemowe mają timeout i obsługę anulowania; SNMP jest asynchroniczne, SSH korzysta z ograniczonej puli wątków. SQLite publikuje ukończony snapshot transakcyjnie; wynik częściowy ma jawny status. Bez Redis, Celery, mikroserwisów, osobnego FastAPI i CI/CD.

## 4. Kolejność realizacji podstawowego odkrywania

1. Odczytaj aktywne interfejsy IPv4, maski i trasy. Przy kilku kandydatach pokaż wybór; nie zakładaj, że domyślna trasa przez VPN wskazuje badany LAN.
2. Wyznacz propozycję lokalnego zakresu z maski. Pokaż interfejs, adres źródłowy, zakres i liczbę celów przed przyciskiem „Odkryj”. Seedy i poświadczenia są opcjonalne.
3. Zapisz sąsiadów przed sondowaniem, wraz z interfejsem, dostępnym stanem wpisu i czasem odczytu. Wpis cache nie oznacza świeżej odpowiedzi.
4. Po uruchomieniu przez operatora wykonaj ograniczone sondy ICMP systemowym pingiem, a następnie ponownie odczytaj sąsiadów. Brak odpowiedzi ICMP nie usuwa hosta. W lokalnym L2 system może rozwiązać MAC przez ARP mimo braku odpowiedzi ICMP; wynik zależy od tras, cache i izolacji.
5. Normalizuj obserwacje: odpowiedź ICMP, wpis sąsiada/cache, lokalny interfejs, brama z trasy. Zachowaj źródło i świeżość; nie przypisuj pozornego sukcesu na podstawie starego cache.
6. Zbuduj mapę segmentu i hostów, z logicznymi relacjami. Port i VLAN mają `null`/„nieustalony”. Brama jest kandydatem na router według konfiguracji systemu, nie dowodem wykrycia całej infrastruktury.
7. Zapisz wynik, zasięg i ograniczenia. Opcjonalne SNMP/SSH wzbogaca go później bez tworzenia drugiej, niezależnej listy hostów.

Nazwy z lokalnego cache/systemu można wykorzystać od razu. Aktywne reverse DNS/mDNS jest opcjonalnym uzupełnieniem po podstawowym przekroju, z osobnym limitem; nazwa nie rozstrzyga tożsamości. Nie blokuje odbioru MVP i nie wymaga Internetu.

## 5. Zasady modelu i wnioskowania

- Obserwacja zawiera projekt, cykl, czas, źródło, interfejs/segment oraz kontekst/VRF, jeśli znany. IP nie jest globalnym identyfikatorem.
- Oddzielamy dowód obecności, powiązanie IP–MAC i pewność fizycznego podłączenia. Świeża odpowiedź hosta nie dowodzi jego portu ani VLAN-u.
- Segment lokalny nie dostaje VLAN ID z numeru podsieci, SSID lub domysłu. Filtr VLAN ma kategorię „nieustalony”. MAC hosta za routerem nie jest MAC bramy.
- Rozszerzone ARP/FDB łączymy w zgodnym kontekście i czasie. Bridge port mapujemy przez `dot1dBasePortIfIndex`; FDB ID nie zawsze oznacza jeden VLAN. Bitowe mapy VLAN korzystają z numeracji portów bridge.
- LLDP, konfiguracja portu i obserwacje pomagają ustalać uplinki. Liczba MAC-ów, trunk i najmniejsza tablica są wskazówkami, nie samodzielnym dowodem fizycznego kabla.
- Konflikty zachowują kandydatów i uzasadnienie confidence. Proxy ARP, AP, telefon z komputerem, hypervisor i niezarządzalny switch mogą uniemożliwić jednoznaczność.
- LAG/stack/MLAG pokazujemy zgodnie z dowodami. Nieznane VRF nie uprawnia do scalenia IP. Podstawowe L3 obejmuje routery/interfejsy/podsieci, bez pełnych ścieżek routingu.
- Historię porównujemy w tym samym zakresie i interfejsie; zmiana Wi-Fi, VPN albo podsieci wymaga sprawdzenia projektu. Brak odpowiedzi to „niezaobserwowany”, nie dowód fizycznego odłączenia. Awaria lub ucięcie cyklu nie zwiększa licznika braku obserwacji. MAC flapping wymaga porównywalnych dowodów zmian portów, nie zmian IP w skanie podstawowym.

ARP wiąże adres protokołu z adresem sprzętowym, bez fizycznego portu switcha. [RFC 826](https://datatracker.ietf.org/doc/html/rfc826). Możliwość wykrywania zależy od odpowiedzi i filtrowania ruchu. [Opis technik wykrywania](https://nmap.org/book/host-discovery-techniques.html). To odniesienie do technik, nie wybór Nmap jako zależności.

## 6. Zakres, obciążenie i bezpieczeństwo

Domyślnie uruchomienie panelu nie wysyła sond. Odczyt lokalnych informacji pozwala pokazać zakres, a przycisk „Odkryj” uruchamia podstawowe sondowanie bez żądania community. Bazujemy na wcześniejszym budżecie D06: do 256 adresów, 5 nowych celów/s, jedna sonda na cel, bez skanowania portów. Dla większej podsieci operator wybiera mniejszy zakres lub jawnie zmienia limit; nie skanujemy po cichu pierwszych 256 i nie nazywamy wyniku kompletnym.

Nowa propozycja do pomiaru w Etapie 1: najwyżej 4 równoczesne procesy ping, deadline procesu 3 s, deadline podstawowej próby 240 s, timeout odczytu polecenia systemowego 5 s. Globalny limit cyklu nadal wynosi 4 h; krótszy budżet podstawowy działa dodatkowo. Przekroczenie oznacza wynik częściowy. Nie ponawiamy sond bez jawnej zmiany profilu.

W rozszerzonej ścieżce pozostają zatwierdzone limity: 4 urządzenia, maksymalnie 2 SSH, SNMP 3 s i jedno ponowienie, GETBULK 20, walk 60 s/50 tys. rekordów, urządzenie 5 min/200 tys. rekordów, LLDP 500 urządzeń/8 przejść, cykl 4 h. SSH: połączenie 10 s, auth/banner 15 s, komenda 30 s. Ucięcia i nieodwiedzone cele są widoczne.

SNMP tylko GET/GETNEXT/GETBULK. SSH ma zamkniętą listę odczytów, weryfikację klucza hosta i sprawdzone przygotowanie sesji. Bez SET, konfiguracji, restartów i zapisu. Sekrety w ENV/agentach, nigdy w argumentach, logach, snapshotach ani eksporcie. Nie szukamy ani nie zgadujemy community.

Adapter OS korzysta z list argumentów `subprocess`, `shell=False`, walidacji IPv4 i timeoutów. Odczytuje trasy i sąsiadów; nie czyści ARP i nie zmienia ustawień. Jeśli nie można potwierdzić trasy przez wybrany interfejs, pomija sondę z powodem zamiast wysyłać ją inną siecią.

Ręczny cykl domyślny; opcjonalny następny start 15 min po zakończeniu poprzedniego. Snapshoty 7 dni, historia 90 dni, budżet 2 GB/projekt zgodnie z kartą. Dłuższy brak obserwacji po 3 udanych porównywalnych cyklach i co najmniej 30 min pozostaje statusem obserwacji, a nie dowodem odłączenia.

## 7. Panel i eksport

Pierwszy ekran: projekt, interfejs, IPv4/maska, brama lub „nieustalona”, zakres, budżet i przycisk odkrywania. Sekcja opcjonalna: seedy i profile SNMP/SSH. Postęp rozróżnia wykonane, nieodpowiadające, pominięte i nieprzeskanowane cele.

Mapa rozróżnia segmenty, hosty, routery/kandydatów i switche. Relacje logiczne mają osobny styl i etykietę; krawędzie z dowodami portów mają etykiety portów oraz dostępne źródło. Panel szczegółów pokazuje IP, MAC, nazwę, producenta, świeżość, źródła, confidence oraz jawnie nieustalone port/VLAN/switch.

Wyszukiwanie IP/MAC/nazwa, filtr VLAN z kategorią „nieustalony”, historia i lokalne eksporty JSON/CSV/SVG/PNG. Obraz obejmuje aktualny widok/filtr, JSON/CSV pełny wybrany snapshot wraz z typami relacji i ograniczeniami. SVG/PNG przez istniejący `generateImage`. [Dokumentacja eksportu](https://dash.plotly.com/cytoscape/images).

Offline: lokalny snapshot, panel i eksport bez Internetu, CDN i uruchamiania kolektorów. To osobna opcja od odkrywania aktywnego LAN bez dostępu do Internetu.

### 7.1. Czytelny język panelu — wymaganie z 7 listopada 2026 r.

Status: dopisane na polecenie użytkownika po odbiorze MacBooka M2; **wdrożone w 0.5.0rc3; odbiory według raportu 5B**. Dotyczy komunikatów, przycisków, interfejsów laptopa, portów urządzeń, stanów zadań i opisów grafu. Nie zmienia limitów ani zakresu sondowania.

- Główny komunikat po polsku wyjaśnia, co się stało, jaki zakres/element jest objęty problemem i co użytkownik może zrobić dalej. Kod techniczny pozostaje w rozwijanych szczegółach diagnostycznych; nigdy jako jedyna treść błędu. Nie ujawniaj sekretów ani surowych wyjątków.
- `LOCAL_INTERFACE_NOT_UNIQUE` wymaga rozróżnienia przyczyny: zakres poza lokalną podsiecią, nieaktywny interfejs albo kilka pasujących adresów. Przykład dla pierwszej: „Wybrany zakres nie należy do sieci tego połączenia. Bieżąca sieć: 192.0.2.0/24. Wybierz jej zakres albo użyj odczytu urządzeń sieciowych”. Nie sugeruj automatycznej zmiany IP, maski lub tras.
- `PANEL_PORT_UNAVAILABLE`: „Panel nie może wystartować, bo port jest zajęty. Zamknij swoją poprzednią instancję lub wybierz inny port”. `SNMP_TIMEOUT`: „Urządzenie nie odpowiedziało na odczyt SNMP. Sprawdź adres zarządzania, dostęp sieciowy i ustawienia SNMP”; timeout nie dowodzi błędnego hasła. Błąd dostępu, pusty odczyt, brak obsługiwanej tabeli i brak urządzeń są odrębnymi stanami.
- Połączenie laptopa ma opis, adres i nazwę systemową, np. „Połączenie sieciowe — en0 — 192.0.2.10/24”. Wi-Fi/Ethernet i nazwa usługi pojawiają się tylko po potwierdzeniu przez system; `en0` nie oznacza automatycznie Wi-Fi. Port switcha zachowuje prawdziwe ifName/ifAlias, np. „Gi1/0/1 — biuro”; nie zmieniamy numeracji i identyfikatorów dowodów.
- Nazwy działań opisują efekt i oddzielają odczyt lokalny, podgląd oraz aktywną kolekcję. Proponowane etykiety do odbioru:

| Obecna etykieta | Proponowana etykieta |
|---|---|
| Odczytaj lokalne interfejsy | Pokaż dostępne połączenia |
| Pokaż zakres — bez sond | Sprawdź zakres — bez skanowania |
| Odkryj wskazany zakres | Rozpocznij odkrywanie |
| Anuluj aktywny cykl | Przerwij bieżące odkrywanie |
| Zatrzymaj odświeżanie | Wyłącz kolejne uruchomienia |
| Wczytaj mapę | Pokaż zapisany wynik |
| Seedy i profile — opcjonalnie | Dostęp do routerów i switchy — opcjonalnie |

Dla odczytu infrastruktury podgląd i opis przycisku startowego muszą wskazywać urządzenia/protokoły, a dla ICMP zakres adresów. „Uruchomienie” nie może sugerować, że wyłączenie harmonogramu przerwało bieżące zadanie.

Kryterium odbioru: użytkownik potrafi wybrać połączenie, rozpoznać niepasujący zakres, odróżnić podgląd od startu i zatrzymać bieżące/przyszłe zadania bez znajomości kodów błędów. Krótki odbiór ręczny plus małe sprawdzenie kontekstowego komunikatu i redakcji sekretów; bez rozbudowy testów/CI.

### 7.1.1. Układ ustawień prowadzący przez konfigurację

Wymaganie użytkownika z 7 listopada 2026 r.: ustawienia muszą odzwierciedlać rzeczywistą procedurę odkrywania i umożliwiać poprawną konfigurację bez szukania powiązanych opcji w nieoczywistych sekcjach. **Status: wdrożone w 0.5.0rc3; część odbiorów otwarta.**

Układ pracy, wspólny dla prostego i rozszerzonego odkrywania:

1. **Projekt** — wybór lub utworzenie środowiska, wyraźne wskazanie miejsca zapisu danych.
2. **Co chcesz odkryć?** — jawny wybór lokalnej sieci laptopa albo odczytu routerów/switchy; odtwarzanie zapisanego wyniku osobno. Obecna obsługa urządzeń pozostaje źródłem danych SNMP/SSH, nie obietnicą skanowania dowolnych podsieci za routerem.
3. **Połączenie i zakres / Urządzenia i dostęp** — dla lokalnej sieci połączenie, źródłowy IPv4, proponowany CIDR i brama; dla infrastruktury lista adresów zarządzania, protokół, przypisany profil dostępu oraz jawnie dozwolony zakres urządzeń. Pola wymagane i opcjonalne są oznaczone. Interfejs prowadzi przez wybór profilu i istniejący mechanizm ENV; nie wymaga wklejania sekretów do JSON, czatu lub zwykłych pól/logów. Zmiana mechanizmu przechowywania sekretów wymaga odrębnej decyzji.
4. **Limity i powtarzanie** — widoczne wartości domyślne z jednostkami; ustawienia rzadko używane w sekcji zaawansowanej. Domyślnie pojedyncze uruchomienie.
5. **Sprawdź konfigurację** — walidacja pól oraz podsumowanie planu bez sond. Pokaż, które dane będą odczytywane, skąd i z jakim obciążeniem. Przy błędzie przejdź do właściwego pola/sekcji z opisem poprawki.
6. **Rozpocznij odkrywanie → Postęp → Wynik** — start dostępny dopiero dla poprawnego, aktualnego podglądu. Anulowanie bieżącego zadania i wyłączenie przyszłych uruchomień są rozdzielone i łatwo dostępne; mapa i eksport są w obszarze wyników.

Zmiana trybu ma jawnie wyjaśniać wpływ na konfigurację i zachowywać wprowadzone ustawienia do powrotu, zamiast kasować je po cichu. Nie wymagaj ręcznego czyszczenia dwóch niepowiązanych pól, aby przejść z ICMP do samych odczytów SNMP/SSH. Pola nieaktywne nie uczestniczą w podsumowaniu wykonywanego zadania. Wcześniejszy podgląd traci ważność po zmianie istotnych ustawień; start nie może użyć ukrytej lub nieaktualnej konfiguracji.

Zwykła konfiguracja urządzeń i profili ma korzystać z opisanych formularzy, z dodawaniem/edycją elementów oraz walidacją. Edycja JSON może pozostać wyłącznie opcją zaawansowaną, nie obowiązkowym krokiem podstawowej obsługi. Nie ukrywaj podstawowych ustawień infrastruktury pod nazwą „seedy”.

### 7.1.2. Ikony „i” i krótkie podpowiedzi przy ustawieniach

Każde pole wymagające wyjaśnienia oraz nieoczywiste działanie otrzymuje obok etykiety spójną ikonę **„i”**. Podpowiedź ma dotyczyć dokładnie tego elementu, mieć 1–2 krótkie zdania po polsku i podawać znaczenie, potrzebny format/jednostkę lub skutek działania. Dłuższa instrukcja może być dostępna osobno; tooltip nie zastępuje widocznej nazwy pola, wartości, komunikatu błędu ani podsumowania zakresu.

- Podpowiedź pojawia się po najechaniu kursorem i po ustawieniu fokusu klawiaturą. Kliknięcie/dotknięcie umożliwia jej otwarcie także bez myszy; Escape lub ponowne kliknięcie pozwala ją zamknąć.
- Ikona ma dostępną nazwę, np. „Informacja: zakres IPv4”, widoczny fokus i odpowiednie powiązanie z treścią pomocy. Daje się obsłużyć klawiszami Tab i Enter/Spacja. Pomoc przy niedostępnym przycisku nadal jest dostępna i wyjaśnia, dlaczego działanie jest zablokowane.
- Podpowiedź jest czytelna i nie zasłania edytowanego pola ani przycisku startu. Można przenieść na nią kursor, aby ją przeczytać. Pomoc działa lokalnie/offline, bez CDN, połączeń z urządzeniami i uruchamiania kolektorów.
- Walidacja i niezbędne ostrzeżenia są widoczne przy polu, nie tylko w ikonie. Teksty nie zawierają rzeczywistych sekretów ani przykładów zachęcających do wklejania haseł w jawne pola.

Przykładowe treści do wdrożenia:

| Element | Podpowiedź „i” |
|---|---|
| Połączenie sieciowe | Wybierz połączenie laptopa używane do badania tej sieci. Pokazujemy jego aktualny adres IPv4. |
| Zakres IPv4 | Adres sieci z maską, np. 192.0.2.0/24. W trybie lokalnym zakres musi należeć do sieci wybranego połączenia. |
| Urządzenia startowe | Routery lub switche, z których odczytamy dane o sieci. Wpisz ich adresy zarządzania. |
| Profil dostępu | Wybierz przygotowany dostęp SNMP lub SSH tylko do odczytu. Dostępność protokołu i uprawnień zależy od urządzenia. |
| Dozwolony zakres zarządzania | Ogranicza urządzenia, do których wolno wysłać zapytania zarządzania. Nie uruchamia skanowania wszystkich hostów w tych podsieciach. |
| Odkrywanie sąsiadów LLDP | Pozwala odczytywać kolejne urządzenia wskazane przez LLDP, wyłącznie w dozwolonym zakresie. Wymaga pasującego profilu dostępu. |
| Tempo | Maksymalna liczba nowych celów ICMP na sekundę. Wyższa wartość zwiększa obciążenie sieci. |
| Równoległość | Maksymalna liczba jednocześnie badanych celów. Nie określa liczby prób dla jednego adresu. |
| Powtarzanie | Po zakończeniu zadania uruchamia kolejne po wybranym interwale. Wyłączenie powtarzania nie przerywa bieżącego zadania. |
| Sprawdź konfigurację | Weryfikuje ustawienia i pokazuje plan bez sondowania hostów ani odczytów SNMP/SSH. |
| Filtr VLAN | Pokazuje urządzenia i relacje dla VLAN-u ustalonego z danych infrastruktury. Nie zmienia VLAN-u laptopa. |
| Eksport obrazu | Zapisuje widoczny widok mapy z aktualnymi filtrami. Eksport danych obejmuje pełny wybrany wynik. |

Krótki odbiór ręczny: nowy użytkownik konfiguruje lokalną sieć oraz odczyt urządzeń z przygotowanym profilem, bez edycji JSON i bez znajomości pojęcia „seed”; rozpoznaje zakres i uruchamia tylko wybrany tryb. Osobno sprawdzamy tooltip kursorem, klawiaturą i kliknięciem, pomoc przy zablokowanym starcie oraz działanie offline. Chronimy automatycznie jedynie istotne granice: zgodność trybu/konfiguracji/podglądu, brak niejawnego startu i redakcję sekretów.

### 7.2. Czytelna mapa sieci i rola routera

Status: poprawa prezentacji do wdrożenia. Obecna mapa lokalna przedstawia relacje z segmentem; położenie węzłów nie potwierdza przebiegu kabla. Laptop nie jest korzeniem fizycznej infrastruktury.

- Węzeł źródłowy: „Ten komputer”; segment: „Sieć lokalna … — VLAN nieustalony”, dopóki nie ma dowodu VLAN ID. Podsieć IPv4 i VLAN to różne informacje.
- Brama wyróżniona jako „Brama domyślna — według ustawień laptopa”. Rola routera z tras nie dowodzi bezpośredniego fizycznego podłączenia każdego hosta do tego routera.
- Widok logiczny ma jednoznacznie pokazywać relacje urządzenie–segment i brama–segment, z legendą „Wspólna sieć; połączenia kablowe nieustalone”. Układ nie może sugerować, że hosty są podłączone do laptopa.
- Widok infrastruktury przedstawia router/switch L3 → switche → hosty tylko dla potwierdzonych relacji. Kandydaci, uplinki, nieznane urządzenia pośrednie i niepełne porty pozostają widoczne jako niepewność. Sam ARP/ping nie uprawnia do narysowania kabli host–router.

Odbiór: prosty LAN bez SNMP ma czytelnie wyróżnioną bramę i segment; fixture zarządzalny z VLAN/LLDP pokazuje infrastrukturę i rzeczywiste porty, bez dopowiadania kabli przy braku dowodów.

## 8. Etapy i punkty odbioru

**Aktualny krok:** Etap 4 zatwierdzony w przedstawionym zakresie 25 października 2026 r. Przygotowano [plan Etapu 5 — odbiór i pakowanie MVP](poradniki/ETAP_5_ODBIOR_I_PAKOWANIE_MVP.md), [propozycję ADR-007](decisions/ADR-007-pakowanie-i-odbior-wydania.md) oraz [kartę prób](etap-5/KARTA_ODBIORU_ETAP_5.md). Plan zatwierdzono do wdrożenia słowami „Tak, zatwierdzam wdrożenie Etapu 5”. [Raport kandydata](etap-5/RAPORT_ETAP_5.md) opisuje wykonany odbiór macOS i pozostałe warunki. Nie potwierdzono jeszcze Windows/NTFS, realnego SNMP/SSH, pełnego testu bez Internetu/cache ani łącznego RAM aplikacja+karta; odbiór Etapu 4 nie zamyka tych zadań. Baza poprawek LAN: 0.4.1; bieżący kandydat pakietu: 0.5.0rc1. Późniejszy [rzeczywisty odbiór LAN](etap-4/ODBIOR_LAN_2026-10-25.md) wykazał poprawną kolekcję, ale błędny endpoint rozgłoszeniowy i duplikat własnego IPv4. Poprawiono je w 0.4.1: [raport regresji offline](etap-4-1/RAPORT_ETAP_4_1.md). Formularz odtworzono i poprawiono w rzeczywistej przeglądarce na danych syntetycznych. Pełny odbiór przyszłej paczki pozostaje niewykonany; implementację Etapu 5 zatwierdzono osobno, a końcowy odbiór nadal wymaga wyników.

| Etap | Zakres | Wynik |
|---|---|---|
| 0. Ustalenia | Karta i ujednolicenie wymogu startu bez poświadczeń | Zatwierdzenie historyczne zachowane; późniejsze wymaganie dopisane |
| 1. Próba komponentów | Venv, psutil + adapter OS, podstawowy przekrój bez SNMP/SSH, panel offline/PNG/SVG, osobne próby SNMPv2c/v3 i SSH | Raport z oddzielnym wynikiem odkrywania podstawowego i rozszerzonego |
| 2. Model i kolektory | Obserwacje lokalne i zarządzające, SQLite, statusy/świeżość, limity, izolacja, IF/ARP/FDB/VLAN/LLDP | Snapshot z dowodami; brak SNMP nie blokuje kolektora podstawowego |
| 3. Topologia i historia | Segment logiczny, korelacja rozszerzona, uplinki, konflikty, confidence, porównania zakresów | Poprawne mapy i historia na kontrolowanych danych |
| 4. Panel | Scenariusz bez seedów, opcjonalne profile, postęp, mapa, filtry, szczegóły, eksporty | Kompletny przepływ operatora |
| 4.1. Poprawki LAN | Broadcast, własny IPv4, odtwarzanie formularza i wersja reguł | Wdrożono 0.4.1, 54 testy i replay offline OK; wynik do zatwierdzenia |
| 5. Odbiór i pakowanie | Windows/macOS, instalacja, protokoły i materiały komponentów | 0.5.0rc1: paczki obu platform, odbiór macOS OK; pełny odbiór otwarty |
| 5B. Czytelny panel i konfiguracja | Komunikaty, formularze, tryby źródeł, pomoc „i”, mapa i nowy kandydat | [Wdrożono 0.5.0rc3](etap-5b/RAPORT_ETAP_5B.md); 71 testów OK, macOS ZIP i Windows kit; próby częściowo otwarte |
| 5D.1. Odkrywanie przez VPN | Jawny zdalny zakres IPv4 przez potwierdzoną trasę; scenariusz Tailscale → OPNsense → LAN | [Wymaganie i plan zapisane 28 listopada 2026 r.](poradniki/ETAP_5D_1_ODKRYWANIE_PRZEZ_VPN.md); propozycja ADR-010, bez implementacji i odbioru |

Cel organizacyjny: tygodnie pracy, bez wielomiesięcznego budowania własnych protokołów. Wstępna rezerwa: Etap 1 2–4 dni; Etap 2 4–6; Etap 3 3–4; Etap 4 3–4; Etap 5 2–3. Łącznie 14–21 dni pracy i 3–5 dni bufora po przygotowaniu stanowisk; szacunek do korekty po Etapie 1. Oczekiwanie na urządzenia i drugi OS zwiększa czas kalendarzowy. Nie jest to obietnica pełnego wsparcia każdego producenta, VRF/MLAG ani każdego hosta.

Brak laboratorium SNMP/SSH nie blokuje podstawowego przekroju. Próby rozszerzone pozostają oznaczone jako niewykonane; nie deklarujemy pełnego MVP bez ich odbioru lub jawnej decyzji o ograniczeniu wydania. Na końcu każdego etapu przedstawiamy konkretny wynik do zatwierdzenia przed następnym.

### 8.1. Uwagi po niezależnym review — wdrożenie 3.1

24 października 2026 r. porównano niezależne review z kodem i planem. [Weryfikacja oraz rejestr R01–R09](reviews/REVIEW_2026-10-24.md) rozdziela potwierdzone problemy, zatwierdzone ograniczenia zakresu i niewykonane odbiory.

Zatwierdzony poleceniem użytkownika krok przed integracją aktywnego odkrywania z panelem: ograniczenie odczytów tras per cel przy zachowaniu aktualności stanu, poprawne źródło IPv4 na Windows, oddzielenie globalnej blokady kolekcji od blokad projektów, doprecyzowanie ochrony ACL i małe sprawdzenia parserów. Jeden aktywny cykl pozostaje wymaganiem; nie włączamy równoległych skanów jako skutku zmiany locka.

**Status: wdrożono 0.3.1 i wykonano odbiór offline (38 testów).** [Szczegółowy plan](poradniki/ETAP_3_1_POPRAWKI_PO_REVIEW.md) i [raport](etap-3-1/RAPORT_ETAP_3_1.md) rozdzielają wykonany kod i niewykonane odbiory Windows/NTFS/switcha. Nie zmieniono zakresu MVP ani statusu odbioru Etapu 3. Linux pozostaje późniejszym rozszerzeniem, nowe SSH wymagają wyboru platform i próbek. Próby Windows/SNMP/SSH nadal wymagają środowiska i osobnego zakresu operatora; nie oznaczamy ich jako wykonanych. Kwestie redystrybucji są już prowadzone w [dokumencie licencji](licencje/STAN_PRAWNY_I_DYSTRYBUCJA.md) i muszą zostać zamknięte dla konkretnego artefaktu w Etapie 5.

## 9. Minimalne sprawdzenia

Automatycznie chronimy tylko krytyczne reguły: zakres/interfejs i limit celów, timeout/anulowanie, niepełny cykl i stary cache bez fałszywej obecności/zniknięcia, brak wymyślonego portu/VLAN i MAC za routerem, izolację projektów, bridgePort/ifIndex/VLAN, uplinki/konflikty i brak sekretów/operacji zapisu.

Ręcznie: domowy LAN bez SNMP/SSH i bez Internetu, kontrolowany host bez ICMP, zmiana interfejsu/VPN, panel/eksporty, następnie laboratorium port/VLAN/uplink/awaria. Bez rozbudowanej warstwy testowej i CI/CD. Nie testujemy ponownie kryptografii ani całych bibliotek.

Większy snapshot pozostaje próbą wydajnościową D14: 50 switchy, 1000 hostów, 20 VLAN-ów, 50 tys. obserwacji; cel 30 s na import/korelację, 5 s na widok infrastruktury i 1,5 GB łącznie aplikacja + karta przy minimum 6 GB RAM. Wartości mierzymy, nie traktujemy ich jako limitu produktu.

## 10. Struktura docelowa

```text
Maper sieci/
  README.md
  AGENTS.md
  docs/
    README.md
    WYMAGANIA_PROJEKTU.md
    PLAN_STARTOWY.md
    THIRD_PARTY_NOTICES.md
    poradniki/
    decisions/
    etap-1/
    etap-2/
    etap-3/
    archiwum/
  pyproject.toml
  third_party_licenses/
  prototypes/tools/                        # próby, nie gotowa aplikacja
  src/mapper/
    app.py
    discovery/                  # interfejsy, adapter OS, zakres, sondy
    collectors/                 # opcjonalne SNMP/SSH
    topology/
    storage/
    ui/
  examples/snapshots/
  tests/critical/
```

Rzeczywiste dane poza repozytorium. Istniejące ręcznie utworzone próby w `prototypes/tools/` pozostają robocze; aktualizacja dokumentów ich nie przenosi ani nie nadpisuje. Układ `tools/` w poradniku jest układem docelowym próby. Nie deklarujemy gotowego skanera na podstawie samych dokumentów.

## 11. Pozostałe zadania

Stan przekazania Etapu 1 i dostępność dowodów zapisujemy w zadaniu 2.0 nowego planu; nie powtarzamy całego odbioru tylko z powodu rozpoczęcia następnego etapu.

Nie otwieramy ponownie zatwierdzonych D01–D14. Sprawdzamy nowe szczegóły: zgodność `psutil`, parsery tras/sąsiadów i wywołania ping na obu OS, zachowanie cache i Wi-Fi oraz proponowane krótkie deadline'y. Wersje przypinamy dopiero po próbie.

Do wykonania pozostają materiały laboratoryjne SNMPv3/SSH, źródło OUI i warunki zależności, rzeczywiste zasoby stanowisk oraz przypadki VRF/LAG/stack/MLAG. Nazwy przez aktywne DNS/mDNS, bezpośrednie sondy ARP wymagające uprawnień, dodatkowe parsery SSH i Linux mogą być rozszerzeniami po podstawowym MVP.

### 11.1. Kolejność po odbiorze lokalnego LAN — czytelność i wiele VLAN-ów

Szczegółowy zakres, pakiety prac B0–B6, kryteria U1–U10 i dalsze kroki 5C/5D zawiera [plan Etapu 5B](poradniki/ETAP_5B_CZYTELNY_PANEL_I_KONFIGURACJA.md). Status: zatwierdzony i wdrożony 0.5.0rc3, z otwartymi warunkami według karty 5B.

1. Wdrożono wymagania językowe, formularze, ikony „i” i prezentację mapy w 0.5.0rc3. Domknąć otwarte próby z [karty 5B](etap-5b/KARTA_ODBIORU_ETAP_5B.md), bez powtarzania testów sprzętowych na podstawie samego planu.
2. Przygotować odrębny odbiór rozszerzony: urządzenie L3 z ARP dla co najmniej dwóch VLAN-ów oraz zarządzalne switche z FDB/VLAN/IF-MIB/LLDP. Korzystać z istniejących kolektorów SNMPv2c/v3 lub obsługiwanego SSH; nie pisać własnego protokołu.
3. Potwierdzić widoczność tabel i konteksty/VRF, następnie korelację IP–MAC–port–VLAN oraz relacje infrastruktury. Domyślny kontekst SNMP nie dowodzi wspólnej domeny adresowej. Nie scalać routera i switcha wyłącznie dlatego, że pola context są puste lub nazwy identyczne. Kontekst oznaczyć jako znany dopiero po potwierdzeniu; nie wpisywać zmyślonego contextName do agenta.
4. Spisać faktyczne luki: odczyt adresów/prefiksów interfejsów L3/SVI i ich powiązania z VLAN, identyfikacja ról urządzeń, wymagane konteksty producenta i parsery. Obecny wykaz tabel nie zawiera IP-MIB ipAddressTable/ipAddressPrefixTable ani pełnej topologii routingu. Sama nazwa „Vlan10”, ifIndex lub VLAN ID nie dowodzi podsieci.
5. Odkrywanie VLAN-ów przez odczyt switcha, hosty widoczne w ARP/FDB i aktywne sondowanie wielu podsieci traktować jako osobne wyniki. Odczyt zarządzania może dostarczyć dane spoza VLAN-u laptopa; nie potrzebuje przełączania laptopa do każdego VLAN-u, jeśli istnieje dostęp do właściwych agentów i tabel.
6. Obsługa aktywnych sond w sieciach routowanych pozostaje **propozycją rozszerzenia**. Konkretny przypadek VPN zapisano 28 listopada 2026 r. w [planie 5D.1](poradniki/ETAP_5D_1_ODKRYWANIE_PRZEZ_VPN.md) i [propozycji ADR-010](decisions/ADR-010-odkrywanie-sieci-routowanych-przez-vpn.md): interfejs tunelu z adresem /32, zdalna podsieć przez Tailscale/OPNsense, sprawdzenie źródła i efektywnej trasy, jawny zakres, limity i anulowanie. Przed implementacją rozstrzygnąć kontrakt konfiguracji/eksportu oraz izolację kontekstu. Nie poszerzać automatycznie zakresu na podstawie znalezionych VLAN-ów, tras ani LLDP. Dotychczasowa kolejność 5C/5D pozostaje; planowanie scenariusza VPN nie zamyka odbioru 5C.

Odbiór sprzętowy wymaga osobnego polecenia operatora i zakresu urządzeń zarządzania. Przypadek minimalny: dwa VLAN-y, host aktywny, host tylko w cache, switch pośredni/uplink, częściowo niedostępna tabela oraz brak scalania nieznanych VRF. Dokumentacja operatora: [odkrywanie VLAN-ów z dostępem do urządzeń](poradniki/ODKRYWANIE_VLAN_Z_DOSTEPEM_DO_URZADZEN.md).

Instrukcje: [Etap 0](poradniki/ETAP_0_USTALENIA.md), [karta decyzji](poradniki/KARTA_ETAP_0.md), [Etap 1 — komponenty](poradniki/ETAP_1_PROBA_KOMPONENTOW.md), [Etap 1 — odkrywanie podstawowe](poradniki/ETAP_1_ODKRYWANIE_PODSTAWOWE.md).

Wynik Etapu 3: [raport](etap-3/RAPORT_ETAP_3.md), [instrukcja uruchomienia](poradniki/ETAP_3_URUCHOMIENIE_I_ODBIOR.md), decyzja `ADR-003`. Bez nowych sond podczas implementacji i odbioru.
