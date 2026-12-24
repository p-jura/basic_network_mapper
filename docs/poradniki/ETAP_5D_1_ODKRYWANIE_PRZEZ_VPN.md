# Etap 5D.1 — plan odkrywania podsieci przez VPN

Data: 28 listopada 2026 r. Status: **wymaganie zapisane na polecenie użytkownika; plan i ADR pozostają propozycją implementacji**. Bieżący produkt to Python 0.5.0rc3; opis poniżej nie jest instrukcją dostępnej funkcji. Nie uruchomiono sond i nie zmieniono konfiguracji sieci.

Podstawa: prośba „czy mozemy dodac do planow dodanie obslugi takiej sytuacji?”, po wyjaśnieniu scenariusza Tailscale → OPNsense → zdalny LAN; [plan główny §11.1](../PLAN_STARTOWY.md#111-kolejność-po-odbiorze-lokalnego-lan--czytelność-i-wiele-vlan-ów), [dalsze kroki 5D](ETAP_5B_CZYTELNY_PANEL_I_KONFIGURACJA.md#5d--uzupełnienia-l3-i-opcjonalne-skanowanie-sieci-routowanych) i [propozycja ADR-010](../decisions/ADR-010-odkrywanie-sieci-routowanych-przez-vpn.md).

Nie ma osobnego Issue. Ta prośba i poniższe kryteria stanowią wpis planistyczny. Adresy i konfiguracja rzeczywistej sieci pozostają poza repozytorium. Nie ustalono jeszcze kontraktu danych, terminu implementacji ani zakresu ręcznego odbioru.

## 1. Problem i oczekiwany wynik

Operator ma tunel Tailscale do OPNsense oraz trasę do podsieci za nim. Interfejs tunelu ma własny IPv4 z maską /32. Obecny `discovery.basic.target_plan` wymaga, by zakres mieścił się w lokalnej podsieci interfejsu, więc odrzuca zdalny CIDR. Rozszerzenie maski adresu tunelu w formularzu nie wyznacza zdalnej sieci.

Oczekiwany wynik: operator wskazuje zdalny zakres i połączenie, widzi potwierdzoną trasę, źródłowy IPv4, liczbę celów i budżet, uruchamia ograniczone sondy ICMP i otrzymuje zapis odpowiedzi z mapą logiczną. Brak SNMP/SSH nie blokuje tego odkrywania; MAC, port i VLAN pozostają nieustalone bez dodatkowych źródeł.

W diagnozowanym przepływie wystąpiły też dwa problemy do objęcia tym planem: zadanie z zerową liczbą celów oraz opisanie poprawnego pustego źródła (`empty`) jako „odczyt niepełny lub nieobsługiwany”. Nie stanowią dowodu awarii sieci ani wykrycia punktu dostępowego.

## 2. Zakres pierwszego przekroju i warunki wejściowe

- Nowy jawny tryb „Sieć przez VPN / trasę”; obecne tryby lokalny, zarządzający i łączony zachowują dotychczasowe znaczenie. W pierwszym przekroju zadanie VPN obejmuje jeden prefiks prywatnego IPv4 (RFC 1918), jawnie wpisany przez operatora, bez automatycznego dołączania SNMP/SSH lub sąsiednich sieci.
- Jeden laptop, jeden aktywny cykl, istniejący tunel i konkretna systemowa trasa do celu. Maska /32 tunelu nie ogranicza dozwolonego zdalnego CIDR, ale sama obecność VPN nie autoryzuje żadnego zakresu.
- Pierwszy scenariusz sprzętowy: macOS ARM64, Tailscale i OPNsense jako router podsieci. Ogólna logika nie zależy od nazwy `utun` ani od marki routera. Windows wymaga własnej próby źródła, trasy i anulowania; Linux nie jest dodawany w tym zadaniu.
- Źródła: lokalne informacje o interfejsach/trasach oraz systemowe ICMP przez istniejące adaptery. Uprawnienia: zwykły użytkownik; bez uprawnień administratora dla całego panelu, raw socketów i sterowników przechwytywania.
- Tailscale musi udostępniać właściwą podsieć; zatwierdzenie trasy i reguły dostępu są osobnymi warunkami. Trasa w systemie nie dowodzi, że OPNsense/firewall lub host przepuści sondę. Maper nie konfiguruje tych usług i nie pobiera kluczy/API tokenów Tailscale.

Poza zakresem: sondowanie całego tailnetu, zakresów publicznych i Internetu, skanowanie portów, zmiany routera/ACL/tras, pełna mapa routingu, odkrywanie wszystkich VLAN/SVI, nowe platformy SSH i automatyczne potwierdzanie portów fizycznych. Odczyt OPNsense przez nowy adapter API/SSH nie jest częścią 5D.1.

## 3. Przepływ operatora i kontrola trasy

1. Operator wybiera projekt i tryb VPN, odczytuje połączenia/trasy lokalnie bez sond. Lista może wskazać kandydatów, ale znaleziony prefiks nie staje się automatycznie zakresem skanowania. Brak domyślnego skanu adresacji Tailscale.
2. Operator wskazuje połączenie oraz autoryzowany zdalny CIDR. Adres źródłowy i maska tunelu są oddzielone od pola zdalnego zakresu. Zmiana trybu lub sieci unieważnia wcześniejszy podgląd i rozbraja powtarzanie.
3. „Sprawdź konfigurację — bez skanowania” sprawdza konkretną efektywną trasę do każdego celu: najdłuższy prefiks i reguły platformy, interfejs oraz źródło. W pierwszym przekroju sama trasa domyślna nie wystarcza. Nie wyprowadzać źródła z adresu bramy lub maski; wybór źródła potwierdzić przez adapter OS.
4. Brak trasy, niejednoznaczność, nakładanie z lokalnym LAN albo trasa przez inne połączenie blokują start z opisem przyczyny. Gdy tylko część zakresu jest zgodna, operator musi zawęzić zakres i ponownie go sprawdzić; nie obcinać go po cichu. Zero celów również blokuje start i wyjaśnia np. wybór własnego /32.
5. Podgląd pokazuje źródło, interfejs, zdalny CIDR, dopasowaną trasę i next hop, jeśli system go udostępnia, liczbę celów, tempo, równoległość, timeout i budżet. Brak jawnego next hop przy tunelu nie jest sam w sobie błędem, jeżeli adapter potwierdził trasę i źródło. Podgląd ważny 120 s, jeden start.
6. Po jawnym starcie kontroler ponownie sprawdza plan i przed sondami odświeża stan według ADR-005. Zmiana/utrata źródła, trasy lub tunelu zatrzymuje wydawanie kolejnych sond, anuluje ograniczone operacje i zapisuje częściowy wynik z powodem. Nie korzystać z awaryjnego wyjścia przez LAN ani inny VPN. Zmiana reguł firewalla niewidoczna w trasach pozostaje ograniczeniem diagnostyki.
7. Postęp pokazuje odpowiedzi, brak odpowiedzi, błędy i niewykonane cele. Osobne przyciski przerywają bieżący cykl i wyłączają przyszłe uruchomienia. Powtarzanie domyślnie wyłączone; każdy kolejny cykl ponownie weryfikuje trasę.

## 4. Budżet i interpretacja danych

| Parametr | Propozycja dla pierwszego przekroju |
|---|---|
| Liczba celów | Najwyżej 256 po odjęciu własnych adresów; jeden jawny podzakres |
| Tempo / współbieżność | 5 nowych celów/s, najwyżej 4 procesy ICMP |
| Sondy i ponowienia | Jedna sonda na cel, bez automatycznych ponowień |
| Timeout | 3 s na proces ICMP; 5 s na systemowy odczyt |
| Budżet | 240 s na zdalne sondowanie, dotychczasowy globalny deadline cyklu 4 h jako dodatkowy limit; jego wydłużenie nie wydłuża budżetu sond |
| Anulowanie | Zatrzymanie nowych sond i zakończenie procesów w ograniczonym czasie; brak porzuconych workerów |

Zachować walidację adresów, `shell=False` i listy argumentów. Zmiana limitów wymaga nowego podglądu; nie zwiększać ich automatycznie po timeoutach. Budżety są ograniczeniami pracy, a nie obietnicą pełnego wykrycia hostów.

Lokalny ARP nie jest źródłem MAC zdalnych hostów. Dla zdalnej kolekcji oznaczyć lokalny odczyt sąsiadów jako niewykonywany/nieadekwatny, bez fałszywego błędu. Nie utożsamiać adresu tunelu, routera, segmentu i punktu dostępowego. Mapa pokazuje zdalny zakres jako relację logiczną/routowaną, bez domniemanych kabli i VLAN ID.

Źródło i czas odpowiedzi ICMP pozostają dowodem świeżej odpowiedzi IP. Brak odpowiedzi, timeout, niedostępna trasa i stary cache mają odmienne znaczenie. Nie usuwać hostów po awarii VPN i nie uznawać nowo odczytanego ARP z routera za świeżą odpowiedź każdego hosta.

## 5. Konfiguracja, izolacja, historia i eksport

Przed implementacją doprecyzować ADR-010: nazwy pól i wersję konfiguracji/planu, zapis potwierdzonej trasy i źródła, zakres kontekstu zdalnego oraz zgodność źródłowego snapshotu. Obecne walidatory `config.validate_config` i `snapshots.read_snapshot` odrzucają nieznane pola. Nie dopisywać danych tak, by stary import pozornie akceptował wynik jako lokalny skan.

Identyczne IP w różnych projektach pozostają izolowane. Zmiana zdalnego środowiska przy tej samej adresacji wymaga innego projektu lub potwierdzonego, odrębnego kontekstu. Nie scalać lokalnego i zdalnego zakresu ani różnych VRF wyłącznie po IP, nazwie czy pustym `context`. Klucz porównywalności historii obejmuje projekt/kontekst, tryb i zakres dostępu; zmiana tunelu/źródła lub częściowy cykl nie zwiększa licznika braku obserwacji.

JSON/CSV zachowują tryb, zakres, źródła, status kolekcji, świeżość oraz jawnie nieustalone MAC/port/VLAN. Stare projekty i eksporty mają nadal działać; jeżeli potrzebna migracja, opisać ją w ADR przed kodem, z backupem i ścieżką powrotu. Offline i import nie uruchamiają sond. Nie zmieniać SQLite ani reguł tożsamości bez opisanej potrzeby.

## 6. Pakiety prac

| Krok | Wynik przed przejściem dalej |
|---|---|
| D0 — kontrakt | Rozstrzygnięty ADR-010, wersjonowanie danych, konteksty, zależność/kolejność wobec 5C i zatwierdzenie implementacji |
| D1 — zakres i trasa | Oddzielny planner VPN, wybór źródła, konkretna trasa, limit celów, odmowa przy niejednoznaczności/zerze |
| D2 — kolekcja | Adaptery ICMP z kontrolą VPN i anulowaniem, bez lokalnego ARP dla zdalnych MAC; brak regresji lokalnego skanu |
| D3 — dane i mapa | Rozdzielony zakres zdalny, konserwatywna historia, eksport/replay i ewentualna migracja według D0 |
| D4 — panel i diagnostyka | Formularz VPN, podgląd trasy/budżetu, odrębne `empty`, `not_requested`, brak odpowiedzi i błędy |
| D5 — odbiór offline | Małe testy krytyczne V1–V10, kontrola istniejących testów dotkniętych modułów i instrukcja operatora |
| D6 — odbiór operatorski | Osobny zakres i polecenie sond; raport Tailscale/OPNsense oraz oddzielne wyniki platform/paczki |

Planowanie 5D.1 jest wykonane na obecne polecenie. Dotychczasowa kolejność 5C/5D nie zostaje automatycznie zmieniona: D0 ma rozstrzygnąć ewentualne wydzielenie VPN do wcześniejszej implementacji. Automatyczne adresy SVI i powiązania VLAN–podsieć nadal zależą od wyników 5C. Brak terminu ani nowego numeru wydania na etapie zapisu wymagania.

## 7. Kryteria odbioru — do wykonania

Wszystkie poniższe kryteria są **niewykonane dla nowej funkcji**. Testy automatyczne korzystają wyłącznie z atrap i syntetycznych danych. Przykład testowy: `vpn-demo0` z własnym adresem /32 i trasą do `192.0.2.0/24`; prefiks dokumentacyjny dopuszczony wyłącznie w atrapie, bez ruchu do rzeczywistej sieci.

| ID | Sprawdzenie i oczekiwany wynik |
|---|---|
| V1 | Tunel /32 i zdalny prefiks z konkretną trasą dają poprawny podgląd; lokalny tryb nadal odrzuca zdalny CIDR |
| V2 | Start/podgląd nie skanują automatycznie; aktualny podgląd pozwala na jeden ręczny start; zero celów blokuje start |
| V3 | Brak trasy, sama trasa domyślna, trasa przez LAN/inny VPN i niejednoznaczność blokują cały plan; bardziej szczegółowa trasa ma pierwszeństwo |
| V4 | Zerwanie VPN, zmiana źródła/next hop lub efektywnej trasy nie wysyłają dalszych sond przez inne wyjście; wynik częściowy i powód są zapisane |
| V5 | Limit liczby celów, tempo, pula, timeout, deadline i anulowanie działają na atrapach procesów; worker nie pozostaje po zakończeniu |
| V6 | ICMP potwierdza tylko IP; brak lokalnego ARP/MAC bramy jako MAC zdalnego hosta, brak zgadywania portu/VLAN/modelu |
| V7 | Rozłączne projekty/konteksty z tym samym IP nie mieszają danych; awaria i zmiana zakresu nie generują fałszywego zniknięcia |
| V8 | `empty`, niewykonywany odczyt, błąd parsera, timeout i brak odpowiedzi mają poprawne, różne komunikaty; stare puste wyniki nie są opisywane jako awaria |
| V9 | Odczyt starych projektów, import starego snapshotu i nowy eksport/replay zachowują pochodzenie, zakres i ograniczenia; offline blokuje kolektory |
| V10 | UI/CLI dzielą walidację; brak obejścia zakresu, sekretów w danych i zmian konfiguracji urządzeń; istniejący lokalny przepływ działa |
| V11 | Osobna próba macOS + Tailscale + OPNsense: zatwierdzony mały zakres, znany odpowiadający host i host bez ICMP; zapisane rzeczywiste wyniki, bez obietnicy kompletności |
| V12 | Osobny odbiór Windows źródła/trasy i gotowej paczki; bez deklaracji wsparcia na podstawie próby macOS lub samych atrap |

Do ręcznego odbioru operator wskazuje zakres, znane hosty testowe i reguły dostępu. Najpierw pokazujemy plan z interfejsem, źródłem, liczbą celów i budżetem, potem osobna świadoma akcja startu. Trasa nie zastępuje autoryzacji skanowania. Nie przechowywać prywatnych IP, eksportów i screenshotów rzeczywistego środowiska w repozytorium.

## 8. Źródła i status przekazania planu

- Bieżący kod: `src/mapper/discovery/basic.py` (`target_plan`), `discovery/system.py` (`route_matches`, `SystemAdapter.probe`), `config.py`, `snapshots.py` i `ui/panel.py` (komunikaty statusów). To opis ograniczeń 0.5.0rc3, nie potwierdzenie nowej implementacji.
- [Tailscale — subnet routers](https://tailscale.com/docs/features/subnet-routers): dostęp do podsieci, rozgłaszanie/zatwierdzanie tras i odrębne reguły dostępu.
- [Tailscale — OPNsense](https://tailscale.com/docs/install/opnsense): integracja i warunki dostępu przez firewall. Instrukcje konfiguracji zależą od użytej wersji; nie zmieniamy jej przy aktualizacji planu.

Zmiana obejmuje dokumentację planistyczną i propozycję decyzji. Bez zmian w kodzie, zależnościach, paczkach, konfiguracji urządzeń i rzeczywistych danych. Walidacja dokumentów jest raportowana w przekazaniu; V1–V12 pozostają otwarte. Następny krok wdrożeniowy to D0, bez uruchamiania prób sieciowych na podstawie samego planu.
