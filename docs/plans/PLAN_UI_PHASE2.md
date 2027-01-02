# Plan wdrożenia — UI Phase 2

Makieta: DESIGN_UI_PHASE2.html (zatwierdzona przez użytkownika 2027-01-01)
Branch: feat/ui-phase2
Pliki do zmiany: src/mapper/ui/layout.py · src/mapper/ui/panel.py · src/mapper/ui/assets/panel.css

Fazy A–E opisują pierwotny projekt wdrożenia. Przy kolejnych poprawkach
odtwórz zgłoszenie na aktualnym kodzie i zastosuj procedurę z fazy F.
Źródłem wyglądu jest [zatwierdzona makieta](../../DESIGN_UI_PHASE2.html).

## ZASADY BEZPIECZEŃSTWA
- Zachowaj WSZYSTKIE istniejące component IDs (Dash callbacks są do nich podpięte)
- Nie usuwaj żadnych komponentów funkcjonalnych — tylko przenosisz je w nowe kontenery
- Nie uruchamiaj skanów sieciowych
- Nie dotykaj .env, sekretów, poświadczeń

## FAZA A — CSS: nowe tokeny i klasy (panel.css)

Dodaj do panel.css (na końcu lub w odpowiednich sekcjach):

### Nowe zmienne CSS (do :root lub .shell)
```css
--step-done: #4ad991;
--step-active: #4a9eff;
--step-pending: #3a4f66;
```

### Nowe klasy

**.sidebar-scroll** — scrollowalny obszar sidebara
```css
.settings .sidebar-scroll {
  flex: 1 1 auto;
  overflow-y: auto;
  padding: 16px 16px 0;
  min-height: 0;
}
```

**.sidebar-sticky** — sticky footer sidebara (zawsze widoczny)
```css
.settings .sidebar-sticky {
  flex: 0 0 auto;
  padding: 12px 16px;
  border-top: 1px solid var(--line);
  background: var(--panel);
}
```

**.step** — kontener kroku steppera
```css
.step {
  display: flex;
  gap: 12px;
  padding: 10px 0;
  border-bottom: 1px solid rgba(41,61,84,.4);
  align-items: flex-start;
}
.step:last-child { border-bottom: none; }
.step.done .step-num { border-color: var(--step-done); color: var(--step-done); background: rgba(74,217,145,.1); }
.step.active .step-num { border-color: var(--step-active); color: #fff; background: var(--step-active); }
.step.warn .step-num { border-color: var(--warn,#f5a623); color: var(--warn,#f5a623); }
```

**.step-num** — kółko z numerem
```css
.step-num {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 700;
  border: 2px solid var(--step-pending);
  color: var(--step-pending);
  background: transparent;
  transition: all .2s;
}
```

**.step-body, .step-title, .step-hint, .step-status**
```css
.step-body { flex: 1 1 auto; min-width: 0; }
.step-title { font-size: 13px; font-weight: 600; color: var(--text,#e5edf3); margin-bottom: 2px; }
.step-hint { font-size: 11px; color: var(--muted,#8fa3b8); line-height: 1.4; }
.step-status { font-size: 11px; margin-top: 2px; }
.step-status.ok { color: var(--step-done); }
.step-status.pending { color: var(--muted,#8fa3b8); }
.step-status.warn { color: var(--warn,#f5a623); }
```

**.scan-btn** — przycisk SKANUJ dominujący
```css
.scan-btn {
  width: 100%;
  height: 44px;
  font-size: 15px;
  font-weight: 700;
  letter-spacing: .3px;
  border-radius: 8px;
}
```

**.disabled-reason** — tekst pod disabled przyciskiem
```css
.disabled-reason {
  font-size: 11px;
  color: var(--warn,#f5a623);
  text-align: center;
  margin-top: 6px;
  line-height: 1.3;
  min-height: 16px;
}
```

**.progress-bar, .progress-segment** — pasek postępu kroków
```css
.progress-bar {
  display: flex;
  gap: 4px;
  margin-bottom: 8px;
}
.progress-segment {
  flex: 1;
  height: 4px;
  border-radius: 2px;
  background: var(--step-pending);
  transition: background .3s;
}
.progress-segment.done { background: var(--step-done); }
.progress-segment.active { background: var(--step-active); }
.progress-segment.warn { background: var(--warn,#f5a623); }
```

