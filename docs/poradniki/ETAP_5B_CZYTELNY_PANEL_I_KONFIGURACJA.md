# Etap 5B — czytelny panel i konfiguracja odkrywania

Data: **7 listopada 2026 r.** Status: **wdrożone 0.5.0rc3 — użytkownik zatwierdził „wdroz plan”; częściowe odbiory otwarte**. Użytkownik polecił przygotować dalsze prace po dopisaniu wymagań czytelności, układu formularzy i ikon „i”. Obowiązuje uzgodniony proces: propozycja → zatwierdzenie etapu → kod → odbiór. Plan nie autoryzuje nowych sond ani odczytów urządzeń.

Podstawa: [wymagania](../WYMAGANIA_PROJEKTU.md), [plan główny §7.1–7.2](../PLAN_STARTOWY.md#71-czytelny-język-panelu--wymaganie-z-7-listopada-2026-r), [ADR-006](../decisions/ADR-006-panel-i-kontroler.md), [ADR-009](../decisions/ADR-009-samodzielne-paczki-z-interpreterem.md), [poradnik VLAN](ODKRYWANIE_VLAN_Z_DOSTEPEM_DO_URZADZEN.md). Nowy panel korzysta z obecnej architektury; zmiana przechowywania sekretów, reguł topologii lub zakresu protokołów wymaga osobnej decyzji.

## 1. Wynik etapu i stan wejściowy

Użytkownik uruchamia program i samodzielnie przygotowuje lokalny skan albo odczyt routerów/switchy. Wie, co znaczą pola, gdzie znaleźć dostęp do infrastruktury, dlaczego konfiguracja jest odrzucona i co uruchomi przycisk startu. Podstawowa obsługa nie wymaga JSON ani znajomości kodów technicznych. Mapa czytelnie odróżnia laptop, segment i bramę.

Stan zweryfikowany przed planowaniem:

- Kod i paczka kandydująca: 0.5.0rc2. Zmiany poprawki testowej Windows r1 są w drzewie roboczym; nie nadpisujemy ich i nie przypisujemy im nowego zatwierdzenia/commita.
- Obecny panel `src/mapper/ui/panel.py` ma ręczną edycję seedów, profili, zakresów i limitów w JSON; komunikaty często pokazują kody, a role i etykiety grafu bywają techniczne.
- Istnieją kontroler zadań, unieważnianie podglądu, limity, prywatny zapis konfiguracji oraz ochrona Host/Origin/sesji. Korzystamy z nich dalej.
- Istnieje konfiguracja z lokalnym `basic` i równocześnie `seeds`; uproszczenie UI nie może usunąć tego wariantu.
- Ostatni zapisany wynik regresji to 65 testów krytycznych po poprawce socketpair. Przygotowanie tego planu nie uruchamia ich ponownie.
- Odbiór na MacBooku M2 Max / 32 GB potwierdził uruchomienie standalone, panel, SQLite, eksport i jeden lokalny skan. Prywatne wyniki pozostają poza dokumentacją Git; nie są odbiorem SNMP/SSH, Windows ani każdego środowiska.
- Natywne ponowienie builda Windows po r1, odbiór Windows 10/11 i pozostałe warunki [karty 5A](../etap-5a/KARTA_ODBIORU_ETAP_5A.md) pozostają otwarte. Nie zamykamy ich zmianą UI.

## 2. Zakres i granice

Wykonujemy: polskie komunikaty z podpowiedzią, uporządkowany układ, jawne tryby konfiguracji, formularze urządzeń/profili/limitów, kontekstową pomoc „i”, czytelniejszą mapę i statusy, mały odbiór krytyczny oraz nową paczkę kandydującą.

Pozostają: jedna aplikacja Python/Dash, lokalny panel, obecne biblioteki i licencje, SQLite v2, źródłowy snapshot v1, obecna wersja reguł korelacji i CLI. Plan nie dodaje własnego SNMP, CI/CD, nowych usług ani obowiązkowych bibliotek. Zatwierdzony i wdrożony numer kandydata: **0.5.0rc3**.

Poza 5B są aktywne sondy do sieci routowanych, automatyczne rozpoznawanie wszystkich podsieci VLAN/SVI, nowe platformy SSH, zmiana VRF/identyfikacji urządzeń i nowy magazyn haseł. Formularz SNMP/SSH ułatwia istniejące odczyty; nie obiecuje pełnego wsparcia każdego modelu.

## 3. Docelowy przebieg i układ

```text
Projekt / zapisane wyniki
  → Co chcesz odkryć?
  → Połączenie i zakres / Urządzenia i dostęp
  → Limity i powtarzanie
  → Sprawdź konfigurację i podsumowanie
  → Rozpocznij odkrywanie / Przerwij
  → Mapa / szczegóły / historia / eksport
```

Mapa i ostatni wynik pozostają dostępne podczas konfiguracji. Sekcje są logicznie pogrupowane, z krótkim objaśnieniem celu; nie wymagamy wielostronicowego kreatora ani osobnej aplikacji. Na wąskim ekranie sekcje układają się pionowo, a przyciski startu/anulowania i pomoc nie wypadają poza widok.

### 3.1. Tryby konfiguracji i istniejące projekty

| Tryb w UI | Aktywne źródła istniejącej konfiguracji |
|---|---|
| Sieć tego komputera | `basic`; brak aktywnych seedów i rekurencji |
| Routery i switche | `basic=null`; seedy, profile i jawne zakresy zarządzania |
| Sieć komputera oraz urządzenia | `basic` i seedy; podgląd pokazuje oba rodzaje odczytów |
| Otwórz zapisany wynik | Operacja bez kolekcji; import/demo i tryb offline zachowują dotychczasowe zasady |

Tryb prezentacyjny jest wyprowadzany z istniejących pól; nie dodajemy nowego obowiązkowego pola do project.json. Projekt z oboma źródłami otwiera się jako wariant łączony, nie traci seedów ani lokalnego źródła. Projekt bez źródeł wymaga świadomego wyboru sposobu pracy.

Wartości formularza podczas przełączania trybów przechowujemy w jawnym szkicu w pamięci karty, związanym z UUID projektu. Aktywny plan zawiera wyłącznie wybrane źródła. Przy zapisie podsumowanie jasno mówi, jakie źródła zostaną zapisane, a jakie pozostają tylko w szkicu. Bez ukrytego wysyłania nieaktywnych pól do kontrolera. Szkic nie jest nowym trwałym magazynem; odświeżenie karty odtwarza zapisany projekt. Przed świadomym odrzuceniem niezapisanych zmian pokaż informację. Nie mieszamy szkiców różnych projektów i nie zapisujemy ich do localStorage.

Zmiana trybu lub istotnego pola unieważnia token startu i rozbraja powtarzanie. Bieżące zadanie używa własnego niezmiennego planu; edycja szkicu nie zmienia tego planu i nie obchodzi istniejącej blokady zapisu aktywnego projektu.

### 3.2. Formularze

- **Połączenie:** potwierdzona nazwa usługi/typ, jeśli dostępne, nazwa systemowa, źródłowy IP i maska. Gdy system nie dostarcza typu, neutralne „Połączenie sieciowe”. Nie uznajemy automatycznie en0 za Wi-Fi. Odczyt opisów systemowych jest opcjonalny i tylko lokalny; brak opisu nie blokuje pracy. CIDR proponowany z aktualnej maski, z widoczną bramą według tras.
- **Urządzenia:** lista adresów IPv4 zarządzania, przypisany profil i port usługi. Dodawanie, edycja, usuwanie pozycji z potwierdzeniem wpływu na formularz. Port protokołu opisany osobno od portu fizycznego switcha. Duplikaty mają czytelny komunikat; różne rzeczywiste konteksty tego samego agenta są dopuszczalne zgodnie z obecnym modelem.
- **Profile:** SNMPv3 z obecnymi algorytmami, SNMPv2c RO i obecne SSH cisco_ios. Wybór profilu określa wymagane pola. W zwykłej konfiguracji używamy nazwanych formularzy, nie surowego JSON. Profil wskazuje wyłącznie nazwy ENV, a SSH także znany plik kluczy hostów. Wartości sekretów/użytkowników z ENV nie trafiają do HTTP/DOM. UI może pokazać wyłącznie dostępność wymaganych zmiennych. Podgląd wymagań dostępu dotyczy profili użytych przez aktywne seedy/rekurencję; zachowane nieużywane profile nie blokują lokalnego skanu ani nie uruchamiają odczytów. Nie usuwa profilu używanego przez urządzenie bez poprawienia tego powiązania.
- **Konteksty:** zaawansowane pola zachowują oryginalne wartości i `context_status`. Nie nadajemy automatycznie `known`, nie wymyślamy contextName ani wspólnego VRF. Brak wiedzy pozostaje brakiem wiedzy.
- **Dozwolone zakresy:** opisane prefiksy dla adresów zarządzania, z walidacją przynależności seedów. Włączenie LLDP wymaga zakresu i wybranego profilu; nie rozszerza zakresu po cichu.
- **Limity:** zwykłe pola liczbowe z jednostkami dla tempa, równoległości i czasu; pozostałe parametry zaawansowane. Konwersja zachowuje pełny obiekt Limits i ustawienia wczytanego projektu, także poza podstawowym widokiem. Nie podnosimy domyślnych limitów na potrzeby nowego UI.
- **Zaawansowany JSON:** może pozostać osobnym, świadomym trybem edycji całej konfiguracji, z walidacją i podsumowaniem zmian. Jednoznaczne przejście formularze↔JSON, jedno źródło aktywnej konfiguracji, bez dwóch rozjechanych kopii. Nie nadpisujemy nieznanych/nieobsługiwanych danych po cichu.

## 4. Komunikaty i pomoc

Wspólny katalog tekstów UI obejmuje błędy, etykiety, stany i typowe ostrzeżenia. Kody i formaty CLI pozostają stabilne. Komunikat dla człowieka składa się z: co się stało → rozpoznana przyczyna → następny krok; techniczny kod w rozwijanych szczegółach. Nierozpoznany błąd ma bezpieczny ogólny opis i kod, bez surowego tracebacku, wartości ENV lub treści wyjątku.

Priorytetowe przypadki:

| Przypadek | Zachowanie użytkowe |
|---|---|
| Zakres poza lokalną podsiecią | Pokazać wybrany i lokalny zakres; wskazać dopasowanie zakresu albo tryb odczytu infrastruktury, bez obietnicy pingowania zdalnej podsieci |
| Brak/zmiana interfejsu lub kilka adresów | Poprosić o ponowny odczyt i jednoznaczny wybór; nie zgadywać źródła |
| Niepoprawny adres, prefiks, profil, limit | Wskazać właściwe pole, wymagany format i przykładową wartość dokumentacyjną |
| Brak ENV lub known_hosts | Wskazać wymagane przygotowanie przed startem i konieczność uruchomienia procesu z właściwym ENV; bez ujawniania wartości |
| Wygasły podgląd, zmieniona konfiguracja/sieć | Zaprosić do ponownego sprawdzenia konfiguracji; start zablokowany |
| Zajęty port/projekt lub aktywne zadanie | Wyjaśnić, co jest zajęte i jak wrócić do własnej instancji; nie zatrzymywać cudzego procesu |
| Timeout/odmowa/nieobsługiwana tabela SNMP/SSH | Oddzielne komunikaty; timeout nie oznacza błędnego hasła, brak odczytu nie oznacza pustej sieci |
| Wynik częściowy lub brak odpowiedzi ICMP | Pokazać pokrycie planu i ograniczenia; brak odpowiedzi nie oznacza nieistnienia urządzenia |
| Wpis ARP dla własnego IP | Wyjaśnić brak niezależnej weryfikacji MAC; sam wpis nie jest dowodem konfliktu IP |

Dla `LOCAL_INTERFACE_NOT_UNIQUE` bezpieczna warstwa walidacji UI rozróżnia przyczyny na podstawie aktualnych lokalnych danych. Przed startem obowiązuje ponowna walidacja serwera/kontrolera. Nie poprawiamy błędu wyłącznie przez stały tekst, który może opisywać inną przyczynę.

Ikony „i” korzystają z jednego prostego komponentu Dash i lokalnego CSS; krótka lokalna obsługa kliknięcia/Escape tylko gdy potrzebna. Nie dodajemy biblioteki tooltipów. Wymagane są hover, fokus, klik/dotyk, Enter/Spacja, Escape, dostępna nazwa i widoczny fokus. Nie polegamy wyłącznie na atrybucie title. Pomoc przy zablokowanym przycisku jest dostępna osobno i wyjaśnia blokadę. Podpowiedzi są krótkie, nie zastępują etykiet i błędów oraz nie wykonują zapytań sieciowych. Przykładowe treści zawiera [plan główny §7.1.2](../PLAN_STARTOWY.md#712-ikony-i-i-krótkie-podpowiedzi-przy-ustawieniach).

## 5. Mapa i wynik

- „Ten komputer” dla lokalnego węzła; segment jako „Sieć … — VLAN nieustalony”, dopóki brak dowodu VLAN ID. Brama: adres i „Brama domyślna — według ustawień komputera”.
- Zmiana etykiet i układu dotyczy projekcji UI, nie tożsamości, zapisanych relacji i reguł korelacji. Nie rysujemy kabli host–router z ARP/ping. W grafie zarządzalnym pokazujemy istniejące LLDP/przypisania/kandydatów i rzeczywiste porty.
- Legenda odróżnia wspólny segment, potwierdzone sąsiedztwo i kandydaturę; nie opiera się wyłącznie na kolorze. Uplinki i konflikty pozostają widoczne. Cykle/redundancja nie są ukrywane przez wymuszenie drzewa.
- Wczytanie wyniku daje widoczne węzły w aktualnym oknie; nie wymaga odkrycia przycisku „Dopasuj”, aby zobaczyć pierwszy graf. Poll statusu nie resetuje późniejszego przesunięcia ani zoomu użytkownika.
- „Zakończono zaplanowane odczyty” nie staje się gwarancją znalezienia wszystkich hostów. Widoczne są data, źródło, częściowość, liczba odpowiedzi i cache. Widok starego wyniku podczas skanu jest oznaczony.
- IP/MAC/port/VLAN, wyszukiwanie, filtry, historia i eksporty zachowują działanie. Dane JSON/CSV zachowują pełny wybrany wynik; obrazy odzwierciedlają aktualny widok. Nie zmieniamy formatu eksportu pod pretekstem tłumaczenia etykiet.

## 6. Pakiety prac i kryteria przejścia

| ID | Prace | Miejsca zmiany — propozycja | Wynik i kryterium |
|---|---|---|---|
| B0 | Zachowanie bazy, sprawdzenie środowiska i scenariuszy | git status, istniejące venv, tests/critical; kopie syntetyczne | Lista zastanych zmian, działający punkt startowy, prywatne dane i stare ZIP-y nietknięte |
| B1 | Katalog tekstów, etykiety i walidacja kontekstowa | ui/panel.py, mały ui/messages.py, istniejące błędy/kontroler na granicy UI | Niepasujący zakres, brak dostępu i zajęte zasoby dają prawidłową przyczynę i następny krok; kody CLI zachowane |
| B2 | Układ, wybór trybu, szkic i formularze | ui/panel.py, mały ui/forms.py lub równoważny moduł; ui/data.py/config.py tylko niezbędne granice | Lokalny/zarządzający/łączony projekt przechodzi formularze→podgląd bez JSON; niewybrane źródła nie startują; istniejące ustawienia nie giną |
| B3 | Ikony „i” i lokalna pomoc | wspólny komponent w ui, assets/panel.css; lokalny JS tylko jeśli konieczny | Hover/fokus/klik/Escape i obsługa klawiaturą działają; pomoc offline i przy niedostępnym starcie |
| B4 | Czytelna mapa, szczegóły i statusy | ui/graph.py, ui/panel.py, CSS | Ten komputer, segment i brama są rozpoznawalne; pierwszy graf mieści się w oknie; brak nowych relacji fizycznych |
| B5 | Mała regresja i odbiór w przeglądarce | istniejące tests/critical, syntetyczne snapshoty, prywatne receipt | Krytyczne granice i ręczne scenariusze z §7 przechodzą; problemy mają poprawkę albo jawny status |
| B6 | Nowy kandydat, instrukcja i przekazanie | wersja, istniejące packaging/standalone, dokumentacja | Nowy ZIP macOS i poprawiony zestaw budowania Windows mają poprawną wersję, lokalne zasoby, README i sumy; brak nadpisania rc2 |

Kolejność: **B0 → B1 → B2 → B3 → B4 → B5 → B6**. To pakiety w ramach jednego zatwierdzanego Etapu 5B, nie osobna prośba o zgodę na każdy plik. Zwykłe poprawki po odbiorze pozostają w zakresie tego etapu. Nowy protokół, magazyn sekretów, zmiana danych lub reguł korelacji uruchamia osobną decyzję.

Szacunek po inspekcji kodu, do weryfikacji w B0: **5–7 dni pracy** na 5B, w tym formularze ok. 2 dni, komunikaty/tooltipy ok. 1–1,5 dnia, mapa ok. 0,5–1 dnia i regresja/pakowanie/instrukcje ok. 1–1,5 dnia. To nie termin kalendarzowy ani obietnica odbioru Windows; najistotniejsze ryzyko to stan rozbudowanego callbacku oraz zgodność projektów/trybów. Nie rozszerzamy tego etapu do wielomiesięcznej przebudowy.

## 7. Minimalna weryfikacja i odbiór

Nie dodajemy CI ani wielkiej nowej test suite. Wykorzystujemy dotychczasowe fakes, fixture'y, prywatne SQLite i blokadę ruchu; uzupełniamy tylko krytyczne grupy:

1. Formularze/tryby: zachowanie konfiguracji lokalnej, zarządzającej i łączonej; izolacja szkiców; dopuszczone seedy/profile; brak startu nieaktywnego źródła.
2. Podgląd/start i sekrety: zmiana trybu/ustawień unieważnia zgodę; brak ruchu na hover, zmianę projektu i walidację; żadnych wartości ENV w odpowiedziach/DOM/błędach.
3. Komunikaty: różne przyczyny błędu zakresu i bezpieczny fallback, bez fałszywego wniosku o haśle lub nieistnieniu hosta.
4. Graf: przyjazne etykiety bez mutacji grafu źródłowego, tożsamości i pełnego eksportu; zachowane kandydatury i porty.

Pełny istniejący zestaw krytyczny po zmianach plus `pip check` i `git diff --check`. Nie powtarzamy szerokich testów bez nowych zmian lub problemu. Żaden test nie odpytuje urządzeń. Zmiana layoutu/tooltipów weryfikowana głównie ręcznie w rzeczywistej przeglądarce.

Scenariusze odbioru ręcznego:

| ID | Scenariusz | Warunek zaliczenia |
|---|---|---|
| U1 | Nowy użytkownik i lokalna sieć, dane syntetyczne/atrapa | Projekt → połączenie → zakres → podgląd → start na fake → wynik, bez JSON i technicznych kodów |
| U2 | Błędny zakres i zmiana połączenia | Czytelny opis i wskazanie pola; brak sond; wymagany nowy podgląd |
| U3 | Routery/switche i profil ENV, kontrolowana konfiguracja | Lista/profil/zakres poprawne, podstawowy ICMP wyłączony w trybie samych urządzeń; brak wartości sekretów |
| U4 | Projekt łączony i przełączanie trybów/projektów | Oba istniejące źródła zachowane, szkice odseparowane, aktywny plan zgodny z podglądem; brak startu po zmianie |
| U5 | Pomoc „i”, desktop i wąski panel | Myszą, Tab/Enter/Spacja/Escape i kliknięciem można otworzyć/przeczytać/zamknąć pomoc; poprawne położenie i fokus |
| U6 | Demo i zarządzalny snapshot | Widoczne węzły, rozpoznawalna brama/segment/laptop, szczegóły, wyszukiwanie/VLAN; układ nie sugeruje nowych kabli |
| U7 | Anulowanie i powtarzanie, fake kolektora | Bieżąca operacja i przyszłe starty rozdzielone, sprzątanie i odświeżanie zgodne z kontrolerem |
| U8 | Offline i eksport | Brak kolektorów i CDN, zapis/odczyt JSON/CSV, pobranie i oględziny PNG/SVG; niedostępny download w narzędziu oznacza niewykonany odbiór, nie automatyczne OK |
| U9 | Rzeczywisty nowy ZIP macOS | Wersja/runtime/verify/receipt, start na wolnym porcie, poprawny URL, zajęty port i Ctrl+C; dane poza programem; zgodne instrukcje |
| U10 | Windows x64 | Natywne budowanie z poprawką socketpair, osobno Windows 10/11; brak stanowiska oznacza otwarty warunek, nie zgodność domyślną |

Przed odłączeniem Internetu i użyciem cudzych projektów/operatora uzgadniamy warunki próby. Nowy skan LAN lub SNMP/SSH przez agenta wymaga odrębnego polecenia i zakresu; zatwierdzenie planu 5B nie odnawia wcześniejszych jednorazowych skanów.

## 8. Pakowanie i dokumenty

Proponowane wydanie robocze: 0.5.0rc3. Aktualizujemy wersję aplikacji i metadanych razem; stare ZIP-y, sumy oraz dane pozostają nienaruszone. Nowy katalog dist z datą wykonania, bez nadpisywania poprzednich prób. Build korzysta z obecnych lokalnych locków i materiałów; przed B6 sprawdzić ich dostępność, gdy tymczasowe środowisko poprzedniej próby już nie istnieje.

Trzeba usunąć z generatorów nowe zależności od sztywnego tekstu „0.5.0rc2”, starej rewizji Git i historycznej poprawki r1 przy tworzeniu przyszłego zestawu. Użyć bieżącej wersji i jawnego opisu źródła; zachować osobny, historyczny hotfix rc2 bez przepisywania jego hashy/bazy. Nie aktualizować przy tej okazji bibliotek. Jeżeli dojdzie lokalny JS tooltipów, jawnie zebrać go zarówno w pakiecie Python, jak i standalone oraz sprawdzić URL/offline.

Do przekazania: poradnik uruchomienia i obsługi aktualnego UI, raport 5B, karta z U1–U10 i osobnymi statusami platform, screenshoty syntetyczne, lista zmienionych plików, ZIP/sumy oraz znane ograniczenia. Zastąpione elementy tylko do old z wpisem w rejestrze; bez sprzątania niezwiązanych materiałów. Brak commit/push/tag/publikacji bez osobnego polecenia.

Odbiór panelu 5B i otwarte warunki 5A/Etapu 5 są raportowane oddzielnie. Działający Mac nie zamyka Windows, rzeczywistego SNMP/SSH, L01 ani czystych OS bez Pythona.

## 9. Kolejne prace po 5B

### 5C — rzeczywisty odbiór wielu VLAN-ów

Najpierw ustalić dostępne modele/systemy, adresy zarządzania, protokół tylko do odczytu, dwa VLAN-y i znane podłączenia testowych hostów. Nie zbierać haseł na czacie. Przygotować odrębny plan próby i zgodę na wskazane urządzenia.

Odczytać istniejącymi kolektorami ARP/FDB/VLAN/IF-MIB/LLDP. Sprawdzić konteksty/VRF, uplink i brakujące tabele. Wynik: co potwierdzono na sprzęcie, czego nie udostępnia agent i jaka jest konkretna luka w kodzie. Samo konto administratora WWW nie oznacza obsługi SNMP/SSH. Brak sprzętu nie blokuje ukończenia 5B, ale blokuje deklarację sprzętowego odbioru rozszerzonego mapowania.

### 5D — uzupełnienia L3 i opcjonalne skanowanie sieci routowanych

Po wynikach 5C przygotować osobny plan/ADR dla adresów/prefiksów interfejsów L3/SVI, powiązań VLAN–podsieć oraz potrzebnych kontekstów producenta. Osobno określić, czy i jak aktywnie sondować zdalne podsieci: jawne zakresy, źródło/trasa, budżet całego zadania, anulowanie, brak lokalnego MAC hosta za routerem i izolacja VRF.

Te funkcje nie są przemycane jako „zmiana nazwy przycisku”. Znaleziona trasa, VLAN lub adres LLDP nie stanowi zgody na skanowanie kolejnej sieci. Termin i zakres 5D ustalamy dopiero po konkretnej specyfikacji, bez obietnicy pełnej automatyki z samych obecnych tabel.

28 listopada 2026 r., na prośbę użytkownika o dopisanie obsługi zdalnej sieci przez Tailscale do OPNsense, zapisano [plan 5D.1 — odkrywanie przez VPN](ETAP_5D_1_ODKRYWANIE_PRZEZ_VPN.md) i [propozycję ADR-010](../decisions/ADR-010-odkrywanie-sieci-routowanych-przez-vpn.md). Plan obejmuje jawny zdalny CIDR niezależny od maski /32 tunelu, kontrolę trasy/źródła, ograniczone ICMP, mapę logiczną bez zdalnych MAC z lokalnego ARP oraz odbiór na atrapach i osobną próbę operatorską. Dopisanie wymagania nie zatwierdza wdrożenia ani zmiany kolejności 5C/5D. Uzupełnienia SVI/VLAN nadal zależą od wyników 5C; bieżące ograniczenia 0.5.0rc3 pozostają w mocy.

## 10. Zatwierdzenie i następny krok

Propozycja do zatwierdzenia: implementacja B0–B6 w granicach tego dokumentu, z wersją roboczą 0.5.0rc3 i odbiorem offline na macOS; Windows raportowany według rzeczywistego dostępu do stanowiska. Bez nowych skanów, bez 5C/5D, bez zmian źródłowych formatów i sekretów.

Po zatwierdzeniu rozpoczynamy B0/B1 i kontynuujemy samodzielnie przez zwykłe zadania implementacyjne 5B. Na koniec przedstawiamy działającą paczkę, wyniki i otwarte warunki do odbioru. Obecny dokument jest konkretnym planem do review, nie raportem ukończenia funkcji.

## 11. Wynik wdrożenia — 8 listopada 2026 r.

B0–B6 zrealizowano w dostępnym zakresie. [Raport](../etap-5b/RAPORT_ETAP_5B.md) i [karta](../etap-5b/KARTA_ODBIORU_ETAP_5B.md) są źródłem wyniku; opis propozycji powyżej zachowuje kryteria, nie dowodzi ich automatycznego zaliczenia. [Poradnik obsługi](ETAP_5B_URUCHOMIENIE_I_OBSLUGA.md) odpowiada rc3. Windows, obrazy PNG/SVG, pełny offline/cache, wąski ekran/dotyk i sprzętowe odczyty pozostają oznaczone osobno.
