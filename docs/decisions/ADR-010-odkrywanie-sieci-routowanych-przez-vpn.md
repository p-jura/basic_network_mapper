# ADR-010 — odkrywanie sieci routowanych przez VPN

Data: 28 listopada 2026 r. Status: **propozycja do przyszłego wdrożenia**. Użytkownik poprosił o dodanie scenariusza do planów; nie polecił implementacji ani aktywnego skanu. Podstawa: [plan 5D.1](../poradniki/ETAP_5D_1_ODKRYWANIE_PRZEZ_VPN.md), [plan główny §11.1](../PLAN_STARTOWY.md#111-kolejność-po-odbiorze-lokalnego-lan--czytelność-i-wiele-vlan-ów), [ADR-005](ADR-005-bezpieczne-sondy-i-blokady.md) i [ADR-006](ADR-006-panel-i-kontroler.md).

## Kontekst

W 0.5.0rc3 walidacja podstawowego odkrywania wymaga zakresu należącego do lokalnej podsieci interfejsu. Tunel VPN może mieć własny adres /32, a jednocześnie trasę do odrębnej sieci za routerem. Tailscale z OPNsense jako routerem podsieci jest konkretnym wymaganym scenariuszem. Istnienie trasy nie potwierdza dostępu przez firewall ani zgody na sondowanie.

Nie wystarczy usunąć warunku lokalnej podsieci: obecny kolektor czyta lokalny ARP i tworzy dowody w kontekście lokalnego segmentu. Te założenia nie opisują zdalnej sieci L3. Wybór /32 obejmującego wyłącznie własny adres może dać zero celów, a panel błędnie przedstawia status `empty` jako niepełny/nieobsługiwany odczyt.

## Proponowane decyzje

1. Dodać jawny tryb „Sieć przez VPN / trasę” obok obecnych źródeł. Zachować dotychczasową walidację lokalnego LAN. Pierwszy przekrój: jeden podany przez operatora prywatny prefiks IPv4, najwyżej 256 celów; nie wykrywać samoczynnie wszystkich sieci tailnetu.
2. Używać systemowej tablicy tras i istniejących adapterów ICMP. Adres /32 tunelu jest adresem źródła, a zdalny CIDR osobnym zakresem zadania. Przed startem wymagać zgodnej, konkretnej trasy do wszystkich wybranych celów przez wskazane połączenie. Sama trasa domyślna nie wystarcza w pierwszym przekroju; nie rozstrzygać niejednoznacznych tras ani nakładających się adresacji przez zgadywanie.
3. Zachować podgląd bez sond, jednorazowy start operatora, jeden aktywny cykl oraz domyślne limity ICMP. Ponownie sprawdzać źródło i trasę przed sondami; utrata/zmiana źródła, interfejsu lub trasy zatrzymuje dalsze sondy i rozbraja powtarzanie. Nie przekierowywać zadania na LAN ani inny VPN. Stosować dotychczasowy krótki cache stanu, limity procesu i anulowanie.
4. Zdalna odpowiedź ICMP potwierdza wyłącznie odpowiedź IP w danym czasie. Nie używać lokalnego ARP do przypisywania zdalnemu hostowi MAC, fizycznego portu czy VLAN-u. Mapa i eksport opisują relację routowaną/logiczny zakres. SNMP/SSH może osobno dostarczać dowody infrastruktury w potwierdzonym kontekście; nie wprowadzać nowego adaptera SSH dla OPNsense w tym zadaniu.
5. Powiązać zakres obserwacji z projektem, trybem, zdalnym prefiksem i potwierdzonym kontekstem dostępu. Nie scalać identycznych IP różnych środowisk lub nieznanych VRF. Porównania historii wymagają zgodnego zakresu; zmiana VPN, niepełny cykl lub awaria nie dowodzi zniknięcia hostów.
6. Przed kodem zatwierdzić wersjonowanie konfiguracji, planu cyklu i źródłowego snapshotu. Dzisiejszy walidator importu ma zamkniętą listę pól, a korelacja zakłada lokalny segment. Nie obiecywać zgodności nowego formatu ze starą aplikacją ani braku migracji bez sprawdzenia. Zachować otwieranie starych projektów i replay starych eksportów; ewentualną migrację SQLite opisać przed implementacją i zabezpieczyć spójnym backupem.
7. Nie zmieniać konfiguracji Tailscale/OPNsense, tras, ACL ani firewalla z Mapera. Dostęp VPN jest warunkiem wejściowym. Nie dodawać zależności, kont chmurowych, port scanu ani nowych protokołów. Puste źródło, niewykonywany odczyt i awaria otrzymują odrębne komunikaty.

## Status i dalszy krok

Propozycja nie zmienia przyjętych granic działającego skanera ani statusu odbiorów. Przed implementacją rozstrzygnąć kontrakt danych i kolejność prac wobec 5C zgodnie z planem 5D.1. Najpierw atrapy tras, tunelu i procesów, potem osobna próba na autoryzowanym zakresie wskazanym przez operatora. Windows oraz konkretne konfiguracje Tailscale/OPNsense raportować oddzielnie; brak deklaracji ich odbioru na podstawie samych testów.