**.filter-bar, .filter-sep** — kompaktowy toolbar filtrów
```css
.filter-bar {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  align-items: center;
  padding: 8px 12px;
  background: rgba(19,35,51,.6);
  border: 1px solid var(--line);
  border-radius: 8px;
  margin-bottom: 8px;
  flex: 0 0 auto;
}
.filter-bar > * { flex-shrink: 0; }
.filter-bar input[type=text] { min-width: 140px; flex: 1 1 auto; height: 28px; font-size: 12px; }
.filter-bar .Select, .filter-bar .Select-control { height: 28px; min-height: 28px; font-size: 12px; }
.filter-sep { width: 1px; height: 20px; background: var(--line); }
```

**.empty-state** — stan pusty mapy z CTA
```css
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  flex: 1 1 auto;
  min-height: 200px;
  padding: 32px;
  text-align: center;
}
.empty-state-icon { font-size: 40px; margin-bottom: 8px; opacity: .5; }
.empty-state-title { font-size: 15px; font-weight: 600; margin-bottom: 4px; }
.empty-state-desc { font-size: 12px; color: var(--muted,#8fa3b8); margin-bottom: 16px; line-height: 1.5; max-width: 300px; }
```

**.export-bar, .export-group, .export-group-label** — pogrupowane eksporty
```css
.export-bar {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
  flex: 0 0 auto;
  padding: 8px 0;
  border-top: 1px solid rgba(41,61,84,.4);
  margin-top: 8px;
  align-items: center;
}
.export-group { display: flex; gap: 6px; align-items: center; }
.export-group-label { font-size: 11px; color: var(--muted,#8fa3b8); white-space: nowrap; font-weight: 600; }
```

**.toast** — powiadomienie sukcesu (pozycja fixed)
```css
.toast-notification {
  position: fixed;
  top: 56px;
  right: 16px;
  background: #1a3a2a;
  border: 1px solid #4ad991;
  border-radius: 8px;
  padding: 10px 16px;
  color: #4ad991;
  font-size: 13px;
  z-index: 200;
  box-shadow: 0 4px 16px rgba(0,0,0,.4);
  display: flex;
  align-items: center;
  gap: 8px;
  animation: fadeInOut 5s forwards;
}
@keyframes fadeInOut {
  0%   { opacity: 0; transform: translateY(-8px); }
  10%  { opacity: 1; transform: translateY(0); }
  80%  { opacity: 1; }
  100% { opacity: 0; }
}
```

**.header-project** — selektor projektu w headerze
```css
.header-project {
  display: flex;
  align-items: center;
  gap: 6px;
  flex: 1 1 auto;
  justify-content: center;
  max-width: 560px;
}
.header-project .Select { min-width: 160px; }
.header-project input { height: 32px; width: 140px; }
```

### Aktualizacja istniejących klas

Zmodyfikuj `.settings` (sidebar aside):
- Dodaj `display: flex; flex-direction: column;` (jeśli jeszcze nie ma)
- Dodaj `overflow: hidden;` (scroll obsługuje .sidebar-scroll)

Sprawdź czy `.rail-popup::before` strzałka jest dodana (z DESIGN_UI_PHASE2.html linia 141-145).

Sprawdź i zachowaj istniejące `.rail-trigger`, `.rail-popup`, `.rail-popup-head`.

## FAZA B — layout.py: Header z selektorem projektu

**Zmiana:** Przenieś zawartość `project-bar` do `html.Header([...])`.

Obecny header (layout.py ~linia 221):
```python
html.Header([
    html.Div(className='header-left', children=[...])
]),
html.Div(className='project-bar', children=[...])
```

Nowy header:
```python
html.Header([
    html.Div(className='header-left', children=[
        html.Span('MAPPER · '+__version__, className='brand'),
        html.Span(...offline badge..., className='mode-badge', ...),
        html.Span(id='header-info', className='header-info'),
        html.Span('💾', className='draft-indicator', ...),
    ]),
    html.Div(className='header-project', children=[
        html.Div(dcc.Dropdown(id='project', ...), title='...'),
        dcc.Input(id='new-name', ...),
        button('+ Utwórz', 'create', ...),
        button('🔄', 'refresh-projects', ...),
        html.Div(className='project-menu-more', children=[...])
    ]),
    html.Div(id='header-status', className='header-right', children=[
        html.Span(id='header-project-status', className='header-project-status')
    ]),
]),
# USUŃ: html.Div(className='project-bar', ...) — treść przeniesiona do headera
```

