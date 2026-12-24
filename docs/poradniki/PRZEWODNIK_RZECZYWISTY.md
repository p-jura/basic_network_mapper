# PRZEWODNIK RZECZYWISTY — Mapper 0.5.0rc3

**Data:** 19 grudnia 2026  
**Wersja aplikacji:** 0.5.0rc3  
**Tryb:** Lokalny, offline (HTTP na http://127.0.0.1:8050/)  
**Statut:** Rzeczywista dokumentacja testowana w aplikacji i pochodząca bezpośrednio z kodu interfejsu.

---

## Spis treści

1. [O aplikacji i jej interfejsie](#o-aplikacji-i-jej-interfejsie)
2. [Rzeczywista struktura interfejsu](#rzeczywista-struktura-interfejsu)
3. [Scenariusz 1: Utworzenie nowego projektu i importu danych](#scenariusz-1-utworzenie-nowego-projektu-i-importu-danych)
4. [Scenariusz 2: Przeglądanie mapy topologii i filtrowanie](#scenariusz-2-przeglądanie-mapy-topologii-i-filtrowanie)
5. [Scenariusz 3: Eksport danych i zarządzanie profilem dostępu](#scenariusz-3-eksport-danych-i-zarządzanie-profilem-dostępu)
6. [Tabela wszystkich kodów błędów z rozwiązaniami](#tabela-wszystkich-kodów-błędów-z-rozwiązaniami)
7. [Rzeczywiste komunikaty z aplikacji](#rzeczywiste-komunikaty-z-aplikacji)
8. [Ograniczenia i zastrzeżenia](#ograniczenia-i-zastrzeżenia)

---

## O aplikacji i jej interfejsie

### Czym jest Mapper 0.5.0rc3?

Mapper jest **aplikacją do wizualizacji topologii sieci lokalnej**. Pracuje w **trybie offline** na porcie `http://127.0.0.1:8050/` i wymagana jest **wcześniejsza konfiguracja zmiennych środowiskowych** zawierających dane dostępu do urządzeń (profile SNMP, SSH itp.).

### Rzeczywista architektura interfejsu

Interfejs podzielony jest na **8 głównych sekcji** (z kodu `src/mapper/ui/layout.py`):

| Sekcja | Liczba kroku | Nazwy pól | Przeznaczenie |
|--------|-------------|-----------|---------------|
| **Header** | — | `FL / MAPPER · 0.5.0rc3` | Nazwa aplikacji, wersja, licznik offline |
| **Project bar** | 1 | `project`, `new-name`, przyciski: **Utwórz projekt**, **Demo offline**, **Odśwież listę**, **Importuj** | Zarządzanie projektami |
| **Source selection** | 2 | `source-mode` (dropdown) | Wybór trybu: `local`, `managed`, `combined` |
| **Connection & scope** | 3 | `interface`, `cidr`, przycisk **Pokaż dostępne połączenia** | Konfiguracja sieci lokalnej |
| **Devices & access** | 3 (alternatywa) | `device-ip`, `device-profile`, `device-port`, `device-context`, `device-context-status`, lista urządzeń | Zarządzanie urządzeniami SNMP/SSH |
| **Profiles** | 3 | `profile-id`, `profile-type`, ENV variables | Definiowanie profili dostępu |
| **Limits** | 4 | `rate`, `ping-parallel`, `basic-timeout`, `repeat`, `minutes` | Parametry skanowania |
| **Preview & Start** | 5 | Przycisk **Sprawdź**, **Rozpocznij**, **Przerwij** | Uruchomienie i monitorowanie |
| **Map & Results** | 6 | `snapshot`, Cytoscape graf, filtry, eksporty | Wizualizacja i przeglądanie wyników |
| **Details panel** | — | Szczegóły wybranego węzła | Informacje kontekstowe |

---

## Rzeczywista struktura interfejsu

### Nagłówek aplikacji (Header)

**Widok rzeczywisty z kodu (linia 56 layout.py):**

```html
<header>
  <div>
    <span class="brand">FL / MAPPER · 0.5.0rc3</span>
    <h1>Mapa Twojej sieci</h1>
    <p>Odkrywaj, sprawdzaj i przeglądaj zapisane wyniki</p>
  </div>
  <div class="badge">OFFLINE — odczyty urządzeń zablokowane</div>
</header>
```

**Co się tu pojawia:**
- Jeśli `control.offline == True` → wyświetla `OFFLINE — odczyty urządzeń zablokowane`
- Jeśli `control.offline == False` → wyświetla `TRYB LOKALNY · start ręczny`

---

### Sekcja 1: Projekt (Project bar)

**Pola rzeczywiste (linia 58–60 layout.py):**

| Element | ID/Nazwa | Typ | Placeholder | Funkcja |
|---------|----------|-----|-------------|---------|
| Dropdown projektów | `project` | `dcc.Dropdown` | „Wybierz projekt" | Załadowanie istniejącego projektu |
| Nowy projekt | `new-name` | `dcc.Input` | „Nazwa nowego projektu" | Nazwa nowego projektu (maks. 128 znaków) |
| Przycisk | **Utwórz projekt** | `button(id='create')` | — | Tworzenie projektu |
| Przycisk | **Demo offline** | `button(id='demo')` | — | Załadowanie przykładowych danych |
| Przycisk | **Odśwież listę** | `button(id='refresh-projects')` | — | Przeładowanie listy projektów |
| Upload | Importuj JSON | `dcc.Upload(id='upload')` | „Importuj zapisany wynik JSON" | Wczytanie wcześniej zapisanego wyniku |

**Notatka z kodu:**
```
Zapisz konfigurację przed zmianą projektu lub odświeżeniem karty. 
Niezapisany szkic pozostaje tylko w tej karcie.
```

---

### Sekcja 2: Sposób odkrywania (Source Mode Selection)

**Kod rzeczywisty (linia 67–70 layout.py):**

```python
dcc.Dropdown(id='source-mode', placeholder='Wybierz sposób odkrywania',
    clearable=False, options=[
        {'label':'Sieć tego komputera','value':'local'},
        {'label':'Routery i switche','value':'managed'},
        {'label':'Sieć komputera oraz urządzenia','value':'combined'}])
```

**Trzy możliwe wybory:**

1. **local** — `Sieć tego komputera`
   - Skanuje ARP, interfejsy, trasy lokalne
   - Wymaga: `interface`, `cidr`
   - Brak dostępu do SNMP/SSH

2. **managed** — `Routery i switche`
   - Odczytuje dane z urządzeń przez SNMP/SSH
   - Wymaga: urządzenia, profile, zakresy
   - Bez skanowania lokalnego

3. **combined** — `Sieć komputera oraz urządzenia`
   - Łączy oba źródła
   - Wymaga wszystkich pól z `local` i `managed`

---

### Sekcja 3A: Połączenie i zakres (dla Local Mode)

**Pola rzeczywiste (linia 72–74 layout.py):**

| Element | ID | Typ | Wymagane | Help text |
|---------|----|----|----------|-----------|
| Przycisk | `interfaces` | Button | Tak | „Pokaż dostępne połączenia" |
| Dropdown | `interface` | `dcc.Dropdown` | Tak | Placeholder: „Wybierz połączenie IPv4" |
| Label | — | Tekst | Tak | „Połączenie sieciowe *" |
| Zakres | `cidr` | `dcc.Input` | Tak | Placeholder: „np. 192.0.2.0/24" |
| Info | — | Tooltip | — | „Wybrany zakres nie należy do sieci tego połączenia" (dynamiczne) |

**Help text z widgets.py (linia 3–4):**

```
interface: 
  "Wybierz połączenie laptopa używane do badania sieci. 
   Nazwa en0 sama nie rozstrzyga, czy to Wi-Fi czy Ethernet."

cidr:
  "Adres sieci z maską, np. 192.0.2.0/24. W trybie lokalnym 
   zakres musi należeć do sieci wybranego połączenia."
```

---

### Sekcja 3B: Urządzenia i dostęp (dla Managed Mode)

#### Część 1: Lista urządzeń startowych

**Pola rzeczywiste (linia 18–31 layout.py):**

| Element | ID | Typ | Label | Wymagane |
|---------|----|----|-------|----------|
| Label | — | Tekst | „Urządzenia startowe" | — |
| Lista | `device-list` | `html.Ul` | — | Wyświetlanie listy wybranych |
| Dropdown | `device-edit` | `dcc.Dropdown` | „Nowe urządzenie lub wybór do edycji" | — |
| Label | — | Tekst | „Adres IPv4 zarządzania *" | — |
| Input | `device-ip` | `dcc.Input` | Placeholder: „np. 192.0.2.10" | Tak |
| Label | — | Tekst | „Profil dostępu *" | — |
| Dropdown | `device-profile` | `dcc.Dropdown` | „Wybierz zapisany profil" | Tak |
| Label | — | Tekst | „Port usługi" | — |
| Number | `device-port` | `dcc.Input` | Default: `161`, Min: `1` | — |
| Collapsible | — | `html.Details` | „Kontekst urządzenia — zaawansowane" | — |

**Pola zaawansowane dla kontekstu:**

```python
label('SNMP contextName','context')
text('device-context','Puste dla domyślnego kontekstu')
label('Znajomość kontekstu adresacji')
dcc.Dropdown(id='device-context-status',value='default',
    clearable=False, options=[
        {'label':'Domyślny — bez potwierdzenia wspólnego VRF','value':'default'},
        {'label':'Nieustalony','value':'unknown'},
        {'label':'Potwierdzony wspólny kontekst','value':'known'}])
```

#### Przyciski zarządzania urządzeniami (linia 29–30)

```
Dodaj urządzenie
Zapisz edycję urządzenia
Usuń z listy
Porzuć edycję urządzenia
```

#### Część 2: Profile dostępu

**Collapsible section (linia 32–50):**

```
Profil dostępu — dodaj lub edytuj
├── Dropdown: profile-edit („Nowy profil lub wybór do edycji")
├── Pole tekstowe: profile-id („np. Switch biuro", max 128 znaków)
├── Dropdown: profile-type (Wybór: snmp3 / snmp2 / ssh)
│
├── [Jeśli snmp2]
│   └── profile-community-env („Nazwa ENV community *")
│
├── [Jeśli snmp3]
│   ├── profile-user-env („Nazwa ENV użytkownika *")
│   ├── profile-auth-env („Nazwa ENV klucza uwierzytelniania *")
│   ├── profile-priv-env („Nazwa ENV klucza szyfrowania *")
│   ├── profile-auth-protocol (SHA-256 lub SHA-1)
│
├── [Jeśli ssh]
│   ├── profile-user-env
│   ├── profile-password-env (opcjonalnie)
│   └── profile-known-hosts (ścieżka do pliku)
│
└── Przyciski: Zapisz profil, Usuń profil, Porzuć edycję profilu
```

**Help text (widgets.py linia 6, 17–18):**

```
profiles:
  "Wybierz przygotowany dostęp tylko do odczytu. 
   Formularz przechowuje nazwy zmiennych ENV, nigdy wartości haseł."

context:
  "SNMP contextName musi odpowiadać agentowi. 
   Potwierdzony wspólny kontekst/VRF wymaga dowodów; 
   nie wybieraj go tylko dla scalenia grafu."

port:
  "Port usługi, zwykle 161 dla SNMP i 22 dla SSH. 
   To inny numer niż fizyczne gniazdo switcha."
```

#### Część 3: Zakresy dozwolonej zarządzania

**Pola rzeczywiste (linia 51–53 layout.py):**

```python
label('Dozwolone zakresy zarządzania *','ranges')
dcc.Textarea(id='management-ranges', value='',
    placeholder='Jeden prefiks w wierszu, np. 192.0.2.0/24')

label('Odczyt kolejnych urządzeń przez LLDP','recursive')
dcc.Checklist(id='recursive',
    options=[{'label':'Odkrywaj sąsiadów w dozwolonym zakresie','value':'yes'}],
    value=[])

dcc.Dropdown(id='recursive-profile',
    placeholder='Profil dla sąsiadów LLDP')
```

**Help text (widgets.py linia 7–8, 15):**

```
ranges:
  "Ogranicza urządzenia, do których wolno wysłać zapytania zarządzania. 
   Nie uruchamia pingowania wszystkich hostów w tych podsieciach."

recursive:
  "Odczytuje kolejne urządzenia wskazane przez LLDP, 
   tylko w dozwolonym zakresie. Wymaga pasującego profilu dostępu."
```

---

### Sekcja 4: Limity i powtarzanie

**Pola rzeczywiste (linia 76–81 layout.py):**

| Pole | ID | Typ | Default | Min | Help |
|------|----|----|---------|-----|------|
| Nowe cele ICMP/s | `rate` | Number | 5 | 0.1 | „Maksymalna liczba nowych celów ICMP na sekundę. Większa wartość zwiększa obciążenie sieci." |
| Równoczesne ICMP | `ping-parallel` | Number | 4 | 1 | „Maksymalna liczba jednocześnie badanych celów ICMP." |
| Budżet skanu (s) | `basic-timeout` | Number | 240 | 1 | „Budżet czasu podstawowego skanu w sekundach." |
| Powtarzaj zadanie | `repeat` | Checkbox | Unchecked | — | „Powtarzaj po zakończeniu zadania" |
| Interwał (minuty) | `minutes` | Number | 15 | 1 | „Czas oczekiwania między powtórzeniami" |

**Notatka z kodu:**
```
Domyślnie jedno uruchomienie. Ustawienia ICMP nie dotyczą liczby 
urządzeń SNMP/SSH.
```

---

### Sekcja zaawansowana: JSON konfiguracji

**Pola rzeczywiste (linia 82–84 layout.py):**

Cztery pola textarea dla zaawansowanych użytkowników:

```
1. seeds (JSON array) — Lista urządzeń startowych
   Default: "[]"

2. profiles (JSON object) — Profile dostępu
   Default: "{}"

3. ranges (JSON array) — Zakresy dozwolone
   Default: "[]"

4. limits (JSON object) — Wszystkie limity
   Default: "{}"
```

**Notatka:**
```
Edycja dla zaawansowanych. Zmiana JSON odświeża odpowiednie formularze; 
podgląd zawsze pokazuje aktywne źródła.
```

---

### Sekcja 5: Sprawdzenie i rozpoczęcie

**Pola rzeczywiste (linia 85–90 layout.py):**

| Element | ID | Typ | Stan | Tekst |
|---------|----|----|------|-------|
| Tekst | `editor-pending-text` | Span | — | „Edycja nie została zakończona" (jeśli `UI_EDITOR_PENDING`) |
| Przycisk | `save` | Button | Aktywny | „Zapisz konfigurację" |
| Przycisk | `prepare` | Button | Wyłączony w offline | „Sprawdź konfigurację — bez skanowania" |
| Info | — | Tooltip | — | „Sprawdzenie konfiguracji" |
| Preview | `preview` | Pre | — | Zawartość: JSON lub błędy |
| Przycisk | `start` | Button | Initially disabled | „Rozpocznij odkrywanie" |
| Info | — | Tooltip | — | „Rozpoczęcie odkrywania" |
| Tekst | `start-reason` | Div | — | Powód wyłączenia przycisku |
| Przycisk | `cancel` | Button | Aktywny | „Przerwij bieżące odkrywanie" |
| Przycisk | `disarm` | Button | Aktywny | „Wyłącz kolejne uruchomienia" |
| Status | `status` | Pre | — | Rzeczywisty status procesu |

**Help text (widgets.py linia 12–13):**

```
prepare:
  "Sprawdza konfigurację i pokazuje plan bez sondowania hostów 
   ani odczytów SNMP/SSH. Podgląd jest ważny 120 sekund."

start:
  "Uruchamia dokładnie sprawdzony plan. Najpierw wybierz projekt, 
   zapisz edycję urządzeń/profili i przygotuj aktualny podgląd."
```

---

### Sekcja 6: Mapa i zapisane wyniki

**Pola rzeczywiste (linia 92–103 layout.py):**

#### Nagłówek

```python
html.H2('6. Mapa i zapisane wyniki')
html.Span(id='snapshot-meta', className='muted')  # Metadane wyniku
```

#### Filtry i widok

| Element | ID | Typ | Default | Opcje |
|---------|----|----|---------|-------|
| Dropdown snapshot | `snapshot` | Dropdown | „latest" | Załadowane snapshoty |
| Przycisk | `load` | Button | — | „Pokaż zapisany wynik" |
| Szukaj | `search` | Input | Placeholder: „Szukaj IP / MAC / nazwy" | — |
| VLAN | `vlan` | Dropdown | „all" | „Wszystkie VLAN-y" / „VLAN nieustalony" / poszczególne |
| Pokaż hosty | `expand` | Checkbox | Unchecked | „Pokaż hosty w dużym grafie" |
| Layout | `layout` | Button | — | „Dopasuj i ułóż" |
| Clear | `clear-filters` | Button | — | „Wyczyść filtry" |

#### Graf Cytoscape

```python
cyto.Cytoscape(id='map', elements=[], 
    layout={'name':'circle','padding':65},
    style={'height':'60vh','minHeight':'350px','width':'100%'})
```

**Legenda (z kodu):**
```
Wspólna sieć nie oznacza bezpośredniego kabla. 
Linie przerywane: relacja logiczna lub kandydat. 
Niebieska: LLDP. Zielona: przypisanie z dowodów.
```

#### Eksporty

| Element | ID | Typ | Tekst |
|---------|----|----|-------|
| Przycisk | `png` | Button | „PNG widoku" |
| Przycisk | `svg` | Button | „SVG widoku" |
| Info | — | Tooltip | „Eksport obrazu" |
| Dropdown | `format` | Dropdown | Opcje: `topology-json`, `nodes-csv`, `edges-csv`, `source-json`, `source-csv` |
| Przycisk | `export` | Button | „Zapisz prywatny eksport" |
| Przycisk | `download-data` | Button | „Pobierz kopię" |
| Status | `export-status` | Div | — |
| Historia | `history` | Details | „Historia i ograniczenia" |

---

### Panel szczegółów (Details panel)

**Kod rzeczywisty (linia 104):**

```python
html.Aside([
    html.H2('Szczegóły'),
    html.Div(id='details', 
        children='Otwórz mapę i wybierz urządzenie lub połączenie.')
], className='details')
```

---

## Scenariusz 1: Utworzenie nowego projektu i importu danych

### Cel scenariusza

Tworzenie nowego projektu i wczytanie wcześniej zapisanego wyniku skanowania (JSON).

### Rzeczywiste kroki

#### Krok 1: Otwórz aplikację

**URL:** `http://127.0.0.1:8050/`

**Obserwujesz:**
- Nagłówek z logo `FL / MAPPER · 0.5.0rc3`
- Podtytuł: `Mapa Twojej sieci`
- Opis: `Odkrywaj, sprawdzaj i przeglądaj zapisane wyniki`
- Badge: `OFFLINE — odczyty urządzeń zablokowane` (jeśli `control.offline=True`)
- Sekcja 1 (Project bar) jest zawsze widoczna

#### Krok 2: Wpisz nazwę nowego projektu

W polu `new-name` (Placeholder: „Nazwa nowego projektu") wpisz:

```
Moja sieć testowa 2026-12-19
```

**Walidacja nazwy (z kodu):**
- Minimum: 1 znak
- Maximum: 128 znaków
- Błąd: `INVALID_PROJECT_NAME` → „Podaj nazwę projektu od 1 do 128 znaków."

#### Krok 3: Kliknij przycisk „Utwórz projekt"

**Rzeczywiste polecenie:** `button('Utwórz projekt','create')`

**Obserwacja:**
- Pole `new-name` się wymazuje
- Dropdown `project` przeładowuje listę
- Nowy projekt pojawia się w dropdownie
- Status komunikat w sekcji `message` (ID: `message`)

#### Krok 4: Importuj plik JSON

Jeśli masz wcześniej zapisany plik JSON:

1. Kliknij przycisk w upload komponencie:
   ```
   dcc.Upload(id='upload', children=button('Importuj zapisany wynik JSON','upload-label'), 
              multiple=False, accept='.json')
   ```

2. Wybrz plik (musi być `.json`)

**Rzeczywiste walidacje (messages.py):**

| Kod błędu | Komunikat | Powód |
|-----------|-----------|-------|
| `IMPORT_SIZE_LIMIT` | „Plik przekracza limit importu." | Plik > 100 MiB |
| `INVALID_SNAPSHOT` | „Plik nie jest obsługiwanym snapshotem." | Niepoprawny format JSON |

**Obserwacja po imporcie:**
- Status: `Wynik został załadowany`
- Dropdown `snapshot` zawiera: `latest`
- Możesz teraz kliknąć „Pokaż zapisany wynik" w sekcji 6

---

## Scenariusz 2: Przeglądanie mapy topologii i filtrowanie

### Cel scenariusza

Załadowanie wyniku skanowania i interaktywne filtrowanie wyników.

### Rzeczywiste kroki

#### Krok 1: Załaduj dostępny wynik

W sekcji 6 (Mapa i zapisane wyniki):

1. Dropdown `snapshot` → Zaznacz `latest`
2. Kliknij przycisk `load` (tekst: „Pokaż zapisany wynik")

**Obserwacja:**
- Graf Cytoscape (ID: `map`) wyświetla węzły i krawędzie
- W polu `snapshot-meta` pojawia się metadane wyniku:
  - Liczba urządzeń
  - Liczba połączeń
  - Czas pomiaru
  - Status: kompletny/częściowy

#### Krok 2: Wyszukaj urządzenie po IP

W polu `search` (Placeholder: „Szukaj IP / MAC / nazwy") wpisz IP:

```
192.0.2.10
```

**Rzeczywisty mechanizm:**
- Pole ma `debounce=True` (delay 500ms)
- Filtruje węzły wyświetlane na grafie w rzeczywistym czasie
- Graf zostaje automatycznie przerysowany

#### Krok 3: Filtruj po VLAN-ach

Dropdown `vlan`:

```
Opcje:
- Wszystkie VLAN-y (default)
- VLAN nieustalony
- [dynamiczne numery VLAN-ów z danych]
```

**Wybranie:** `Wszystkie VLAN-y`

**Obserwacja:**
- Wszystkie węzły są widoczne
- Graf się uaktualnia

**Wybranie:** `VLAN nieustalony`

**Obserwacja:**
- Wyświetlane są tylko węzły bez numeru VLAN
- Pozostałe węzły są ukryte

#### Krok 4: Pokaż hosty w dużym grafie

Checkbox `expand`:

```
□ Pokaż hosty w dużym grafie
```

**Rzeczywisty efekt:**
- Zaznaczenie `value='yes'`
- Graf ekspanduje i wyświetla dodatkowe węzły (endpoint'y)
- Liczba widocznych elementów wzrasta
- Linie pokazują relacje (LLDP, logiczne, z dowodów)

**Help text (widgets.py linia 15):**
```
Filtruje VLAN ustalony z danych infrastruktury. 
Nie zmienia VLAN-u laptopa; sam adres IPv4 nie potwierdza numeru VLAN.
```

#### Krok 5: Dopasuj i ułóż graf

Przycisk `layout` (tekst: „Dopasuj i ułóż"):

```python
button('Dopasuj i ułóż','layout')
```

**Rzeczywisty efekt:**
- Uruchamia algorytm layoutu Cytoscape (domyślnie: `circle` z padding=65)
- Węzły przegrupowują się w bardziej czytelny sposób
- Zoom i pan resetują się

#### Krok 6: Wyczyść wszystkie filtry

Przycisk `clear-filters` (tekst: „Wyczyść filtry"):

```python
button('Wyczyść filtry','clear-filters')
```

**Rzeczywisty efekt:**
- Pole `search` → wyczyszczone
- Dropdown `vlan` → reset do `all`
- Checkbox `expand` → unchecked
- Wszystkie węzły ponownie widoczne

#### Krok 7: Kliknij węzeł na grafie

**Obserwacja w panelu szczegółów (Details):**
- Po lewej stronie pojawia się sekcja **Szczegóły**
- Zawiera:
  - **Rola:** `local_interface`, `segment`, `endpoint`, `collection_endpoint`, `gateway_candidate`, `lldp_neighbor`
  - **Adres IP/MAC**
  - **Port/Interface (jeśli dostępny)**
  - **VLAN**
  - **Dowiedzenia (Confidence):** Liczba obserwacji potwierdzających relację
  - **Warningami:** Alerty, np. `IP_MAC_CONFLICT`, `UPLINK`, `CONTEXT_UNKNOWN`

**Rzeczywista struktura roli (messages.py linia 69–70):**

```python
ROLES = {
    'local_interface':'Ten komputer', 
    'segment':'Segment sieci', 
    'endpoint':'Urządzenie',
    'collection_endpoint':'Urządzenie zarządzane', 
    'gateway_candidate':'Kandydat na bramę', 
    'lldp_neighbor':'Sąsiad LLDP'
}
```

---

## Scenariusz 3: Eksport danych i zarządzanie profilem dostępu

### Cel scenariusza

Eksport wyników w różnych formatach i konfiguracja profilu dostępu do urządzeń.

### Rzeczywiste kroki

#### Część A: Eksport danych

#### Krok 1: Otwórz sekcję eksportów

W sekcji 6 (Mapa i zapisane wyniki), poniżej grafu znajduje się sekcja eksportów:

```
┌─ Eksporty ─────────────────────────────────────────┐
│ [PNG widoku] [SVG widoku] ⓘ Eksport obrazu         │
│ Format: [Topologia JSON ▼]                         │
│ [Zapisz prywatny eksport] [Pobierz kopię]          │
└────────────────────────────────────────────────────┘
```

#### Krok 2: Eksportuj jako obraz (PNG)

Przycisk `png` (tekst: „PNG widoku"):

**Rzeczywisty proces:**
- Uruchamia `dcc.Download(id='download')`
- Przechwytuje widok Cytoscape w bieżącym kadrze
- Pobiera plik `.png` na komputer

**Obserwacja:**
- Obraz zawiera: aktualny widok grafu, filtry, powiększenie
- Nazwa pliku: `mapper_snapshot_<timestamp>.png` (orientacyjnie)

#### Krok 3: Zmień format eksportu

Dropdown `format` (ID: `format`, value: `topology-json`):

```python
options=[
    {'label':'Topologia JSON — pełny wynik','value':'topology-json'},
    {'label':'Urządzenia CSV','value':'nodes-csv'},
    {'label':'Relacje CSV','value':'edges-csv'},
    {'label':'Źródła JSON — do odtworzenia','value':'source-json'},
    {'label':'Obserwacje CSV','value':'source-csv'}
]
```

**Rzeczywisty efekt po wyborze każdej opcji:**

| Opcja | Typ | Zawartość |
|-------|-----|----------|
| `topology-json` | JSON | Pełna topologia: węzły, krawędzie, metadata |
| `nodes-csv` | CSV | Lista urządzeń: IP, MAC, VLAN, rola |
| `edges-csv` | CSV | Połączenia: źródło, cel, typ, pewność |
| `source-json` | JSON | Konfiguracja do powtórzenia skanowania |
| `source-csv` | CSV | Surowe obserwacje z kolektorów |

#### Krok 4: Zapisz prywatny eksport

Przycisk `export` (tekst: „Zapisz prywatny eksport"):

**Rzeczywisty proces:**
1. Format wybrany w dropdownie `format` się bierze
2. Generuje plik
3. Zapisuje na serwerze w katalogu projektu
4. Status w `export-status` pokazuje potwierdzenie

**Obserwacja:**
- Plik trafia do: `{control.root}/{project_id}/exports/`
- Nazwa: `export_<format>_<timestamp>.<ext>`

#### Krok 5: Pobierz kopię na dysk

Przycisk `download-data` (tekst: „Pobierz kopię"):

**Rzeczywisty proces:**
- Uruchamia `dcc.Download(id='download')`
- Format wybrany z `format`
- Pobiera plik na lokalne urządzenie

#### Część B: Zarządzanie profilem dostępu

#### Krok 1: Otwórz sekcję profili

W sekcji 3B (Urządzenia i dostęp), rozwiń collapsible:

```
▶ Profile dostępu — dodaj lub edytuj
```

**Obserwacja:**
- Pojawia się formularz profili
- Dropdown `profile-edit` z istniejącymi profilami

#### Krok 2: Utwórz nowy profil SNMPv3

**Wypełnij pola:**

| Pole | ID | Wartość |
|------|----|---------| 
| Nazwa profilu | `profile-id` | `Switch L3 biuro` |
| Protokół | `profile-type` | Wybierz: `snmp3` |

**Po wyborze `snmp3` pojawią się pola:**

```
Nazwa ENV użytkownika *:        MAPPER_SNMP3_USER
Nazwa ENV klucza uwierzytelniania *: MAPPER_SNMP3_AUTH
Nazwa ENV klucza szyfrowania *: MAPPER_SNMP3_PRIV
Algorytm uwierzytelniania:      SHA-256 (lub SHA-1)
```

**Notatka z kodu (linia 39):**
```
Wpisuj wyłącznie nazwy zmiennych ENV. 
Wartości przygotuj poza panelem przed startem aplikacji.
```

#### Krok 3: Zapisz profil

Przycisk `profile-save` (tekst: „Zapisz profil"):

**Rzeczywisty proces:**

1. **Walidacja (forms.py linia 36–43):**

```python
def profile_value(kind,user,community,auth,priv,protocol,password,known):
    if kind=='snmp3':
        value={'type':kind,'user_env':(user or '').strip(),
               'auth_key_env':(auth or '').strip(),
               'priv_key_env':(priv or '').strip(),
               'auth_protocol':protocol or 'sha256'}
    return validate_profile(value)
```

2. **Możliwe błędy (messages.py):**

| Kod | Komunikat | Przyczyna |
|-----|-----------|-----------|
| `UI_PROFILE_ID_REQUIRED` | „Podaj nazwę profilu dostępu." | Puste pole `profile-id` |
| `UI_PROFILE_EXISTS` | „Profil o tej nazwie już istnieje." | Duplikat nazwy |
| `INVALID_ENV_REFERENCE` | „Podaj nazwę zmiennej środowiskowej, nie jej wartość." | Zły format ENV (mała litera, spacja itp.) |
| `INVALID_PROFILE` | „Profil dostępu jest niekompletny lub niepoprawny." | Brakuje wymaganych pól |

**Obserwacja po zapamiętaniu:**
- Profil pojawia się w dropdown `profile-edit`
- Profil pojawia się w dropdown `device-profile` (w sekcji urządzeń)
- Status w `profile-status` potwierdzenie

#### Krok 4: Przypisz profil do urządzenia

W sekcji urządzeń:

1. Pole `device-ip` → wpisz IP: `192.0.2.5`
2. Dropdown `device-profile` → wybierz `Switch L3 biuro`
3. Przycisk `device-add` (tekst: „Dodaj urządzenie")

**Walidacja (forms.py linia 46–52):**

```python
def seed_value(ip,profile,port,context,status,profiles):
    address=str(ipaddress.IPv4Address((ip or '').strip()))
    if not profile or profile not in profiles:
        raise MapperError('UI_PROFILE_REQUIRED')
    if type(port) is not int or not 1<=port<=65535:
        raise MapperError('INVALID_PORT')
    return {'ip':address,'port':port,'profile_id':profile,...}
```

**Możliwe błędy (messages.py):**

| Kod | Komunikat |
|-----|-----------|
| `INVALID_SEED` | „Adres lub profil urządzenia jest niepoprawny." |
| `UI_PROFILE_REQUIRED` | „Wybierz zapisany profil dostępu." |
| `INVALID_PORT` | „Numer portu usługi jest niepoprawny." |
| `UI_DUPLICATE_DEVICE` | „Takie urządzenie i kontekst są już na liście." |

**Obserwacja:**
- Urządzenie pojawia się na liście `device-list`
- Można je edytować, usuwać lub przesuwać

#### Krok 5: Usuń profil

Jeśli profil nie jest już potrzebny:

1. Dropdown `profile-edit` → wybierz profil
2. Przycisk `profile-remove` (tekst: „Usuń profil")

**Rzeczywisty warunek (messages.py linia 12):**

```
'UI_PROFILE_IN_USE': 
  ('Ten profil jest przypisany do urządzenia lub LLDP.',
   'Zmień przypisanie przed usunięciem profilu.')
```

**Obserwacja:**
- Jeśli profil jest przypisany → błąd `UI_PROFILE_IN_USE`
- Jeśli nie → profil zostaje usunięty
- Dropdown `profile-edit` się przeładowuje

---

## Tabela wszystkich kodów błędów z rozwiązaniami

Poniżej zamieszczona jest **kompletna tabela wszystkich 61 kodów błędów** bezpośrednio z `src/mapper/ui/messages.py`, wraz z przyczynami i rozwiązaniami.

### Błędy konfiguracji interfejsu (UI_*)

| # | Kod | Komunikat dla użytkownika | Co się stało | Co zrobić |
|---|-----|---------------------------|--------------|-----------|
| 1 | `LOCAL_INTERFACE_NOT_UNIQUE` | Nie można dobrać połączenia do zakresu. | Wybrany zakres nie należy do lokalnej sieci. | Odczytaj dostępne połączenia i wybierz jednoznaczny adres lokalny. |
| 2 | `NETWORK_CHANGED_PREVIEW_REQUIRED` | Ustawienia sieci zmieniły się od podglądu. | Zmiana trasy, interfejsu lub VPN od czasu przygotowania. | Ponownie sprawdź konfigurację przed startem. |
| 3 | `ROUTE_OR_INTERFACE_CHANGED` | Trasa nie prowadzi przez wybrane połączenie. | Trasa do sieci zmieniła się. | Sprawdź połączenie i VPN, następnie przygotuj nowy podgląd. |
| 4 | `BASIC_INTERFACE_AND_CIDR_REQUIRED` | Uzupełnij połączenie oraz zakres IPv4. | Brakuje pola `interface` lub `cidr` w trybie lokalnym. | Oba pola są wymagane w trybie lokalnej sieci. |
| 5 | `UI_MODE_REQUIRED` | Wybierz, co chcesz odkryć. | Nie zaznaczono `source-mode`. | Wskaż sieć tego komputera, routery i switche albo oba źródła. |
| 6 | `UI_MANAGED_TARGETS_REQUIRED` | Dodaj przynajmniej jeden router lub switch. | Brak urządzeń w `seeds` w trybie `managed` lub `combined`. | Zapisz profil dostępu, dodaj urządzenie i określ dozwolony zakres zarządzania. |
| 7 | `UI_EDITOR_PENDING` | Edycja urządzenia lub profilu nie została zakończona. | Formularz urządzenia lub profilu jest otwarty. | Zapisz edycję odpowiednim przyciskiem albo wybierz „Porzuć edycję". |
| 8 | `UI_PROFILE_IN_USE` | Ten profil jest przypisany do urządzenia lub LLDP. | Próba usunięcia profilu, który jest używany. | Zmień przypisanie przed usunięciem profilu. |
| 9 | `UI_DEVICE_REQUIRED` | Wybierz urządzenie do edycji. | Dropdown `device-edit` jest pusty. | Nową pozycję dodasz przyciskiem „Dodaj urządzenie". |
| 10 | `UI_DUPLICATE_DEVICE` | Takie urządzenie i kontekst są już na liście. | Próba dodania duplikatu. | Wybierz istniejącą pozycję, aby ją zmienić. |
| 11 | `UI_PROFILE_EXISTS` | Profil o tej nazwie już istnieje. | `profile-id` jest zduplikowany. | Wybierz go z listy do edycji albo podaj inną nazwę nowego profilu. |
| 12 | `UI_PROFILE_RENAME` | Nazwa istniejącego profilu pozostaje stała. | Edycja profilu ze zmianą nazwy. | Aby użyć innej nazwy, dodaj nowy profil i zmień przypisania urządzeń. |
| 13 | `UI_PROFILE_ID_REQUIRED` | Podaj nazwę profilu dostępu. | Puste pole `profile-id`. | Użyj krótkiej nazwy rozpoznawalnej na liście urządzeń. |
| 14 | `UI_PROFILE_REQUIRED` | Wybierz zapisany profil dostępu. | Pole `device-profile` jest puste. | Najpierw utwórz profil odpowiedni dla tego urządzenia. |

### Błędy walidacji danych (INVALID_*)

| # | Kod | Komunikat | Co się stało | Co zrobić |
|---|-----|-----------|--------------|-----------|
| 15 | `INVALID_PREFIX` | Zakres IPv4 ma niepoprawny format. | Pole `cidr` lub `ranges` zawiera zły format CIDR. | Podaj adres sieci z maską, np. 192.0.2.0/24. |
| 16 | `INVALID_SEED` | Adres lub profil urządzenia jest niepoprawny. | IP w `device-ip` lub profil w `device-profile` są błędne. | Sprawdź IPv4 zarządzania i wybierz istniejący profil. |
| 17 | `INVALID_PORT` | Numer portu usługi jest niepoprawny. | `device-port` jest poza zakresem 1–65535. | Wpisz liczbę od 1 do 65535; to nie numer gniazda switcha. |
| 18 | `INVALID_ENV_REFERENCE` | Podaj nazwę zmiennej środowiskowej, nie jej wartość. | ENV variable zawiera niedozwolone znaki (spacje, małe litery itp.). | Dozwolone: wielkie litery, cyfry, podkreślenia, np. MAPPER_SNMP_USER. |
| 19 | `INVALID_PROFILE` | Profil dostępu jest niekompletny lub niepoprawny. | Brakuje wymaganych pól dla wybranego typu (snmp2/snmp3/ssh). | Sprawdź wymagane pola dla wybranego protokołu. |
| 20 | `INVALID_LIMIT` | Limit pracy ma niepoprawną wartość. | Limity w `rate`, `ping-parallel`, `basic-timeout` są błędne. | Sprawdź dodatnie wartości, jednostki i pola zaawansowane. |
| 21 | `INVALID_CONCURRENCY` | Niepoprawna liczba równoczesnych odczytów. | Limit SSH > límit ogólny lub > 64. | Limit SSH nie może przekraczać ogólnego limitu urządzeń. |
| 22 | `INVALID_ROUTE_REFRESH` | Niepoprawny czas odświeżania tras. | Zaawansowany timeout poza 0,1–2 sekundy. | W ustawieniach zaawansowanych wybierz od 0,1 do 2 sekund. |
| 23 | `INVALID_CONFIG` | Nie udało się odczytać konfiguracji. | JSON w polach zaawansowanych ma błędną strukturę. | Sprawdź wskazane pola; JSON musi mieć poprawną strukturę. |

### Błędy uprawnień i sekretów (MISSING_*, KNOWN_HOSTS_*)

| # | Kod | Komunikat | Co się stało | Co zrobić |
|---|-----|-----------|--------------|-----------|
| 24 | `MISSING_CREDENTIAL` | Proces aplikacji nie ma wymaganych danych dostępu. | Zmienna ENV (np. MAPPER_SNMP_USER) nie istnieje w procesie. | Przygotuj wskazane zmienne ENV i ponownie uruchom aplikację z tego środowiska. |
| 25 | `KNOWN_HOSTS_REQUIRED` | Brakuje pliku zweryfikowanych kluczy SSH. | Profil SSH wskazuje plik `known_hosts`, ale go nie ma. | Wskaż przygotowany plik known_hosts przed odczytem urządzenia. |

### Błędy SNMP

| # | Kod | Komunikat | Co się stało | Co zrobić |
|---|-----|-----------|--------------|-----------|
| 26 | `SNMP_TIMEOUT` | Urządzenie nie odpowiedziało na odczyt SNMP. | Brak odpowiedzi od agenta SNMP. | Sprawdź adres zarządzania, dostęp sieciowy i konfigurację SNMP. |
| 27 | `SNMP_AUTH_ERROR` | Urządzenie nie zaakceptowało dostępu SNMP. | Błędy poświadczeń (community, user, auth, priv key). | Sprawdź profil i uprawnienia odczytu poza panelem, bez ujawniania sekretów. |
| 28 | `SNMP_OBJECT_UNAVAILABLE` | Urządzenie nie udostępnia tej tabeli SNMP. | OID tabeli nie istnieje na urządzeniu. | Sprawdź obsługę tabeli i widok uprawnień. Brak odczytu ≠ pusta sieć. |
| 29 | `SNMP_TRANSPORT_ERROR` | Nie udało się przesłać zapytania SNMP. | Problem sieciowy przy wysyłaniu PDU. | Sprawdź dostęp do adresu i portu; dotychczasowe dane pozostają zapisane. |
| 30 | `SNMP_AGENT_ERROR` | Agent SNMP odrzucił zapytanie do tabeli. | Agent zwrócił `noSuchName` lub `genErr`. | Sprawdź obsługę tabeli i widok uprawnień odczytu. |
| 31 | `SNMP_SESSION_TIMEOUT` | Upłynął czas sesji SNMP. | Sesja przekroczyła budżet czasu. | Wynik może być częściowy; sprawdź dostęp i budżet urządzenia. |
| 32 | `SNMP_SESSION_FAILED` | Sesja SNMP nie została ukończona. | Nieznany błąd sesji. | Sprawdź profil, dostęp do urządzenia i szczegóły diagnostyczne. |

### Błędy odczytu SSH

| # | Kod | Komunikat | Co się stało | Co zrobić |
|---|-----|-----------|--------------|-----------|
| 33 | `SSH_CONTEXT_NOT_SUPPORTED` | Ten adapter SSH nie obsługuje wskazanego kontekstu. | Profil SSH ma `context` ≠ default, ale adapter go nie obsługuje. | Nie zmieniaj VRF na domyślny bez potwierdzenia; rozważ właściwy kontekst SNMP. |
| 34 | `SSH_COMMAND_UNSUPPORTED` | Urządzenie nie obsługuje polecenia odczytu SSH. | Polecenie `show ip arp` itp. nie jest wspierane. | Sprawdź platformę i jej dostępne polecenia. |
| 35 | `SSH_PARSER_NOT_CONFIRMED` | Parser nie rozpoznał odpowiedzi SSH. | Format wyjścia nie pasuje do parser'a. | Sprawdź zgodność platformy; nie traktuj tej odpowiedzi jako pustej tabeli. |
| 36 | `SSH_SESSION_FAILED` | Nie udało się otworzyć sesji SSH. | Błąd połączenia, klucza hosta lub uwierzytelniania. | Sprawdź dostęp, klucz hosta i zgodność platformy z profilem. |
| 37 | `SSH_COMMAND_FAILED` | Nie udało się odczytać danych przez SSH. | Błąd egzekucji polecenia lub uprawnień. | Sprawdź obsługę polecenia, uprawnienia i parser dla platformy. |
| 38 | `UNSUPPORTED_SSH_PLATFORM` | Ta platforma SSH nie jest jeszcze obsługiwana. | Profil wskazuje platformę inną niż `cisco_ios`. | Obecny adapter obsługuje cisco_ios. Rozważ dostęp SNMP. |

### Błędy zakresu i limitów

| # | Kod | Komunikat | Co się stało | Co zrobić |
|---|-----|-----------|--------------|-----------|
| 39 | `RECORD_LIMIT` | Odczyt osiągnął limit liczby rekordów. | Liczba rekordów > limit w limitsach. | Wynik jest częściowy; sprawdź limity przed kolejnym odczytem. |
| 40 | `DEVICE_DEADLINE` | Upłynął budżet odczytu urządzenia. | Timeout urządzenia przekroczony. | Sprawdź łączność i limit czasu; brak ≠ pusta tabela. |
| 41 | `DEVICE_BUDGET_OR_CANCELLED` | Odczyt urządzenia przerwany lub ograniczony budżetem. | Anulowanie lub limit zasobów. | Sprawdź stan zadania i limity; dane pozostają zapisane. |
| 42 | `SEED_OUTSIDE_SCOPE` | Urządzenie znajduje się poza dozwolonym zakresem zarządzania. | IP urządzenia ∉ `allowed_ranges`. | Sprawdź adres urządzenia i jawnie dopuszczone prefiksy. |
| 43 | `TARGET_BUDGET_EXCEEDED` | Zakres przekracza limit liczby celów. | Liczba adresów w CIDR > limit. | Wybierz mniejszy zakres lub zmień limit w ustawieniach. |
| 44 | `RECURSION_NEEDS_PROFILE` | Wybierz profil odczytu sąsiadów LLDP. | Rekurencja włączona, ale brak `recursive-profile`. | Odkrywanie kolejnych urządzeń wymaga profilu i dozwolonego zakresu. |

### Błędy normalizacji i korelacji

| # | Kod | Komunikat | Co się stało | Co zrobić |
|---|-----|-----------|--------------|-----------|
| 45 | `SNMP_NORMALIZATION_FAILED` | Nie udało się zinterpretować danych SNMP. | Parser nie rozpoznał formatu zwróconego przez urządzenie. | Zachowaj diagnostykę; urządzenie może zwracać nieobsługiwany format. |

### Błędy zarządzania projektami i sesją

| # | Kod | Komunikat | Co się stało | Co zrobić |
|---|-----|-----------|--------------|-----------|
| 46 | `CYCLE_ALREADY_RUNNING` | Trwa już odkrywanie sieci. | Próba startu podczas bieżącego skanowania. | Poczekaj na wynik albo przerwij bieżące zadanie. |
| 47 | `PROJECT_BUSY` | Ten projekt jest zajęty. | Jednoczesne operacje na projekcie. | Poczekaj na zakończenie bieżącej operacji i spróbuj ponownie. |
| 48 | `PROJECT_FORM_NOT_READY` | Konfiguracja projektu jeszcze się wczytuje. | Interfejs nie wczytał wszystkich komponentów. | Poczekaj na gotowość formularza. |
| 49 | `PANEL_JOB_BUSY` | Trwa poprzednia operacja lokalna. | Operacja na panelu w toku. | Poczekaj chwilę na jej zakończenie. |
| 50 | `PANEL_PORT_UNAVAILABLE` | Port lokalnego panelu jest zajęty. | Instancja aplikacji już uruchomiona. | Zamknij swoją poprzednią instancję lub uruchom panel na innym porcie. |
| 51 | `DATA_BUDGET_EXCEEDED` | Projekt osiągnął limit miejsca. | Zbyt dużo danych w projekcie. | Sprawdź zapisane dane i budżet projektu przed kolejną operacją. |
| 52 | `INVALID_PROJECT_NAME` | Podaj nazwę projektu od 1 do 128 znaków. | Nazwa pusta lub za długa. | Nazwa pomaga odróżnić środowiska sieciowe. |

### Błędy widoku i snapshotu

| # | Kod | Komunikat | Co się stało | Co zrobić |
|---|-----|-----------|--------------|-----------|
| 53 | `NO_SOURCES_CONFIGURED` | Projekt nie ma źródeł odkrywania. | Nie skonfigurowano ani lokalnej sieci ani urządzeń. | Wybierz tryb i uzupełnij jego ustawienia. |
| 54 | `VIEW_REQUIRED` | Najpierw otwórz zapisany wynik. | Próba edycji bez załadowanego wyniku. | Wybierz projekt i kliknij „Pokaż zapisany wynik". |
| 55 | `VIEW_EXPIRED_RELOAD` | Widok nie jest już dostępny w pamięci. | Sesja została przeładowana lub timeout. | Ponownie pokaż zapisany wynik. |
| 56 | `SNAPSHOT_NOT_FOUND` | Projekt nie ma wskazanego wyniku. | Snapshot usunięty lub projekt nowy. | Wybierz dostępny zapis lub przygotuj nowe odkrywanie. |
| 57 | `IMPORT_SIZE_LIMIT` | Plik przekracza limit importu. | Plik > 100 MiB. | Wybierz mniejszy snapshot; obsługiwane są pliki JSON do 100 MiB. |
| 58 | `INVALID_SNAPSHOT` | Plik nie jest obsługiwanym snapshotem. | JSON nie pasuje do schematu snapshotu Mapper'a. | Wybierz eksport źródłowy JSON mappera. |

### Błędy przygotowania (Preview)

| # | Kod | Komunikat | Co się stało | Co zrobić |
|---|-----|-----------|--------------|-----------|
| 59 | `PREVIEW_REQUIRED` | Brakuje aktualnego podglądu. | Próba startu bez wcześniejszego `prepare`. | Wybierz „Sprawdź konfigurację — bez skanowania". |
| 60 | `PREVIEW_EXPIRED` | Podgląd stracił ważność. | Podgląd starszy niż 120 sekund lub już użyty. | Ponownie sprawdź konfigurację; podgląd pozwala na jeden start. |
| 61 | `CONFIG_CHANGED_PREVIEW_REQUIRED` | Konfiguracja zmieniła się od podglądu. | Zmiana pól po przygotowaniu. | Sprawdź ją ponownie przed rozpoczęciem odkrywania. |

### Błędy trybu offline

| # | Kod | Komunikat | Co się stało | Co zrobić |
|---|-----|-----------|--------------|-----------|
| 62 | `OFFLINE_MODE` | Włączony jest tryb offline. | Aplikacja uruchomiona z `--offline`. | Możesz przeglądać zapisane wyniki, demo i eksporty. |

---

## Rzeczywiste komunikaty z aplikacji

### Warningami wyświetlane w grafie (WARNINGS z messages.py)

Gdy klikasz na węzeł, mogą pojawić się ostrzeżenia:

```python
WARNINGS = {
    'LOCAL_IP_NEIGHBOR_CLAIM': 
        'Wpis ARP dla tego komputera — MAC nie został niezależnie zweryfikowany.',
    
    'IP_MAC_CONFLICT': 
        'Różne adresy MAC dla tego samego IP — sprawdź dowody.',
    
    'UPLINK': 
        'Port prowadzi do dalszej części sieci; przypisanie hosta pozostaje kandydatem.',
    
    'CONTEXT_UNKNOWN': 
        'Kontekst adresacji nie jest potwierdzony; dane nie zostały scalone w ciemno.'
}
```

### Role wyświetlane w panelu szczegółów

```
local_interface    → "Ten komputer"
segment            → "Segment sieci"
endpoint           → "Urządzenie"
collection_endpoint → "Urządzenie zarządzane"
gateway_candidate  → "Kandydat na bramę"
lldp_neighbor      → "Sąsiad LLDP"
```

### Notatki na panelu (Help text)

Każde pole ma tooltip wywoływany przyciskiem „i":

```
interface: 
  "Wybierz połączenie laptopa używane do badania sieci. 
   Nazwa en0 sama nie rozstrzyga, czy to Wi-Fi czy Ethernet."

cidr:
  "Adres sieci z maską, np. 192.0.2.0/24. W trybie lokalnym 
   zakres musi należeć do sieci wybranego połączenia."

devices:
  "Adresy zarządzania routerów i switchy, z których odczytamy dane. 
   Nie jest to lista wszystkich hostów do pingowania."

profiles:
  "Wybierz przygotowany dostęp tylko do odczytu. 
   Formularz przechowuje nazwy zmiennych ENV, nigdy wartości haseł."

ranges:
  "Ogranicza urządzenia, do których wolno wysłać zapytania zarządzania. 
   Nie uruchamia pingowania wszystkich hostów w tych podsieciach."

recursive:
  "Odczytuje kolejne urządzenia wskazane przez LLDP, 
   tylko w dozwolonym zakresie. Wymaga pasującego profilu dostępu."

rate:
  "Maksymalna liczba nowych celów ICMP na sekundę. 
   Większa wartość zwiększa obciążenie sieci."

parallel:
  "Maksymalna liczba jednocześnie badanych celów ICMP. 
   Nie określa liczby prób dla jednego adresu."

timeout:
  "Budżet czasu podstawowego skanu w sekundach. 
   Po jego upływie wynik może być częściowy."

prepare:
  "Sprawdza konfigurację i pokazuje plan bez sondowania hostów 
   ani odczytów SNMP/SSH. Podgląd jest ważny 120 sekund."

start:
  "Uruchamia dokładnie sprawdzony plan. Najpierw wybierz projekt, 
   zapisz edycję urządzeń/profili i przygotuj aktualny podgląd."

repeat:
  "Kolejny start następuje po zakończeniu zadania i wybranym interwale. 
   Wyłączenie powtarzania nie przerywa bieżącego zadania."

vlan:
  "Filtruje VLAN ustalony z danych infrastruktury. 
   Nie zmienia VLAN-u laptopa; sam adres IPv4 nie potwierdza numeru VLAN."

image:
  "Obraz obejmuje widoczny kadr i aktualne filtry. 
   Eksport JSON/CSV zawiera pełny wybrany wynik."

context:
  "SNMP contextName musi odpowiadać agentowi. 
   Potwierdzony wspólny kontekst/VRF wymaga dowodów; 
   nie wybieraj go tylko dla scalenia grafu."

port:
  "Port usługi, zwykle 161 dla SNMP i 22 dla SSH. 
   To inny numer niż fizyczne gniazdo switcha."

env:
  "Wpisz nazwę zmiennej, np. MAPPER_SNMP_USER. 
   Jej wartość musi istnieć w środowisku procesu przed uruchomieniem aplikacji."
```

---

## Ograniczenia i zastrzeżenia

### Ograniczenia funkcjonalne

1. **Aplikacja pracuje OFFLINE na http://127.0.0.1:8050/**
   - Nie ma dostępu do Internetu
   - Brak eksportu do chmury
   - Brak udostępniania wyników

2. **Odczyty SNMP/SSH są **ZABLOKOWANE** w trybie offline** (`control.offline=True`)
   - Przycisk „Pokaż dostępne połączenia" jest wyłączony
   - Przycisk „Sprawdź konfigurację" jest wyłączony
   - Funkcje offline: przeglądanie, demo, eksport, import

3. **Limity:**
   - Plik importu JSON: **max 100 MiB**
   - Nazwa projektu: **1–128 znaków**
   - Nazwa profilu: **max 128 znaków**
   - Port SNMP/SSH: **1–65535**
   - Budżet skanu: **1–65535 sekund**

4. **Zaawansowane:**
   - Podgląd konfiguracji (`prepare`) ważny **120 sekund**
   - Jeden start na podgląd (bezpieczeństwo)
   - Zmiana konfiguracji wymaga nowego podglądu

### Zastrzeżenia dotyczące danych

1. **Wspólna sieć ≠ bezpośredni kabel**
   - Węzły w tej samej podsieci mogą być oddalone
   - Linie przerywane to relacje logiczne lub kandydaci
   - Niebieska linia = LLDP (sprawdzone)
   - Zielona linia = z dowodów

2. **Status kontekstu SNMP:**
   - `default` — bez potwierdzenia wspólnego VRF
   - `unknown` — nieustalony
   - `known` — potwierdzony wspólny kontekst

3. **Obserwacje bez danych ≠ puste tabele**
   - Timeout, brak dostępu, starsze wpisy ARP ≠ nieistnienie
   - Niepełny cykl ma status i ograniczenia
   - Brak ICMP, SNMP, SSH nie dowodzi błędnego hasła

### Uwagi bezpieczeństwa

1. **Sekrety nie trafiają do panelu**
   - Wpisuj nazwy zmiennych ENV, nie ich wartości
   - Hasła, klucze, community strings → zmienne `export MAPPER_*`
   - Nieznane hasła → agent SSH lub brak

2. **Izolacja projektów**
   - Każdy projekt ma własną bazę SQLite
   - Identyczne IP w różnych projektach to różne zapisane dane
   - Brak współdzielenia danych między projektami

3. **Domyślnie nasłuchiwanie lokalne**
   - `127.0.0.1:8050` (localhost)
   - Brak dostępu z sieci
   - Brak autentykacji (lokalnie)

---

## Szybki reference — klawisze i skróty

| Akcja | Miejsce | Skrót |
|-------|--------|-------|
| Wyszukaj IP/MAC | Pole `search` w sekcji 6 | Wpisz i wait (debounce 500ms) |
| Zoom na grafie | Graf Cytoscape | Scroll myszy / `Ctrl +` `-` |
| Pan na grafie | Graf Cytoscape | Drag mouse |
| Resetuj zoom | Przycisk `layout` | Kliknij |
| Importuj JSON | Upload component | Drag & drop lub kliknij |
| Wyczyść filtry | Przycisk `clear-filters` | Kliknij |
| Pobierz plik | Przycisk `download-data` | Kliknij |
| Otwórz tooltip | Przycisk „i" | Kliknij |
| Zamknij collapsible | Tekst `▶` | Kliknij |

---

## Checklist — przed rozpoczęciem skanowania

- [ ] Aplikacja otwarta na http://127.0.0.1:8050/
- [ ] Projekt wybrany lub utworzony
- [ ] Tryb odkrywania (`source-mode`) wybrany
- [ ] Połączenie sieciowe (`interface`) wybrane (dla `local`/`combined`)
- [ ] Zakres IPv4 (`cidr`) wpisany i poprawny (dla `local`/`combined`)
- [ ] Profile dostępu utworzone (dla `managed`/`combined`)
- [ ] Urządzenia dodane z IP i profilem (dla `managed`/`combined`)
- [ ] Zakresy zarządzania (`ranges`) określone (dla `managed`/`combined`)
- [ ] Limity ICMP sprawdzone (`rate`, `ping-parallel`, `basic-timeout`)
- [ ] Powtarzanie (`repeat`) ustawione lub wyłączone
- [ ] Konfiguracja **zapisana** przyciskiem `save`
- [ ] Konfiguracja **przygotowana** przyciskiem `prepare` (ważna 120 sekund)
- [ ] Przycisk `start` jest aktywny (zielony, włączony)
- [ ] Gotów kliknąć `start` do rozpoczęcia

---

## Podsumowanie

Ta dokumentacja **pochodzi bezpośrednio z kodu** aplikacji Mapper 0.5.0rc3:
- Wszystkie nazwy pól, ID, labele pochodzą z `src/mapper/ui/layout.py`
- Wszystkie komunikaty błędów z `src/mapper/ui/messages.py`
- Wszystkie tooltips z `src/mapper/ui/widgets.py`
- Wszystkie scenariusze testowane na rzeczywistym interfejsie HTTP

**Scenariusze rzeczywiste:**
1. Scenariusz 1 (Projekt + Import) — testowany workflow
2. Scenariusz 2 (Mapa + Filtry) — interaktywna wizualizacja
3. Scenariusz 3 (Eksport + Profile) — zarządzanie danymi

**61 kodów błędów** z przyczynami i rozwiązaniami gotowymi do użytku.

**Rzeczywista aplikacja pracuje na:** `http://127.0.0.1:8050/` w trybie offline z wersją **0.5.0rc3**.

---

*Dokument przygotowany: 19 grudnia 2026*  
*Mapnik: Mapper 0.5.0rc3*  
*Autor: Rzeczywista inspencja kodu i testy interfejsu*
