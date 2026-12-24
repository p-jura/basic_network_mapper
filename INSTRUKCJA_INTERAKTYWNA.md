# INSTRUKCJA INTERAKTYWNA — Mapper 0.5.0rc3

**Mapa Twojej Sieci · Odkrywanie, sprawdzanie i przegląd wyników**

Wersja: 0.5.0rc3  
Autor: Paweł Juroszek · FL Development  
Zaktualizowano: 8 listopada 2026 r.

---

## Spis Treści

1. [Główny ekran panelu](#główny-ekran-panelu) — struktura interfejsu
2. [Uruchomienie](#uruchomienie) — instrukcja startowa
3. [Scenariusz 1: Demo Offline](#scenariusz-1-demo-offline) — bezpieczna próba bez skanowania
4. [Scenariusz 2: Sieć tego komputera](#scenariusz-2-sieć-tego-komputera) — odkrywanie lokalnej sieci
5. [Scenariusz 3: Routery i Switche](#scenariusz-3-routery-i-switche) — SNMP/SSH i urządzenia zarządzane
6. [Mapa i eksport](#mapa-i-eksport) — przeglądanie i pobieranie wyników
7. [Błędy i komunikaty](#błędy-i-komunikaty) — rozwiązywanie problemów

---

## Główny ekran panelu

### Diagram struktury

Gdy uruchomisz aplikację, otwiera się panel internetowy o następującej strukturze:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  FL / MAPPER · 0.5.0rc3                     Mapa Twojej Sieci               │
│  TRYB LOKALNY · start ręczny          Odkrywaj, sprawdzaj i przeglądaj wyniki│
├──────────────────────────────────────┬───────────────────────────────────────┤
│                                      │                                       │
│  LEWA STRONA (Formularz)             │   ŚRODEK (Mapa)                       │
│  ═════════════════════════════════   │   ═══════════════════════════════════ │
│                                      │                                       │
│  1. PROJEKT                          │   6. MAPA I ZAPISANE WYNIKI           │
│  ├─ Wybierz projekt                  │   ├─ Snapshoty                        │
│  ├─ Nazwa nowego                     │   ├─ Zakres: [ 192.0.2.0/24    ]    │
│  ├─ [Utwórz projekt]                 │   ├─ Szukaj: [ IP/MAC/nazwa   ]     │
│  ├─ [Demo offline]                   │   ├─ VLAN: [ ▼ ]                     │
│  └─ [Importuj JSON]                  │   │                                   │
│                                      │   │  ╱╲───────╱╲                     │
│  2. CO CHCESZ ODKRYĆ?                │   │ ╱  ╲ Ten  ╱  ╲                   │
│  └─ Sposób: [ ▼ ]                    │   │╱    ╲komputer╱    ╲             │
│     • Sieć tego komputera            │   │ ╱─────────────────╲              │
│     • Routery i switche              │   │╱ Segment sieci    ╲             │
│     • Oba źródła                     │   │╲  VLAN 1 (?)       ╱           │
│                                      │   │ ╲───────────────╱              │
│  3. POŁĄCZENIE I ZAKRES              │   │  │                              │
│  ├─ [Pokaż dostępne połączenia]      │   │  ├─ Brama domyślna              │
│  ├─ Połączenie: [ ▼ ]                │   │  │  192.0.2.1                   │
│  └─ Zakres IPv4: [ 192.0.2.0/24 ]   │   │  │                              │
│                                      │   │  └─ Host 192.0.2.50             │
│  4. LIMITY                           │   │     (MAC: ?? / nazwa: ??)       │
│  ├─ Tempo (IP/s): [ 5 ]              │   │                                   │
│  ├─ Równocześnie: [ 4 ]              │   ├─ [Dopasuj i ułóż]                │
│  ├─ Budżet (s): [ 240 ]              │   ├─ [PNG] [SVG] [Eksportuj]        │
│  └─ Powtarzanie: [ ☐ ]              │   │                                   │
│                                      │   └─ Historia i ograniczenia         │
│  5. SPRAWDŹ I ROZPOCZNIJ             │                                       │
│  ├─ [Sprawdź bez skanowania]         │  PRAWA STRONA (Szczegóły)            │
│  ├─ Podgląd: (oczekiwanie)          │  ═══════════════════════════════════ │
│  ├─ [Rozpocznij odkrywanie] [OFF]    │                                       │
│  ├─ [Przerwij] [Wyłącz powtarzanie]  │  Szczegóły                          │
│  └─ Status: (gotowy)                 │  ─────────────────────────────       │
│                                      │                                       │
│  Wiadomość: Wybierz projekt i sposób │  Otwórz mapę i wybierz węzeł        │
│            odkrywania, następnie     │  lub linię połączenia.               │
│            sprawdź konfigurację.     │                                       │
│                                      │                                       │
└──────────────────────────────────────┴───────────────────────────────────────┘

DOLNA STRONA (Eksporty)
════════════════════════════════════════════════════════════════════════════════
Pawel Juroszek · FL Development / Dane lokalne · wyłącznie odczyt urządzeń
```

### Obszary panelu — szczegółowy opis

#### **Górny nagłówek**
- **Logo i wersja**: „FL / MAPPER · 0.5.0rc3" — potwierdza uruchomioną wersję
- **Tytuł**: „Mapa Twojej Sieci"
- **Hasło**: „Odkrywaj, sprawdzaj i przeglądaj wyniki" — opis celu
- **Znacznik stanu**: 
  - `OFFLINE — odczyty urządzeń zablokowane` — gdy uruchomisz z `--offline`
  - `TRYB LOKALNY · start ręczny` — normalny tryb, bez automatycznego skanowania

#### **Lewa strona — Formularz konfiguracji**

Tutaj wybierasz projekt, sposób odkrywania, połączenie i urządzenia. Pola są zorganizowane w pięć etapów (sekcje numerowane 1–5) plus sekcje zaawansowane.

**1. Projekt**
- **Pole**: Rozwijane menu z istniejącymi projektami
- **Co to**: Projekt to zbiór danych i raportu dla jednej sieci
- **Akcje**:
  - Wybierz istniejący projekt z listy
  - Wpisz nową nazwę (maks. 128 znaków) w polu obok
  - Kliknij `[Utwórz projekt]`, aby stworzyć nową bazę
  - Kliknij `[Demo offline]`, aby załadować syntetyczne dane testowe
  - Kliknij `[Importuj JSON]`, aby wczytać uprzednio wyeksportowany snapshot

**2. Co chcesz odkryć?**
- Trzy sposoby odkrywania, z których wybierasz jeden:
  - **Sieć tego komputera** — skaner ICMP i ARP na lokalnym interfejsie (najprostszy)
  - **Routery i switche** — dostęp do urządzeń przez SNMP v2c/v3 lub SSH (wymaga dostępu zarządzającego)
  - **Sieć komputera oraz urządzenia** — oba źródła jednocześnie (łączony skaner)

Każdy wybór zmienia dostępne pola w sekcji poniżej.

**3. Połączenie i zakres** (dla "Sieć tego komputera" i "Oba źródła")
- **[Pokaż dostępne połączenia]** — przycisk odkrywa aktywne interfejsy sieciowe
  - Po kliknięciu pojawi się lista dostępnych połączeń WiFi/Ethernet
  - Każde połączenie pokazuje: nazwę systemową (np. en0, eth0), adres IP, maskę i status
  - Wyberz właściwe połączenie dla sieci, którą chcesz zbadać
  
- **Połączenie sieciowe*** — rozwijane menu, w którym pojawią się interfejsy
  - Format: `en0 — 192.0.2.10/24` (nazwa · adres/maska)
  - WiFi/Ethernet są rozróżniane przez system, ale sama nazwa (np. en0) nie gwarantuje typu

- **Zakres IPv4*** — pole tekstowe do wpisania zakresu sieciowego
  - Format: `192.0.2.0/24` (adres sieci / maska w bitach, np. /24, /25)
  - Propozycja pojawia się automatycznie z wybranego interfejsu
  - **Zasada**: Zakres MUSI należeć do lokalnej podsieci tego połączenia
  - Przykład: Jeśli interfejs ma IP 192.0.2.10/24, zakres to 192.0.2.0/24
  - Jeśli wpisujesz 192.0.3.0/24 (inną podsieć), pojawi się błąd **„Zakres nie należy do lokalnej sieci"**

- **Informacja o interfejsie** — pod polem maski pojawia się opis
  - „Brama domyślna: 192.0.2.1 · Liczba adresów: 254"

**3. Urządzenia i dostęp** (dla "Routery i switche" i "Oba źródła")

Pola w tej sekcji pozwalają dodać routery, switche i profile dostępu:

- **Urządzenia startowe** — lista już dodanych urządzeń (routerow/switchy)
  - Każde urządzenie pokazuje: IP, profil, port
  - Możesz je edytować lub usunąć z listy

- **Nowe urządzenie lub wybór do edycji** — rozwijane menu
  - Wybierz urządzenie z listy, aby je edytować
  - Pusta opcja = dodawanie nowego

- **Adres IPv4 zarządzania*** — pole tekstowe
  - Wpisz adres IP interfejsu zarządzającego routera/switcha
  - Przykład: `192.0.2.5` (to jest adres web/SSH/SNMP, a nie port)

- **Profil dostępu*** — rozwijane menu
  - Profil to zapamiętana konfiguracja dostępu (SNMPv2c, SNMPv3 lub SSH)
  - Najpierw musisz dodać profil w sekcji „Profile dostępu — dodaj lub edytuj"

- **Port usługi** — pole numeryczne, domyślnie 161 (SNMP)
  - Zmień na 22, jeśli używasz SSH
  - To nie jest numer portu fizycznego na switchu, ale port usługi na urządzeniu

- **Szczegóły Cytoscape**: Sekcja zaawansowana z polami SNMP contextName (dla wielkich sieci/VRF)

- **[Dodaj urządzenie]** — dodaje nowe urządzenie do listy
- **[Zapisz edycję urządzenia]** — zatwierdza zmianę wybranego urządzenia
- **[Usuń z listy]** — usuwa urządzenie z edycji (nie z bazy)
- **[Porzuć edycję urządzenia]** — anuluje bieżące edytowanie

---

#### **Sekcja Profile dostępu — dodaj lub edytuj**

Profil to szablon dostępu do urządzeń. Zawiera dane dostępu (hasła, nazwy użytkownika), ale **sekrety przechowujesz poza panelem w zmiennych środowiskowych (ENV)**.

Aby dodać profil:
1. Rozwiń sekcję **„Profile dostępu — dodaj lub edytuj"** (kliknij trójkąt)
2. Wypełnij pola zgodnie z wybranym protokołem

**Poля dla SNMPv2c:**
- **Nazwa profilu*** — np. `Switch biuro` (rozpoznawalna dla Ciebie)
- **Protokół*** — wybierz `SNMPv2c — dostęp RO, bez szyfrowania`
- **Nazwa ENV community*** — np. `MAPPER_SNMP_COMMUNITY`
  - To jest NAME zmiennej, nie wartość
  - Rzeczywiste community wpisujesz w terminalu PRZED uruchomieniem aplikacji: `export MAPPER_SNMP_COMMUNITY="public"`

**Pola dla SNMPv3:**
- **Nazwa profilu*** — np. `Cisco Router Auth`
- **Protokół*** — wybierz `SNMPv3 — uwierzytelnianie i szyfrowanie`
- **Nazwa ENV użytkownika*** — np. `MAPPER_SNMP_USER` → wartość: `admin`
- **Nazwa ENV klucza uwierzytelniania*** — np. `MAPPER_SNMP_AUTH` → wartość: `hasło_auth_min_8_znaków`
- **Nazwa ENV klucza szyfrowania*** — np. `MAPPER_SNMP_PRIV` → wartość: `hasło_priv_min_8_znaków`
- **Algorytm uwierzytelniania** — SHA-256 (domyślnie) lub SHA-1 dla starszych urządzeń
- Szyfrowanie: AES-128 (automatyczne)

**Pola dla SSH (Cisco IOS):**
- **Nazwa profilu*** — np. `Cisco CLI`
- **Protokół*** — wybierz `SSH — Cisco IOS`
- **Nazwa ENV hasła — opcjonalnie** — np. `MAPPER_SSH_PASSWORD`
  - Puste pole = uwierzytelnianie przez klucz lub agenta SSH
  - Jeśli wpisujesz nazwę, aplikacja użyje tej zmiennej ENV
- **Plik zweryfikowanych kluczy known_hosts*** — pełna ścieżka, np. `/Users/paweł/.ssh/known_hosts`
  - Aplikacja weryfikuje klucz hosta urządzenia za każdym razem
  - Bez tego pliku SSH nie uruchomi się

Przyciski:
- **[Zapisz profil]** — dodaje/aktualizuje profil
- **[Usuń profil]** — usuwa profil (jeśli nie jest używany przez urządzenie)
- **[Porzuć edycję profilu]** — anuluje edytowanie

---

#### **Dozwolone zakresy zarządzania***

Duże pole tekstowe (TextArea):
- Tutaj wpisujesz **prefiksy IP, do których adapterów (urtządzeń zarządzających) aplikacja może się łączyć**
- Format: **jeden prefiks na wiersz**, np:
  ```
  192.0.2.0/24
  10.0.0.0/8
  172.16.0.0/12
  ```
- **Znaczenie**: To ograniczenie bezpieczeństwa — aplikacja nie będzie wysyłać zapytań do urządzeń poza tymi zakresami
- Jeśli dodasz urządzenie o IP spoza zakresów, pojawi się błąd „Urządzenie znajduje się poza dozwolonym zakresem"

---

#### **Odczyt kolejnych urządzeń przez LLDP**

Pole wyboru (CheckBox):
- **Odkrywaj sąsiadów w dozwolonym zakresie** — zaznacz, aby aplikacja czytała LLDP (Link Layer Discovery Protocol)
- Gdy włączysz, pojawi się nowe pole: **Profil dla sąsiadów LLDP**
- Aplikacja automatycznie odczyta tabele LLDP i spróbuje zalogować się do sąsiadujących urządzeń
- **Wymóg**: Wszyscy sąsiedzi muszą być w dozwolonych zakresach, inaczej zostaną pominięci

---

#### **4. Limity i powtarzanie**

- **Nowe cele ICMP na sekundę** — ile hostów na sekundę kliknąć (domyślnie 5)
  - Niższa wartość = wolniejsze skanowanie, ale mniej obciążenia sieci
  - Wyższa = szybciej, ale więcej ruchu (uważaj w sieciach produkcyjnych)

- **Równoczesne cele ICMP** — ile pingów równocześnie (domyślnie 4)
  - Liczba jednoczesnych procesów ping
  - Typowa wartość 4–8; wyżej może obciążyć system

- **Budżet lokalnego skanu (sekundy)** — maksymalny czas skanowania (domyślnie 240 s = 4 min)
  - Jeśli przekroczysz czas, skanowanie się przerwanie
  - Wynik będzie częściowy

- **Kolejne uruchomienia** — pole wyboru
  - Zaznacz, aby skanowanie powtarzało się automatycznie po każdym zakończeniu
  - Gdy zaznaczysz, pojawi się pole: **Interwał od zakończenia (minuty)** — czekaj 15 minut między kolejnymi skanami

**Uwaga**: Limity ICMP dotyczą tylko lokalnego skanu. Liczba urządzeń SNMP/SSH jest niezależna.

---

#### **5. Zaawansowane — źródłowa konfiguracja JSON**

Rozwijana sekcja dla zaawansowanych użytkowników:
- Tutaj możesz edytować konfigurację jako JSON bezpośrednio
- Zmiany w JSON odświeżają odpowiednie pola w formularzu (i na odwrót)
- Pola:
  - **Urządzenia** — lista w formacie JSON
  - **Profile** — słownik profili (bez wartości sekretów, tylko nazwy ENV)
  - **Dozwolone zakresy** — lista prefiksów
  - **Wszystkie limity** — słownik limitów ICMP i czasów

**Nie dotyka tego, chyba że wiesz co robisz.**

---

#### **5. Sprawdź i rozpocznij**

- **[Sprawdź konfigurację — bez skanowania]** — WAŻNY przycisk
  - Kliknij przed startem skanowania
  - Aplikacja sprawdzi, czy wszystkie wymagane pola są wypełnione
  - Sprawdzi dostęp do zmiennych ENV (sekrety)
  - Pokaże podgląd konfiguracji (czemu będzie skana)
  - **Nie wysyła żadnych sond** — to tylko test formularza

- **Podgląd** — tekstowe podsumowanie
  - Pokazuje: interfejs, bramę, zakres, liczbę celów, budżet, użyte profile, dostępne zmienne ENV
  - Jeśli pojawią się błędy, są wypisane tutaj
  - Podgląd jest ważny przez **120 sekund** — potem musisz go odświeżyć

- **[Rozpocznij odkrywanie]** — przycisk start
  - Aktywny tylko po pomyślnym podglądzie
  - Kliknięcie uruchamia rzeczywiste skanowanie
  - Będzie wysyłać sondy ICMP/SNMP/SSH do sieci

- **Status** — pole tekstowe
  - Pokazuje postęp: ile hostów odpowiedziało, ile nie, błędy
  - Aktualizuje się co sekundę

- **[Przerwij bieżące odkrywanie]** — anuluje trwające skanowanie
  - Wynik będzie частичny (niekompletny), ale zapisany

- **[Wyłącz kolejne uruchomienia]** — wyłącza powtarzanie
  - Nie zatrzymuje trwającego cyklu, tylko przyszłe

---

#### **Centrum — Mapa i wyniki**

Po uruchomieniu skanowania lub załadowaniu istniejącego wyniku tutaj pojawi się interaktywna mapa:

```
        Węzły (obiekty na mapie):
        ════════════════════════════════════════════════════════════════
        
        🖥️  Komputer (Ten komputer) — Twój laptop/PC
            • Interfejs sieciowy
            • Adres IP lokalny
            • Symbol: prostokąt z kontrastowym kolorem
        
        ━━━  Segment sieci
             • Wspólna lokalna sieć (VLAN)
             • Format: „Sieć 192.0.2.0/24 — VLAN 1" albo „Sieć — VLAN nieustalony"
             • Symbol: owalny węzeł, większy niż hosty
        
        ◆  Brama domyślna (kandidat)
            • Router, do którego wysyłane są pakiety spoza sieci lokalnej
            • Przykład: 192.0.2.1
            • Symbol: diament lub zaokrąglony prostokąt
            • Przerywana linia = nie potwierdzony fizycznie
        
        ◉  Host/urządzenie
            • Każdy host, router czy switch wykryty przez skanowanie
            • Przykład: 192.0.2.50 (komputer), 192.0.2.5 (switch)
            • Symbol: koło
            • Kolory: różne w zależności od typu (switch/router/host)
        
        Linie połączeń (relacje):
        ════════════════════════════════════════════════════════════════
        
        ━━━━━━━ Stała linia = potwierdzony dowód (ARP, lokalny interfejs)
        
        ┄ ┄ ┄ ┄ Przerywana linia = relacja logiczna lub kandydat
        
        (niebieska) LLDP = odkryta przez Link Layer Discovery Protocol
        
        (zielona) Z dowodów = wynika z ARP/FDB/konfiguracji
        
        (Etykieta na linii) = port switcha, VLAN ID, typ relacji
```

**Interakcje na mapie:**
- **Kliknięcie węzła** — otwiera szczegóły po prawej stronie
- **Przeciągnięcie węzła** — przesunięcie
- **Przeciągnięcie tła** — przesun całą mapę
- **Kółko myszy / gest dotyk** — zoom in/out
- **[Dopasuj i ułóż]** — przywraca domyślny układ i zoom

---

#### **Filtry nad mapą**

- **Snapshoty** — rozwijane menu
  - Pokazuje dostępne zapisane wyniki
  - Wyberz „Najnowszy wynik" lub datę konkretnego skanu

- **Szukaj IP / MAC / nazwy** — pole tekstowe
  - Wpisz fragment, a mapa wyświetli tylko węzły pasujące do wyszukiwania
  - Np. wpisz `192.0.2` a zobaczysz tylko hosty z tej sieci

- **Filtr VLAN** — rozwijane menu
  - `Wszystkie VLAN-y` — pokazuj całą mapę
  - `VLAN nieustalony` — pokaż tylko węzły bez potwierdzenia VLAN ID
  - Konkretny VLAN, np. `VLAN 10` — pokaż tylko ten VLAN

- **[Pokaż hosty w dużym grafie]** — pole wyboru
  - Zaznacz, aby widać były również pojedyncze komputery (endpoint)
  - Bez zaznaczenia pokazywane są tylko urządzenia infrastruktury

- **[Wyczyść filtry]** — anuluje wyszukiwanie i filtry, przywracając pełną mapę

---

#### **Eksporty**

- **[PNG widoku]** — pobiera obraz PNG bieżącego widoku mapy
  - To, co widzisz, zostanie zapisane jako PNG
  - Zawiera filtry i zoom

- **[SVG widoku]** — pobiera wektorowy plik SVG
  - Lepszy do edycji i wydruku
  - Skalowalny bez utraty jakości

- **[Eksportuj]** — dostępne formaty pełnych danych:
  - **Topologia JSON** — pełny graf z wszystkimi dowodami
  - **Urządzenia CSV** — lista wszystkich hostów/routerów/switchy
  - **Relacje CSV** — wszystkie połączenia między węzłami
  - **Źródła JSON** — oryginalna konfiguracja (do odtworzenia skanowania)
  - **Obserwacje CSV** — każde pojedyncze zdarzenie/odczyt

- **[Zapisz prywatny eksport]** — zapisuje dane na dysku projektru (prywatnie)
  - Dane pozostają na Twoim komputerze w katalogu projektu
  - Nie wysyłane nigdzie

- **[Pobierz kopię]** — pobiera plik przez przeglądarkę
  - Format: JSON lub CSV zależy od wyboru wyżej

---

#### **Historia i ograniczenia**

Rozwijana sekcja pokazuje:
- Datę i czas ostatniego skanowania
- Stan kompletności wyniku (% hostów, brakujące odczyty)
- Ograniczenia: które tabele SNMP/SSH były niedostępne
- Upłynęły budżety, timeouty, przerwy w odbiorach

---

#### **Prawa strona — Szczegóły węzła**

Gdy wybierzesz węzeł lub linię na mapie, tutaj pojawią się pełne detale:

**Dla węzła (hosta/routera/switcha):**
```
Szczegóły
═════════════════════════════════════════════════

IP: 192.0.2.50
MAC: aa:bb:cc:dd:ee:ff
Nazwa hosta: laptop-pawel
Producent (OUI): Dell Incorporated
Rola: Endpoint (Host)
Świeżość: 2 minuty temu
Ostatni odczyt: ARP, Interfejs lokalny

VLAN: Nieustalony (?)
Port switcha: Nieustalony (?)

Dowody:
  • 2026-11-08 14:35 — ARP Reply (en0)
  • 2026-11-08 14:34 — ICMP Reply
```

**Dla linii (połączenia):**
```
Połączenie
═════════════════════════════════════════════════

Od: 192.0.2.50 (laptop-pawel)
Do: 192.0.2.1 (Gateway)
Typ: ARP nabycie

Port źródłowy (switch): Gi1/0/1 (Interface)
VLAN: 100

Dowody:
  • 2026-11-08 14:35 — ARP Reply
  • LLDP Port (switch)
```

---

## Uruchomienie

### Na MacBooku (ARM64)

1. **Rozpakuj program**
   - Pobierz `mapper-sieci-0.5.0rc3-macos-arm64-standalone.zip`
   - Rozpakuj cały ZIP do folderu, np. `~/Applications/Mapper`
   - Upewnij się, że rozpakowano **folder `_internal`** — to wewnętrzny Python

2. **Uruchom pierwszy raz — offline (bezpieczna próba)**
   ```bash
   cd ~/Applications/Mapper
   chmod +x ./Mapper
   ./Mapper panel --offline --port 8050
   ```
   - Otwiera się przeglądarka na `http://127.0.0.1:8050/`
   - Możesz klikać, ale skanowanie jest zablokowane
   - Polecenie to **bez skanowania sieci** — bezpieczne

3. **Normalny tryb — z możliwością skanowania**
   ```bash
   ./Mapper panel --port 8050
   ```
   - Panel otwiera się, ale **nie rozpoczyna skanowania automatycznie**
   - Sam decydujesz, kiedy kliknąć `[Sprawdź konfigurację]` i `[Rozpocznij odkrywanie]`

4. **Aby zatrzymać program**
   - Wciśnij **Ctrl+C** w oknie terminalu
   - Zamknięcie przeglądarki nie zatrzymuje programu

5. **Zmiana portu (jeśli 8050 jest zajęty)**
   ```bash
   ./Mapper panel --port 8051
   ```
   - Otwiera się `http://127.0.0.1:8051/`

6. **Gdzie są dane (projekty, snapshoty)?**
   ```bash
   ~/Library/Application Support/MapperSieci/projects/
   ```
   - To katalog gdzie aplikacja zapisuje wszystkie Twoje projekty
   - Możesz zmienić przez `--data-dir "/ścieżka"`

### Na Windows (zestaw budowania)

`mapper-sieci-0.5.0rc3-windows-x64-build-kit.zip` jest **zestawem do zbudowania**, nie gotowym `.exe`.

Wymaga stanowiska Windows 10 22H2 x64 lub Windows 11 x64 z zainstalowanym Python 3.13.

Instrukcja w zestawie (plik `BUILD_KIT.json` i `README`):
1. Rozpakuj kit
2. Uruchom `BUDUJ_WINDOWS.cmd`
3. Wynik: `dist/Mapper.exe`
4. Uruchom `Mapper.exe panel --offline` — taka sama komenda jak na Mac

---

## Scenariusz 1: Demo Offline

### Cel
Bezpieczna próba interfejsu bez dostępu do sieci ani rzeczywistych danych.

### Instrukcja krok po kroku

**Krok 1: Uruchom tryb demo**
```bash
./Mapper panel --offline
```

**Krok 2: Na panelu**
1. Poczekaj na załadowanie
2. Zignoruj komunikat „OFFLINE — odczyty urządzeń zablokowane"
3. Po lewej stronie będą zablokowane pola skanowania
4. Kliknij niebiesko przycisk **[Demo offline]**

```
┌────────────────────┐
│  1. PROJEKT        │
│  ┌────────────────┐│
│  │ Wybierz projekt││
│  └────────────────┘│
│  Nowa nazwa: [ ]   │
│  [Utwórz projekt] │
│ ⚫[Demo offline]  │  ← KLIKNIJ TUTAJ
│  [Importuj JSON]  │
│  [Odśwież listę]  │
└────────────────────┘
```

**Krok 3: Poczekaj na wczytanie**
- Po kilka sekund panel wczyta syntetyczne dane testowe
- Pojawi się komunikat: „Projekt demo załadowany"

**Krok 4: Otwórz zapisany wynik**
- Przewiń w dół do sekcji **6. Mapa i zapisane wyniki**
- Kliknij przycisk **[Pokaż zapisany wynik]**

```
┌────────────────────────────────────────┐
│ 6. MAPA I ZAPISANE WYNIKI              │
│                                        │
│ Snapshoty: [ ▼ Najnowszy wynik ]       │
│ [Pokaż zapisany wynik]  ← KLIKNIJ      │
│ Szukaj: [ IP/MAC/nazwa ]               │
│ VLAN: [ ▼ Wszystkie ]                  │
│ [ ☐ Pokaż hosty ] [Wyczyść filtry]    │
└────────────────────────────────────────┘
```

**Krok 5: Przeglądaj mapę**
- Na środku pojawi się mapa z trzema węzłami:
  - 🖥️ **Ten komputer** (laptop)
  - ━━ **Segment sieci** (lokalny VLAN)
  - ◆ **Brama domyślna** (router)

Diagram:
```
        ┌──────────────────────────────────┐
        │      Ten komputer (192.0.2.10)   │
        │          (laptop-pawel)          │
        └────────────┬─────────────────────┘
                     │ ARP
        ┌────────────┴──────────────────┐
        │  Segment sieci 192.0.2.0/24   │
        │      VLAN 1 (?)               │
        └────────────┬──────────────────┘
                     │ Domyślna brama
        ┌────────────┴──────────────────┐
        │  192.0.2.1 (router-asus)      │
        │  Brama domyślna              │
        └───────────────────────────────┘
```

**Krok 6: Klikanij węzeł, aby zobaczyć szczegóły**
- Każdy węzeł to inny „obiekt":
  1. Kliknij **„Ten komputer"** → po prawej pojawią się detale:
     ```
     Szczegóły
     ═════════════════════════════════════
     IP: 192.0.2.10
     MAC: aa:bb:cc:dd:ee:ff
     Nazwa: laptop-pawel
     Rola: Lokalne źródło
     ```

  2. Kliknij **„Segment sieci"** → pokaże informacje o wspólnej sieci:
     ```
     Szczegóły
     ═════════════════════════════════════
     Sieć: 192.0.2.0/24
     VLAN: Nieustalony
     Hosty: 2
     ```

  3. Kliknij **„Brama domyślna"** (router):
     ```
     Szczegóły
     ═════════════════════════════════════
     IP: 192.0.2.1
     MAC: 11:22:33:44:55:66
     Nazwa: router-asus
     Rola: Kandydat na bramę
     Status: Potwierdzony przez trasę
     ```

**Krok 7: Eksportuj mapę**
- Kliknij **[PNG widoku]** → pobierze się plik PNG z bieżącym widokiem
- Kliknij **[SVG widoku]** → pobierze się wektorowy SVG
- Kliknij **[Topologia JSON]** → pobierze pełne dane grafu

```
Funkcja:                    Plik:
════════════════════════════════════════
PNG widoku          →  mapper-demo-widok.png
SVG widoku          →  mapper-demo-widok.svg
Topologia JSON      →  demo-topology.json
Urządzenia CSV      →  demo-nodes.csv
Relacje CSV         →  demo-edges.csv
```

---

## Scenariusz 2: Sieć tego komputera

### Cel
Odkrywanie lokalnej sieci IPv4 za pomocą ICMP (ping) i odczytu ARP (tablica sąsiadów).

### Warunki
- Masz dostęp do sieci, którą chcesz zbadać (WiFi lub Ethernet)
- Masz prawo skanować tę sieć
- Potrafi się połączyć z routerem/bramą domyślną

### Instrukcja krok po kroku

**Krok 1: Uruchom normalny tryb**
```bash
./Mapper panel --port 8050
```

**Krok 2: Utwórz lub wybierz projekt**
- Wpisz nazwę projektu, np. **„Dom sieci"** albo **„Biuro wlan"**
- Kliknij **[Utwórz projekt]**

```
┌────────────────────────────────┐
│  1. PROJEKT                    │
│                                │
│  Nazwa nowego projektu:        │
│  [ Dom-sieci            ]     │  ← WPISZ TUTAJ
│                                │
│  [Utwórz projekt]              │
└────────────────────────────────┘
```

**Krok 3: Wybierz sposób odkrywania**
- Przejdź do sekcji **2. Co chcesz odkryć?**
- Rozwiń menu i wybierz **„Sieć tego komputera"**

```
┌────────────────────────────────┐
│  2. CO CHCESZ ODKRYĆ?          │
│                                │
│  [ ▼ Sieć tego komputera ]     │  ← WYBERZ TO
│    • Sieć tego komputera       │
│    • Routery i switche         │
│    • Oba źródła                │
└────────────────────────────────┘
```

**Efekt**: Pola dla routerów/switchy (sekcja 3. Urządzenia) znikną. Zostanie tylko:
- Sekcja 3. Połączenie i zakres
- Sekcja 4. Limity
- Sekcja 5. Sprawdź i rozpocznij

**Krok 4: Pokaż dostępne połączenia**
- Kliknij niebieski przycisk **[Pokaż dostępne połączenia]**

```
┌────────────────────────────────────┐
│  3. POŁĄCZENIE I ZAKRES            │
│                                    │
│  [Pokaż dostępne połączenia]  ← KLIKNIJ
│                                    │
│  Połączenie: [ ▼ Wybierz ]         │
│  Zakres IPv4: [ _ ]                │
└────────────────────────────────────┘
```

- Po kilka sekund pojawi się lista:

```
Dostępne połączenia sieciowe
══════════════════════════════════════════════════
en0: 192.0.2.10/24 (WiFi, SSID: MyWiFi) ✓ AKTYWNE
eth0: 192.168.1.5/24 (Ethernet) ✓ AKTYWNE
en1: 10.0.0.15/8 (VPN) ✓ AKTYWNE

Uwaga: Nazwa (en0) nie oznacza automatycznie typu.
```

**Krok 5: Wybierz właściwe połączenie**
- Kliknij menu rozwijane **Połączenie**
- Wybierz to, które chcesz skanować

```
Np. jeśli chcesz skanować domową WiFi:
[ ▼ en0 — 192.0.2.10/24 ]  ← WYBERZ

Pokaże się propozycja:
Zakres IPv4: [ 192.0.2.0/24 ]  ← AUTOMATYCZNIE WSTAWIONE
Brama: 192.0.2.1
Liczba adresów: 254
```

**Krok 6: Sprawdź zakres**
- System **automatycznie** proponuje zakres z maski
- Ale możesz zmienić, jeśli chcesz skanować mniejszy zakres:

```
Jeśli interfejs: 192.0.2.10/24
Zakres może być: 192.0.2.0/24 ✓ OK
                 192.0.2.128/25 ✓ OK (pół sieci)
                 192.0.3.0/24 ✗ BŁĄD (inna podsieć)
```

**Ważne**: Zakres MUSI być w tej samej podsieci co Twój interfejs.

**Krok 7: Ustaw limity (opcjonalnie)**
- Przejdź do sekcji **4. Limity i powtarzanie**
- Domyślne wartości są bezpieczne:
  - Tempo: 5 IP/s
  - Równocześnie: 4 poingi
  - Budżet: 240 s (4 minuty)

```
Dla małej sieci (< 50 hostów): pozostaw domyślnie
Dla dużej sieci (> 254 hostów): zwiększ budżet do 480 s
Dla produkcji: zmniejsz tempo do 2–3 IP/s
```

**Krok 8: Sprawdź konfigurację**
- Kliknij **[Sprawdź konfigurację — bez skanowania]**

```
┌──────────────────────────────────────────┐
│  5. SPRAWDŹ I ROZPOCZNIJ                 │
│                                          │
│  [ Sprawdź konfigurację — bez skanowania ]
│  ⚫ KLIKNIJ TUTAJ                        │
└──────────────────────────────────────────┘
```

- Poczekaj na wynik w polu **Podgląd**:

```
Podgląd (ważny przez 120 s)
══════════════════════════════════════════════════════
✓ Interfejs: en0
✓ Adres lokalny: 192.0.2.10/24
✓ Brama: 192.0.2.1
✓ Zakres: 192.0.2.0/24
✓ Liczba celów: 254
✓ Budżet: 240 sekund
✓ Tempo: 5 IP/s, równocześnie: 4

Gotowe do skanowania. Kliknij „Rozpocznij odkrywanie".
```

**Jeśli pojawi się błąd:**
- **„Zakres nie należy do lokalnej sieci"** → Wyberz inny interfejs lub zmień zakres
- **„Nieustalony interfejs"** → Kliknij ponownie „Pokaż dostępne połączenia"

**Krok 9: Rozpocznij skanowanie**
- Kliknij **[Rozpocznij odkrywanie]** (teraz przycisk będzie aktywny, nie szary)

```
┌──────────────────────────────────────────┐
│  [Rozpocznij odkrywanie]  ← KLIKNIJ      │
└──────────────────────────────────────────┘
```

- Program zacznie wysyłać pingi do sieci
- Poczekaj na postęp w polu **Status**:

```
Status (live)
══════════════════════════════════════════════════════
Skanowanie: 15% (38/254 hostów)
✓ Odpowiedzi: 12
✗ Brak odpowiedzi: 26
⏱ W toku: 3 sondy

Skanowanie lokalnej sieci...
```

**Krok 10: Poczekaj na koniec**
- Skanowanie potrwa kilka minut (w zależności od liczby hostów i budżetu)
- Gdy skończy się, status pokaże `Gotowe`

```
Status (koniec)
══════════════════════════════════════════════════════
✓ Odpowiedzi: 18
✗ Brak odpowiedzi: 236
Hostów w sieci: ~18
Czas: 2 m 34 s

GOTOWE — Kliknij „Pokaż zapisany wynik"
```

**Krok 11: Otwórz mapę**
- Przewiń do sekcji **6. Mapa i zapisane wyniki**
- Kliknij **[Pokaż zapisany wynik]**

```
Pojawi się mapa z odkrytymi hostami:

                 🖥️ Twój komputer
                 (192.0.2.10)
                      │ ARP
         ┌────────────┴─────────────────┐
         │                              │
         │   Segment sieci              │
         │   192.0.2.0/24               │
         │   (VLAN: ?)                  │
         │                              │
    ◉ 192.0.2.5    ◉ 192.0.2.50    ◉ 192.0.2.1
    (switch)       (komputer)      (gateway)
```

**Krok 12: Przeglądaj szczegóły**
- Kliknij każdy węzeł, aby zobaczyć IP, MAC, nazwę
- Kliknij linie, aby zobaczyć typ połączenia (ARP, ICMP Reply, itd.)

**Krok 13: Eksportuj wynik**
- **[PNG widoku]** — pobierz obraz mapy
- **[Topologia JSON]** — pobierz pełne dane (do analizy)
- **[Urządzenia CSV]** — lista hostów (IP, MAC, nazwa)

```
Wyeksportowane pliki:
════════════════════════════════════════════════════
📄 dom-sieci-mapa.png        — obraz mapy
📄 dom-sieci-topology.json   — pełne dane grafu
📄 dom-sieci-nodes.csv       — lista urządzeń
```

---

## Scenariusz 3: Routery i Switche

### Cel
Odkrywanie infrastruktury (routerów, switchy) za pomocą SNMP v2c/v3 lub SSH.

### Warunki
- Masz dostęp zarządzającym do co najmniej jednego urządzenia (router/switch)
- Dysponujesz SNMP community (v2c) lub usernames/passwords (v3/SSH)
- Wiesz IP zarządzania każdego urządzenia
- Interfejsy zarządzające są dostępne sieciowo

### Przygotowanie zmiennych ENV

**WAŻNE**: Sekrety (hasła, klucze) przechowujesz POZA panelem w zmiennych środowiskowych systemu.

Otwórz terminal i przygotuj zmienne. Przykład dla SNMPv3:

```bash
# Ustaw zmienne ENV w terminalu
export MAPPER_SNMP_USER="admin"
export MAPPER_SNMP_AUTH="Haslo_auth_12345"
export MAPPER_SNMP_PRIV="Haslo_priv_12345"

# Sprawdzenie (powinno wyświetlić wartość):
echo $MAPPER_SNMP_USER
# Wynik: admin

# Uruchom aplikację z tego SAMEGO terminalu:
cd ~/Applications/Mapper
./Mapper panel --port 8050
```

Lub dla SNMPv2c:

```bash
export MAPPER_SNMP_COMMUNITY="public"
./Mapper panel --port 8050
```

Lub dla SSH:

```bash
export MAPPER_SSH_USER="admin"
export MAPPER_SSH_PASSWORD="SSH_haslo"
# Upewnij się, że masz plik ~/.ssh/known_hosts z kluczem hosta
./Mapper panel --port 8050
```

### Instrukcja krok po kroku

**Krok 1: Utwórz lub wybierz projekt**
- Wpisz nazwę, np. **„Infrastruktura biura"**
- Kliknij **[Utwórz projekt]**

**Krok 2: Wybierz sposób odkrywania**
- Sekcja **2. Co chcesz odkryć?**
- Wybierz **„Routery i switche"** (jeśli chcesz TYLKO urządzenia)
  - lub **„Sieć komputera oraz urządzenia"** (sieć + infrastruktura naraz)

```
[ ▼ Routery i switche ]
  • Sieć tego komputera
  • Routery i switche                 ← WYBERZ
  • Sieć komputera oraz urządzenia
```

**Efekt**: Pojawią się pola dla urządzeń i profili dostępu. Pole „Połączenie" zniknie (lub pozostanie dla trybu kombinowanego).

**Krok 3: Dodaj profil dostępu**

Rozwiń sekcję **„Profile dostępu — dodaj lub edytuj"** (kliknij trójkąt).

```
▶ Profile dostępu — dodaj lub edytuj
  └─ [kliknij, aby rozwinąć]
```

Po rozwinięciu pojawią się pola do dodania profilu.

**Dla SNMPv3:**
1. **Nazwa profilu**: wpisz `Switch-biuro-SNMPv3`
2. **Protokół**: wybierz `SNMPv3 — uwierzytelnianie i szyfrowanie`
3. **Nazwa ENV użytkownika**: `MAPPER_SNMP_USER` (tego, co ustawiłeś w terminalu)
4. **Nazwa ENV klucza uwierzytelniania**: `MAPPER_SNMP_AUTH`
5. **Nazwa ENV klucza szyfrowania**: `MAPPER_SNMP_PRIV`
6. **Algorytm uwierzytelniania**: `SHA-256` (domyślnie)
7. Kliknij **[Zapisz profil]**

```
Nazwa profilu: [ Switch-biuro-SNMPv3    ]
Protokół: [ ▼ SNMPv3 — uwierzytelnianie... ]
Użytkownika ENV: [ MAPPER_SNMP_USER ]
Auth ENV: [ MAPPER_SNMP_AUTH ]
Priv ENV: [ MAPPER_SNMP_PRIV ]
Auth algo: [ SHA-256 ]
[ Zapisz profil ]
```

**Dla SSH (Cisco IOS):**
1. **Nazwa profilu**: `Router-SSH`
2. **Protokół**: `SSH — Cisco IOS`
3. **Nazwa ENV hasła**: `MAPPER_SSH_PASSWORD` (lub puste, jeśli używasz klucza)
4. **Plik known_hosts**: `/Users/paweł/.ssh/known_hosts`
5. Kliknij **[Zapisz profil]**

```
Nazwa profilu: [ Router-SSH ]
Protokół: [ ▼ SSH — Cisco IOS ]
Hasło ENV: [ MAPPER_SSH_PASSWORD ]
Known_hosts: [ /Users/paweł/.ssh/known_hosts ]
[ Zapisz profil ]
```

**Krok 4: Dodaj pierwsze urządzenie**

Teraz dodaj routery/switche. Przewiń do sekcji **„Urządzenia startowe"**.

```
Urządzenia startowe
═════════════════════════════════════
(lista będzie pusta, bo dopiero zaczynasz)

Nowe urządzenie lub wybór do edycji: [ ▼ ]
Adres IPv4 zarządzania: [ 192.0.2.5 ]
Profil dostępu: [ ▼ Switch-biuro-SNMPv3 ]
Port usługi: [ 161 ]

[ Dodaj urządzenie ]
```

Wypełnij:
- **Adres**: `192.0.2.5` (IP zarządzania switcha)
- **Profil**: wyberz `Switch-biuro-SNMPv3` (profil, który właśnie dodałeś)
- **Port**: `161` (SNMP, domyślnie) lub `22` (SSH)

Kliknij **[Dodaj urządzenie]**.

**Efekt**: Urządzenie pojawi się na liście:

```
Urządzenia startowe
═════════════════════════════════════
Cisco Switch (192.0.2.5) — SNMPv3 — port 161
├─ Edytuj | Usuń
```

**Krok 5: Określ dozwolone zakresy zarządzania**

Pola niżej, duży TextArea:

```
Dozwolone zakresy zarządzania:
═════════════════════════════════════
(TextArea — wiele linii)

192.0.2.0/24
10.0.0.0/8
172.16.0.0/12

(jeden prefiks na wiersz)
```

**Znaczenie**: To uprawnienie do łączenia się z agentami. Jeśli urządzenie ma IP spoza zakresu, pojawi się błąd.

Wpisz zakresy IP, w których mogą być urządzenia, które chcesz skanować.

**Krok 6: Włącz LLDP (opcjonalnie)**

Pole wyboru:

```
☐ Odkrywaj sąsiadów w dozwolonym zakresie
```

Zaznacz, jeśli chcesz, aby aplikacja automatycznie odkryła sąsiadów (inne switche/routery podłączone przez kable).

Gdy zaznaczysz, pojawi się pole:
```
Profil dla sąsiadów LLDP: [ ▼ Switch-biuro-SNMPv3 ]
```

Wyberz profil.

**Krok 7: Sprawdź konfigurację**

Kliknij **[Sprawdź konfigurację — bez skanowania]**.

Program sprawdzi:
- Czy zmienne ENV są dostępne w systemie
- Czy wszystkie wymagane pola są wypełnione
- Czy urządzenia są w dozwolonych zakresach

```
Podgląd (ważny przez 120 s)
══════════════════════════════════════════════════════
✓ Interfejs: en0 (jeśli tryb kombinowany)
✓ Profil 1: SNMPv3 — MAPPER_SNMP_USER=✓, AUTH=✓, PRIV=✓
✓ Urządzenie 1: 192.0.2.5 — SNMPv3 — port 161
✓ Dozwolone zakresy: 192.0.2.0/24, 10.0.0.0/8
✓ LLDP: Włączony, profil SNMPv3

Gotowe do skanowania.
```

**Jeśli pojawią się błędy:**
- **„Brakuje zmiennej ENV: MAPPER_SNMP_USER"** → Ustaw zmienną w terminalu i uruchom aplikację ponownie
- **„Urządzenie poza zakresem"** → Dodaj prefiks IP do dozwolonych zakresów
- **„Profil nie istnieje"** → Zapisz profil najpierw

**Krok 8: Rozpocznij odkrywanie**

Kliknij **[Rozpocznij odkrywanie]**.

```
Status (live)
══════════════════════════════════════════════════════
Połączenie do 192.0.2.5 (SNMPv3)...
✓ Połączono
  Odczyt ARP tabeli...
  ✓ 12 wpisów
  Odczyt FDB (MAC table)...
  ✓ 48 wpisów
  Odczyt IF-MIB (interfejsy)...
  ✓ 24 interfejsy
  Odczyt VLAN...
  ✓ 5 VLANów

Postęp: 60%
Czas: 1 m 15 s
```

Czekaj na koniec.

**Krok 9: Przeglądaj wynik**

Przewiń do mapy i kliknij **[Pokaż zapisany wynik]**.

```
Mapa będzie zawierać:
  🖥️ Komputer (jeśli tryb kombinowany)
  ◉ Switch (192.0.2.5)
  ◉ Router (192.0.2.1)
  ◉ Hosty (jeśli znane z ARP/FDB)
  
Linie łączą urządzenia z:
  ━━━━━━ FDB (Forwarding Database) — potwierdzone porty
  ┄┄┄┄┄┄ Candidates — możliwe połączenia
  (niebieska) LLDP — odkryte przez sąsiadów
```

**Krok 10: Sprawdź szczegóły urządzenia**

Kliknij na routers/switch, aby zobaczyć:

```
Szczegóły
═════════════════════════════════════
IP: 192.0.2.5
MAC: 11:22:33:44:55:66
Nazwa: cisco-switch-biuro
Typ: Zarządzane urządzenie (Switch)

Interfejsy: 24
  Gi1/0/1 — VLAN 10 (przerywany, uplink?)
  Gi1/0/2 — VLAN 1 (host: 192.0.2.50)
  Gi1/0/3 — VLAN 1 (host: 192.0.2.51)

Tablice SNMP:
  ✓ ARP (12 wpisów)
  ✓ FDB (48 wpisów)
  ✓ IF-MIB (24 interfejsy)
  ✓ VLAN (5 VLANów)
  ✗ LLDP (brak)

Ostatni odczyt: 2 minuty temu
```

---

## Mapa i eksport

### Zrozumienie mapy

Mapa to graf interaktywny, gdzie:
- **Węzły** (kółka, kwadraty) = hosty, routery, switche, sieci
- **Linie** = relacje (połączenia, ARP, LLDP)
- **Kolory** = typ węzła lub źródło dowodu
- **Etykiety** = IP, MAC, porty

### Legenda kolorów

```
Węzły (Nodes):
═════════════════════════════════════════════════════════════════
🔵 Niebieski kwadrat    = Twój komputer (lokalny interfejs)
🟢 Zielone koło         = Host / Endpoint (komputer, drukarka)
🟠 Pomarańczowe koło    = Switch (zarządzany)
🔴 Czerwone koło        = Router
⚫ Czarne koło          = Nieznany typ / Kandydat
⬜ Biały wąski prostokąt = Segment sieci / VLAN

Linie (Edges):
═════════════════════════════════════════════════════════════════
━━━━━━━━━━ Stała gruba linia    = Potwierdzony dowód (ARP, FDB)
┄ ┄ ┄ ┄ ┄ ┄ Przerywana linia    = Kandydat / logiczna relacja
━━━━━━━━━━ Niebieska linia      = LLDP (sąsiad, link layer)
━━━━━━━━━━ Zielona linia        = ARP Reply / FDB (sprzętowy dowód)
━━━━━━━━━━ Szara linia          = Trasa / logika
```

### Eksport danych

Dostępne formaty:

| Format | Co zawiera | Użytkownik |
|--------|-----------|-----------|
| **PNG widoku** | Obraz bieżącego kadru mapy | Zrzut do dokumentu |
| **SVG widoku** | Wektory mapy (skalowalne) | Edycja w programie graficznym |
| **Topologia JSON** | Pełny graf (węzły, linie, dowody) | Analiza danych |
| **Urządzenia CSV** | Lista IP, MAC, nazwy, role | Import do Excela/bazy |
| **Relacje CSV** | Każde połączenie, porty, VLAN | Mapa kablowni |
| **Źródła JSON** | Oryginalna konfiguracja | Powtórzenie skanowania |
| **Obserwacje CSV** | Każdy pojedynczy dowód | Audyt i historia |

### Instrukcja eksportu

**Eksport PNG/SVG (obrazy)**
1. Ustaw filtry i zoom na mapie, jak chcesz
2. Kliknij **[PNG widoku]** lub **[SVG widoku]**
3. Plik pobierze się automatycznie do `~/Downloads/`

**Eksport JSON/CSV (dane)**
1. Przewiń do sekcji **Eksporty**
2. Rozwijane menu **[Format]** — wybierz format
3. Kliknij **[Zapisz prywatny eksport]** (na dysku, w projekcie)
   - lub **[Pobierz kopię]** (przez przeglądarkę)

```
Eksporty
═════════════════════════════════════════════════════════════════
Format: [ ▼ Topologia JSON ]
         ├─ Topologia JSON — pełny wynik
         ├─ Urządzenia CSV — lista węzłów
         ├─ Relacje CSV — połączenia
         ├─ Źródła JSON — konfiguracja
         └─ Obserwacje CSV — każdy dowód

[Zapisz prywatny eksport]  [Pobierz kopię]
```

---

## Błędy i komunikaty

### Przewodnik do komunikatów

#### **Błędy konfiguracji**

| Kod/Komunikat | Przyczyna | Rozwiązanie |
|---|---|---|
| **Zakres nie należy do lokalnej sieci** | Wpisany zakres IPv4 nie znajduje się w podsieci interfejsu | Sprawdź maskę interfejsu; wybierz mniejszy zakres w tej podsieci |
| **Nieustalony interfejs** | System nie znalazł wybranego połączenia | Kliknij [Pokaż dostępne połączenia] ponownie; sprawdź, czy interfejs jest aktywny |
| **Uzupełnij połączenie i zakres IPv4** | Pola obowiązkowe są puste | Wpisz obie wartości w sekcji 3 |
| **Wybierz sposób odkrywania** | Żaden tryb nie jest wybrany | Otwórz menu w sekcji 2 i wybierz jeden z trzech trybów |
| **Dodaj przynajmniej jeden router lub switch** | W trybie „Routery i switche" lista urządzeń jest pusta | Użyj sekcji Urządzenia: dodaj profil, potem urządzenie |

#### **Błędy dostępu i sekrety**

| Kod/Komunikat | Przyczyna | Rozwiązanie |
|---|---|---|
| **Brakuje zmiennej ENV: MAPPER_SNMP_USER** | Zmienna środowiskowa nie jest ustawiona w systemie | Otwórz terminal i ustaw: `export MAPPER_SNMP_USER="wartość"`; uruchom aplikację z tego terminalu |
| **Brakuje pliku zweryfikowanych kluczy SSH** | Plik `known_hosts` wskazany w profilu SSH nie istnieje | Upewnij się, że ścieżka jest pełna (nie skrócona `~`); sprawdź uprawnienia do odczytu |
| **Ten profil jest przypisany do urządzenia lub LLDP** | Próbowałeś usunąć profil, ale jest używany | Zmień przypisanie urządzenia na inny profil, potem usuń stary profil |
| **Podaj nazwę zmiennej ENV, nie jej wartość** | W formularzu wpisałeś wartość (np. `public`), nie nazwę | W pole wpisz `MAPPER_SNMP_COMMUNITY` (nazwa); wartość ustaw w terminalu |

#### **Błędy SNMP**

| Kod/Komunikat | Przyczyna | Rozwiązanie |
|---|---|---|
| **Urządzenie nie odpowiedziało na odczyt SNMP** | Timeout; device nie odpowiada na zapytania SNMP | Sprawdź: IP zarządzania, dostęp sieciowy (ping), czy SNMP jest włączony na urządzeniu |
| **Urządzenie nie zaakceptowało dostępu SNMP** | Autentykacja lub autoryzacja nie powiodła się | Sprawdź profil (SNMPv2c community, SNMPv3 user/auth/priv), uprawnienia odczytu na urządzeniu |
| **Urządzenie nie udostępnia tej tabeli SNMP** | Zapytanie do OID, który urządzenie nie obsługuje | To normalne; sprawdź dokumentację urządzenia, która tabela jest dostępna |
| **Odczyt osiągnął limit liczby rekordów** | Wyjściowa tabela ma więcej rekordów, niż aplikacja może przeczytać | Wynik jest częściowy; to nie oznacza, że tabela jest pusta |

#### **Błędy SSH**

| Kod/Komunikat | Przyczyna | Rozwiązanie |
|---|---|---|
| **Nie udało się otworzyć sesji SSH** | Brak dostępu, klucz hosta nie zgadza się, lub SSH jest wyłączony | Sprawdź IP, port 22, hasło/klucz, czy known_hosts zawiera klucz hosta |
| **Nie udało się odczytać danych przez SSH** | Polecenie nie powiodło się na urządzeniu | Sprawdź, czy urządzenie obsługuje Cisco IOS; uprawnienia; parser TextFSM |
| **Ta platforma SSH nie jest jeszcze obsługiwana** | Urządzenie nie jest Cisco IOS (np. NETGEAR, Mikrotik) | Użyj SNMP zamiast SSH, albo czekaj na wsparcie innych platform |

#### **Błędy panelu i projektu**

| Kod/Komunikat | Przyczyna | Rozwiązanie |
|---|---|---|
| **Port lokalnego panelu jest zajęty** | Inny proces nasłuchuje na porcie 8050 (lub innym) | Zamknij poprzednią instancję (`Ctrl+C` w terminalu) lub użyj `--port 8051` |
| **Ten projekt jest zajęty** | Inny panel lub proces edytuje ten projekt | Poczekaj na koniec operacji; nie uruchamiaj dwóch kopii aplikacji na jednym projekcie |
| **Trwa już odkrywanie sieci** | Poprzednie skanowanie jeszcze się nie skończyło | Kliknij **[Przerwij bieżące odkrywanie]** lub poczekaj |
| **Podgląd stracił ważność** | Upłynęło 120 sekund od sprawdzenia konfiguracji | Kliknij ponownie **[Sprawdź konfigurację — bez skanowania]** |
| **Konfiguracja zmieniła się od podglądu** | Edytowałeś ustawienia po ostatnim sprawdzeniu | Sprawdź konfigurację ponownie |

#### **Błędy danych**

| Kod/Komunikat | Przyczyna | Rozwiązanie |
|---|---|---|
| **Plik nie jest obsługiwanym snapshotem** | Importujesz plik, który nie jest JSON z mappera | Pobierz JSON z mappera: Format > Topologia JSON > Pobierz kopię |
| **Plik przekracza limit importu** | Plik większy niż 100 MiB | Wyeksportuj mniejszy snapshot (podziel po dacie, filtruj hoste) |
| **Projekt osiągnął limit miejsca** | Dysk projektu ma więcej niż 2 GB | Usuń stare snapshoty albo archiwizuj dane |

### Poradnik: Powolne skanowanie

**Objaw**: Skanowanie trwa bardzo długo (> 2 godziny na 254 hosty)

**Przyczyny i rozwiązania**:
1. **Tempo zbyt niskie** — zmień z 1 do 5 IP/s w sekcji Limity
2. **Budżet za mały** — dla 254 hostów z tempem 5/s i 4 równocześnie może być potrzebnych 240 s+
3. **Sieć fragmentaryczna** — wiele timeoutów; to normalne; czekaj
4. **SNMP/SSH bardzo powoli** — każde urządzenie bierze po 30-60 s; to zależy od wydajności urządzenia

**Sprawdzenie**: Kliknij **Historia i ograniczenia** — zobacz rzeczywisty postęp i błędy

### Poradnik: Gdzie są dane?

```
macOS:
  ~/Library/Application Support/MapperSieci/projects/
  └─ Projekt-1/
     ├─ config.json        (konfiguracja)
     ├─ snapshots/         (wyniki skanów)
     │  ├─ 2026-11-08T14-30-00.db
     │  └─ 2026-11-08T15-45-00.db
     └─ exports/           (pobrane JSON/CSV)

Windows:
  C:\Users\%USERNAME%\AppData\Local\MapperSieci\projects\
  (ta sama struktura)

Aby zmienić lokalizację:
  ./Mapper panel --data-dir "/pełna/ścieżka/do/folderu"
```

### Poradnik: Jak bezpiecznie pracować?

```
✓ DOBRZE:
  • Ustaw zmienne ENV w terminalu PRZED uruchomieniem aplikacji
  • Terminal zostaje otwarty (zmienne są aktywne)
  • Eksportuj dane do lokalnego folderu (--data-dir)
  • Regularnie rób backupy projektu

✗ŹRÓDŁO:
  • NIE wpisuj haseł w formularz
  • NIE kopiuj/wklejaj sekretów na czacie
  • NIE udostępniaj eksportów JSON zawierających dane sieciowe bez redakcji
  • NIE uruchamiaj aplikacji z sudo (administrator) bez potrzeby
```

---

## Podsumowanie: Checklist przed pierwszym użyciem

```
PRZEd URUCHOMIENIEM
═══════════════════════════════════════════════════════════════
☐ Pobrałem plik ZIP (macOS: .zip, Windows: build-kit)
☐ Rozpakowanie całego folderu (nie tylko Mapper)
☐ Sprawdzę uprawnienia: chmod +x ./Mapper (macOS)
☐ Przygotowałem zmienne ENV (jeśli SNMP/SSH):
  export MAPPER_SNMP_USER="admin"
  export MAPPER_SNMP_COMMUNITY="public"
  export MAPPER_SSH_PASSWORD="pass"
☐ Zanotowałem IP/interfejsy urządzeń (jeśli SNMP)

URUCHOMIENIE
═══════════════════════════════════════════════════════════════
☐ Uruchamiam z terminalu: ./Mapper panel --port 8050
☐ Czekam na otwarcie przeglądarki (127.0.0.1:8050)
☐ PIERWSZY RAZ: klikam Demo offline (test bezpieczny)
☐ Przeglądaj mapę, eksportuj PNG/JSON

PIERWSZY SKAN WŁASNEJ SIECI
═══════════════════════════════════════════════════════════════
☐ Utwarzam nowy projekt (nazwę pamiętnam na później)
☐ Wybieram: Sieć tego komputera (najprostszy)
☐ Klikam: Pokaż dostępne połączenia
☐ Wybieram WiFi/Ethernet
☐ Zakres pojawia się automatycznie
☐ Klikam: Sprawdź konfigurację
☐ Czekam na podgląd (120 s)
☐ Klikam: Rozpocznij odkrywanie
☐ Czekam na koniec (kilka minut)
☐ Przeglądaj mapę, klikaj węzły

EKSPORT I BACKUP
═══════════════════════════════════════════════════════════════
☐ Mapa mi się podoba → klikam PNG widoku
☐ Chcę dane do analizy → Topologia JSON
☐ Chcę listy hostów → Urządzenia CSV
☐ Regularnie: kopuję folder projektu (backup)
```

---

## Kontakt i suport

- **Strona projektu**: https://github.com/paweljuroszek/mapper-sieci
- **Dokumentacja**: docs/README.md
- **Raport błędów**: sprawdź `Historia i ograniczenia` w panelu
- **Dane**: zawsze zapisane lokalnie, nigdzie nie wysyłane

---

**Dziękujemy za używanie Mappera Sieci 0.5.0rc3.**

*Ta instrukcja obejmuje funkcje dostępne w wersji kandydującej. Rzeczywisty SNMP/SSH, Windows i wiele VLAN-ów pozostają w fazie testów. Użytkowanie wymagane jest na odpowiedzialność operatora; skanowanie należy wykonywać wyłącznie na sieciach, do których masz prawo dostępu.*

---

**Spis zmian tej instrukcji:**
- v1.0 · 8 listopada 2026 — Instrukcja dla 0.5.0rc3
  - Pełny przewodnik po interfejsie panelu
  - Trzy scenariusze: Demo, Sieć Lokalna, SNMP/SSH
  - Błędy i rozwiązywanie
  - Eksporty i mapy
  - >2000 słów, strukturyzowane dla CLI