WAŻNE: zachowaj WSZYSTKIE ID (project, new-name, create, refresh-projects, project-menu-toggle, project-menu-dropdown, upload, demo-link).

## FAZA C — layout.py: Sidebar ze stepperem

**Zmiana:** Zamień obecną strukturę sidebara na stepper z sidebar-scroll + sidebar-sticky.

Obecna struktura aside.settings:
- rail-menu (3 przyciski)
- rail-popup source-mode
- rail-popup devices
- rail-popup advanced
- label + textarea management-ranges
- group "Sprawdź i rozpocznij" (save, prepare, preview, start, status, ...)

Nowa struktura aside.settings:
```
aside.settings
├── div.sidebar-scroll
│   ├── div.step (krok 1: Tryb odkrywania)
│   │   ├── div.step-num (id: step1-num)
│   │   └── div.step-body
│   │       ├── div.step-title "1. Tryb odkrywania"
│   │       ├── div.step-status (id: step1-status)
│   │       └── button "⚙ Tryb odkrywania" (id: open-source-mode-popup) ← ZACHOWAJ ID
│   │
│   ├── div.step (krok 2: Sieć i zakres) — widoczny gdy source-mode local/combined
│   │   ├── div.step-num (id: step2-num)
│   │   └── div.step-body
│   │       ├── div.step-title "2. Sieć i zakres"
│   │       ├── div.step-status (id: step2-status)
│   │       ├── button "🔧 Konfiguruj sieć" (id: open-network-config) ← ZACHOWAJ ID
│   │       └── button "⚡ Limity skanowania" (id: open-limits-config) ← ZACHOWAJ ID
│   │
│   ├── div.step (krok 2b: Urządzenia i dostęp) — warunkowy (id: step-devices)
│   │   ├── div.step-num (id: step2b-num)
│   │   └── div.step-body
│   │       ├── div.step-title "Urządzenia i dostęp"
│   │       ├── div.step-status (id: step2b-status)
│   │       └── button "🖥 Urządzenia i dostęp" (id: open-devices-popup) ← ZACHOWAJ ID
│   │
│   ├── div.step (krok 3: Dozwolone zakresy)
│   │   ├── div.step-num (id: step3-num)
│   │   └── div.step-body
│   │       ├── div.step-title "3. Dozwolone zakresy"
│   │       ├── div.step-status (id: step3-status)
│   │       ├── label + Textarea id=management-ranges ← ZACHOWAJ ID
│   │       └── html.Div id=management-ranges-status ← ZACHOWAJ ID
│   │
│   ├── hr (section divider)
│   │
│   ├── div.step (krok 4: Sprawdź)
│   │   ├── div.step-num (id: step4-num)
│   │   └── div.step-body
│   │       ├── div.step-title "4. Sprawdź i zapisz"
│   │       ├── html.Div id=editor-pending-text ← ZACHOWAJ ID
│   │       ├── button "Zapisz konfigurację" id=save ← ZACHOWAJ ID
│   │       ├── html.Div id=save-success ← ZACHOWAJ ID
│   │       ├── button "Sprawdź — bez skanowania" id=prepare ← ZACHOWAJ ID
│   │       └── html.Pre id=preview ← ZACHOWAJ ID
│   │
│   ├── hr
│   └── button "Zaawansowane (JSON)" id=open-advanced-popup ← ZACHOWAJ ID (mniej eksponowany)
│
│   ← wszystkie rail-popups POZOSTAJĄ (source-mode-popup, devices-popup, advanced-popup)
│   ← POZA .sidebar-scroll (na poziomie aside, position:fixed)
│
└── div.sidebar-sticky
    ├── div.progress-bar (4 segmenty, id: config-progress)
    │   ├── div.progress-segment (id: prog-1)
    │   ├── div.progress-segment (id: prog-2)
    │   ├── div.progress-segment (id: prog-3)
    │   └── div.progress-segment (id: prog-4)
    ├── button "🔍 SKANUJ SIEĆ" id=start, className='scan-btn primary' ← ZACHOWAJ ID
    ├── html.Div id=spinner-container ← ZACHOWAJ ID
    ├── button id=cancel ← ZACHOWAJ ID
    ├── button id=disarm ← ZACHOWAJ ID
    └── html.Div id=start-reason, className='disabled-reason' ← ZACHOWAJ ID
```

