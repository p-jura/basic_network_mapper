# Odkrywanie wielu VLAN-ów z dostępem do urządzeń sieciowych

Data: 7 listopada 2026 r. Własny mapper Python, kandydat 0.5.0rc2. Instrukcja wyjaśnia istniejące kolektory i ograniczenia; nie jest potwierdzeniem sprzętowego odbioru SNMP/SSH ani zgodą na nowe odczyty. Poprawa języka i mapy jest zapisana w [planie §7.1–7.2](../PLAN_STARTOWY.md#71-czytelny-język-panelu--wymaganie-z-7-listopada-2026-r), jeszcze niewdrożona.

## 1. Co pokazał podstawowy skan

Podstawowy tryb bada wybrany lokalny zakres IPv4, czyta lokalne trasy i ARP. Nie wykrywa numeru VLAN-u z samego IP i nie dowodzi, że urządzenia są podłączone bezpośrednio do laptopa lub routera. Węzeł segmentu oznacza wspólną sieć, a położenie grafu nie oznacza kabla.

Podsieć IPv4 i VLAN nie są tym samym. W typowej konfiguracji jeden VLAN ma jedną podsieć, ale możliwe są inne układy. Obecny mapper nie potwierdził VLAN ID w odebranym podstawowym skanie. Zmiana CIDR na inną podsieć nie przełącza Wi-Fi, portu ani VLAN-u laptopa.

## 2. Jak poznać inne VLAN-y z jednego stanowiska

Laptop może czytać adres zarządzania routera/switcha L3 i switchy L2 przez routing, jeśli ma dostęp do ich usług zarządzania. Nie musi znajdować się w każdym VLAN-ie użytkowników. Dostęp do agentów i udostępnianych tabel jest odrębną sprawą od możliwości pingowania hostów w tych VLAN-ach. Sam dostęp do panelu WWW urządzenia nie gwarantuje SNMP ani obsługi jego SSH przez mapper.

| Źródło | Co dostarcza | Czego samo nie dowodzi |
|---|---|---|
| Router lub switch L3: ARP | Powiązania IP–MAC wraz z interfejsem/kontekstem | Fizyczny port hosta, kompletność wszystkich urządzeń |
| Switche: FDB | MAC widoczny przez dany port i bazę FDB | Bezpośredni kabel do hosta na uplinku |
| Switche: konfiguracja VLAN | Lista VLAN-ów, porty, tagowanie, PVID; mapowanie FDB ID–VLAN | IP/podsieć każdego VLAN-u bez dodatkowego źródła L3 |
| IF-MIB i LLDP | Nazwy/opisy portów, sąsiedztwo infrastruktury | Widoczność wszystkich switchy, jeśli LLDP/dane są niedostępne |

Mechanizmy tabel ARP/IP-MIB opisuje [RFC 4293](https://www.rfc-editor.org/rfc/rfc4293.html), a Q-BRIDGE-MIB i mapowanie FDB/VLAN [RFC 4363](https://www.rfc-editor.org/rfc/rfc4363.html). MAC hosta za routerem pobieramy z urządzenia obsługującego jego segment; lokalny ARP laptopa nie zastępuje tego źródła.

## 3. Procedura dla obecnego kodu

1. Zidentyfikuj adresy zarządzania: przynajmniej urządzenie L3 obsługujące VLAN-y i zarządzalne switche. Ustal typy/model/system oraz dozwolony zakres odczytu.
2. Przygotuj istniejący dostęp tylko do odczytu: SNMPv3 authPriv, ewentualnie SNMPv2c RO lub obsługiwane SSH. Obecny profil v3 obsługuje SHA-256/SHA-1 i AES-128. SSH w tej wersji jest ograniczone do `cisco_ios`, ze sprawdzonym kluczem hosta; samo działające logowanie SSH na innej platformie nie oznacza wsparcia parsera.
3. W panelu utwórz osobny projekt. W sekcji **Seedy i profile — opcjonalnie** dodaj adresy urządzeń, profile i dozwolone zakresy zarządzania. W profilu są tylko nazwy zmiennych ENV. Sekrety dostarcz przed uruchomieniem procesu, poza JSON, argumentami i historią terminala. Nie przesyłaj ich na czacie.
4. Dla samego odczytu urządzeń usuń wybór lokalnego interfejsu i wyczyść CIDR; w konfiguracji odpowiada temu `basic: null`. To pozwala przygotować zadanie SNMP/SSH bez lokalnego skanu ICMP. Pole „Dozwolone zakresy zarządzania” obejmuje adresy agentów, nie jest listą podsieci do automatycznego pingowania.
5. Kliknij **Pokaż zakres — bez sond**. Sprawdź urządzenia, protokoły, zakres zarządzania i budżet. Odczyty uruchamiaj osobną świadomą akcją operatora. Lista VLAN-ów nie rozszerza samoczynnie autoryzacji na ich hosty.
6. Oceń dane i statusy tabel. Brak uprawnień, timeout albo brak obsługi tabeli oznacza niepełny odczyt. Pusta poprawnie odczytana tabela nie dowodzi, że VLAN lub hosty nie istnieją; ARP/FDB są zależne od ruchu i czasu starzenia.
7. Potwierdź konteksty/VRF i korelację ARP–FDB–VLAN. W tej wersji `context` trafia także jako SNMP contextName: nie wpisuj dowolnej etykiety, aby wymusić scalenie. Różne urządzenia w domyślnym kontekście są celowo izolowane, dopóki wspólny kontekst nie jest potwierdzony. `context_status: known` wymaga takiego dowodu; nie należy ustawiać go w ciemno. Nieznane lub nakładające się adresacje muszą pozostać odseparowane.
8. Wczytaj mapę, wybierz filtr VLAN i sprawdź przypisania oraz ich uzasadnienie. FDB na uplinku nie oznacza bezpośredniego podłączenia każdego widocznego MAC-a do tego portu.

[Przykłady struktury profili i seedów](ETAP_2_URUCHOMIENIE_I_ODBIOR.md#5-opcjonalne-snmpssh). Obecny formularz zaawansowany wymaga JSON; nie ma jeszcze gotowego kreatora wielovlanowego. W [planie §7.1.1–7.1.2](../PLAN_STARTOWY.md#711-układ-ustawień-prowadzący-przez-konfigurację) zapisano uporządkowane formularze konfiguracji i ikony „i” z pomocą przy polach; nie są jeszcze zaimplementowane. Nie zmieniamy konfiguracji urządzeń w ramach pracy mappera.

## 4. Co jest w kodzie, a co wymaga rozwoju

| Element | Stan |
|---|---|
| SNMP: ARP, IF-MIB, bridgePort/ifIndex, FDB Q-BRIDGE/BRIDGE, VLAN current/static/PVID, LLDP | Kolektory istnieją; sprzęt i widoczność danych dla konkretnego modelu wymagają odbioru |
| Seedy, profile, dozwolone zakresy i opcjonalna rekurencja LLDP | Istnieją; LLDP wymaga właściwego profilu, jawnego zakresu i danych sąsiadów; nie przełącza VLAN-ów laptopa |
| Korelacja dowodów i konserwatywna izolacja kontekstów | Istnieją; kompletna mapa wymaga dostępnych zgodnych źródeł i potwierdzonego kontekstu |
| Czytelne błędy, nazwy działań/połączeń i wyróżnienie bramy | Dopisane do planu, niewdrożone |
| Automatyczne ustalanie wszystkich podsieci VLAN-ów z adresów L3/SVI | Wymaga uzupełnienia kolekcji i powiązań; obecny TABLES nie obejmuje IP-MIB ipAddressTable/ipAddressPrefixTable |
| Aktywne sondowanie wielu podsieci za routerem | Nieobsługiwane w trybie podstawowym; osobny plan/ADR przed implementacją |

Pierwszy praktyczny odbiór rozszerzony powinien objąć router/switch L3, zarządzalny switch, dwa VLAN-y i znane podłączenie hosta w każdym. Dopiero taki wynik potwierdzi działanie na danym sprzęcie. Rozwój bez własnego stosu SNMP, nowych usług i rozbudowanego CI; chronimy jedynie kluczowe granice zakresu, sekretów i korelacji.