## FAZA D — layout.py: Workspace (sekcja z mapą)

Zachowaj strukturę workspace, zmień:

1. `.filters` div → `.filter-bar` div (zmień className):
   Zachowaj WSZYSTKIE dzieci: snapshot dropdown, load button, search input, vlan dropdown, expand checklist, layout button, clear-filters button.
   Dodaj `.filter-sep` div między grupami (po "Pokaż wynik" i po "Wyczyść filtry").

2. Cytoscape placeholder — gdy brak elementów, pokaż empty-state:
   Dodaj `html.Div(id='map-empty-state', className='empty-state', ...)` 
   jako dziecko workspace, widoczny/ukryty przez callback.

3. `.exports` div → `.export-bar`:
   Podziel na dwie grupy `.export-group`:
   - "Obraz:" — image-format dropdown + export-image button
   - "Dane:" — format dropdown + export button + download-data button
   Zachowaj WSZYSTKIE ID.

4. Zachowaj: map-heading, snapshot-meta, legend, visible-count, cytoscape, export-status, history Details.

## FAZA E — panel.py: Nowe i zaktualizowane callbacki

### Nowe callbacki

1. **step-indicators** — aktualizacja klas kroków steppera
   - Input: source-mode (value), interface (value), cidr (value), management-ranges (value), form-project (data)
   - Output: step1-num.className, step1-status.children, step2-num.className, step2-status.children, step3-num.className, step3-status.children, step4-num.className
   - Logika:
     - krok 1 done jeśli source-mode != None
     - krok 2 done jeśli interface + cidr ustawione (dla local/combined)
     - krok 3 done jeśli management-ranges != '' i nie ma błędu walidacji
     - krok 4 done jeśli preview != placeholder text

2. **progress-segments** — aktualizacja segmentów paska postępu
   - Input: te same co step-indicators
   - Output: prog-1.className, prog-2.className, prog-3.className, prog-4.className
   - Logika: segment.done gdy krok ukończony, .active gdy bieżący

3. **disabled-reason** — tekst pod SKANUJ gdy disabled
   - Input: start.disabled (State), form-project (State), source-mode (State), management-ranges (State)  
   - Output: start-reason.children
   - Logika: sprawdź co blokuje i napisz konkretny powód

4. **map-empty-state** — show/hide empty state
   - Input: map.elements
   - Output: map-empty-state.style
   - Logika: display:flex gdy elements == [], display:none gdy jest coś

5. **save-toast** — toast notification po zapisie
   - Input: save-success.children (lub save.n_clicks)
   - Output: save-success.className (toast-notification gdy sukces, hidden gdy nie)

### Zachowaj istniejące callbacki
Nie zmieniaj żadnych istniejących callbacków, chyba że dotyczą usuniętego project-bar.

Sprawdź: czy jest callback patrzący na 'project-bar' jako Output/Input? Jeśli tak — zaktualizuj.

## FAZA F — Uruchomienie i weryfikacja

1. Uruchom testy krytyczne i test odbioru Phase 2 z katalogu repozytorium.

   ```sh
   PYTHONPATH=tests/critical:src ./.venv/bin/python -m unittest discover -s tests/critical -v
   PYTHONPATH=src ./.venv/bin/python -m unittest discover -s tests/browser -p test_phase2_layout.py -v
   ```

   Zanotuj faktyczną liczbę testów, błędy i pominięcia. Test przeglądarkowy
   sam uruchamia panel offline i tworzy projekt w katalogu tymczasowym.

2. Jeśli potrzebne są dodatkowe oględziny, uruchom oddzielną instancję na
   wolnym porcie (przykład dla macOS, z przygotowanym venv).

   ```sh
   dane_proby=$(mktemp -d)
   PYTHONPATH=src ./.venv/bin/python -m mapper panel --offline --data-dir "$dane_proby" --port 8061
   ```

   Przy zajętym porcie wybierz inny. Użyj adresu zgłoszonego przez tę
   instancję, a po próbie zamknij ją przez Ctrl+C w jej terminalu.
   Wdrożenie na działającą instancję wymaga osobnego polecenia operatora.

3. Dla dotkniętych stanów porównaj rzeczywisty wynik z makietą w tym samym
   oknie lub wykonaj akcję operatora. Zapisz obserwację przy kryterium.
   Przy odbiorze całej Phase 2 uwzględnij następujące stany:

   - Stan startowy
   - Sidebar z krokiem 1 aktywnym
   - Popup Tryb odkrywania
   - Stepper z krokami 1 done, 2 active
   - Sidebar-sticky z SKANUJ widocznym
   - Workspace z empty state
   - Workspace z filtrami
   - Export bar

## KRYTERIA AKCEPTACJI
- Testy krytyczne i testy dotkniętych kryteriów w przeglądarce przechodzą
- SKANUJ SIEĆ widoczny bez scrollowania sidebara
- Sidebar pokazuje numerowane kroki
- Header zawiera selektor projektu (brak osobnego project-bar pod headerem)
- Filter-bar jest w jednym rzędzie (bez wrap na 1366px)
- Export bar ma dwie grupy z etykietami "Obraz:" i "Dane:"
- Pusty stan mapy ma CTA
- Disabled reason pojawia się pod SKANUJ gdy button disabled
- Brak błędów JS w konsoli

## NIE RUSZAJ
- Modale (device-modal, profile-modal, network-config-modal, limits-modal)
- Wszystkie ID komponentów Dash
- Logika callbacków discovery/topology/export
- Kod aplikacji poza layout.py, panel.py i panel.css. Testy regresji dotkniętego UI oraz wyniki odbioru należą do zakresu zadania.
- Żadnych skanów sieciowych

## Weryfikacja układu względem HTML, 1 stycznia 2027

Porównanie wykonano w Chromium na macOS, z osobnym katalogiem danych i syntetycznym projektem w trybie offline. Punktem odniesienia był DOM zatwierdzonego HTML przy tej samej wielkości okna. Pomiary dotyczą geometrii widoku głównego. Makieta pokazuje także przykładowe dane, adnotacje projektowe i kilka stanów jednocześnie. W panelu popup, postęp skanu i potwierdzenie zapisu zależą od czynności operatora.

| Okno | Wysokość filtrów (makieta / panel) | Pole mapy (makieta i panel) |
|---|---:|---:|
| 1203 × 730 | 80 / 80 px | 609 × 353 px |
| 1366 × 768 | 46 / 46 px | 772 × 425 px |
| 2304 × 1228 | 46 / 46 px | 1710 × 885 px |

[Przed poprawką](../screenshots/phase2/przed-1366.png) · [Po poprawce, wybrany tryb lokalny w panelu offline](../screenshots/phase2/po-1366.png) · [Otwarty wybór trybu](../screenshots/phase2/popup-1366.png)

- `PYTHONPATH=tests/critical:src .venv/bin/python -m unittest discover -s tests/critical` — 72 testy OK, w tym zapis udany i odrzucony.
- `PYTHONPATH=src .venv/bin/python -m unittest discover -s tests/browser -p test_phase2_layout.py` — OK. Test otwiera rzeczywistą makietę i panel, porównuje dziewięć elementów przy trzech wielkościach okna z tolerancją 1 px, sprawdza widoczność przycisku startu i pełne etykiety czterech list.
- Dodatkowa próba w Chromium — wybór projektu, otwarcie i zamknięcie popupu źródła, wybór trybu, otwarcie konfiguracji sieci, wczytanie i filtrowanie syntetycznej mapy. Podczas porównań widoku głównego i popupu konsola nie zgłosiła błędów.
- `PYTHONPATH=src .venv/bin/python -m unittest discover -s tests/browser -p test_form_validation.py` — dotychczasowe sześć scenariuszy zatrzymuje się w przygotowaniu na historycznym selektorze `#project input`; obecny Dash renderuje przycisk `#project`. Scenariusze odwołują się też do poprzedniego edytora inline. Pełny odbiór formularzy pozostaje otwarty.
- `git diff --check` — OK. Odbiór dotyczy wersji źródłowej; nie wykonywano aktywnego skanu ani przebudowy paczki dystrybucyjnej.
