# Visual Diff Report: Aplikacja vs Makieta

**Data:** 2027-01-01
**Pliki źródłowe:**
- Makieta: `DESIGN_UI_PHASE2.html` (screenshoty REVIEW_mockup_top/bottom)
- Aplikacja: screenshot REVIEW_app_initial.png
- CSS: `src/mapper/ui/assets/panel.css`
- Layout: `src/mapper/ui/layout.py`

---

## Podsumowanie

**Ocena zgodności: 6/10**

Ogólna struktura (3-kolumnowy grid, stepper, sticky footer, filter-bar, export-bar) jest zaimplementowana poprawnie. Główne problemy to:
- Header: brak stylowanego badge LIVE, brak pill "Projekt wybrany", elementy w złym ułożeniu
- Sidebar: step-hint tekst inny, przyciski w krokach mają emoji zamiast chevronów, "Limity skanowania" ma 2 linie tekstu
- Filter-bar: przyciski i elementy za duże vs makieta (28px vs 36px)
- Export-bar: elementy za duże
- Detale drobne: czcionki, spacing, opacity w różnych miejscach

---

## A. Header

### A1. Brand text — NIEZGODNY
- **Makieta:** `MAPPER · 0.5.0rc3` jako `.brand` (font-weight:700, font-size:14px, letter-spacing:-0.3px), biały tekst na ciemnym tle, samodzielny element
- **Aplikacja:** `MAPPER · 0.5.0rc3` wyświetlany jako zwykły tekst `html.Span(className='brand')`, ale w headerze pojawia się też tekst "Wybierz projekt" i emoji 💾 jako osobne elementy obok brand — w makiecie ich nie ma na tym samym poziomie
- **Fix:** W `layout.py` linia 188–189: usunąć `html.Span(id='header-info')` z `header-left` (to dynamiczny tekst "Wybierz projekt" który psuje layout). Przenieść `header-info` do `header-right` lub ukryć go domyślnie. W `panel.css` dodać:
  ```css
  .brand{font-weight:700;font-size:14px;letter-spacing:-0.3px;white-space:nowrap}
  ```

### A2. Badge LIVE — NIEZGODNY
- **Makieta:** Zielono-niebieska kapsuła (badge) z tekstem "LIVE" — `background:var(--accent-dim)` (#2c6cc9), kolor biały, `padding:2px 8px`, `border-radius:10px`, `font-size:11px`
- **Aplikacja:** Tekst "LIVE" wyświetlany jako zwykły tekst (lub z `status-dot` + tekst), bez stylowanego badge — brak tła, brak border-radius, brak kontrastu
- **Fix:** W `panel.css` dodać:
  ```css
  .mode-badge{background:#2c6cc9;color:#fff;padding:2px 8px;border-radius:10px;font-size:11px;white-space:nowrap;display:inline-flex;align-items:center;gap:4px}
  .mode-badge.offline{background:#5a3e3e;color:#f2b8b8}
  .status-dot{width:6px;height:6px;border-radius:50%;background:#4ad991;display:inline-block}
  ```

### A3. Draft indicator — NIEZGODNY
- **Makieta:** Kolorowa kropka (8px, border-radius:50%, background:var(--warn)), ukryta domyślnie
- **Aplikacja:** Emoji 💾 jako tekst — za duże, nie pasuje do designu
- **Fix:** W `layout.py` linia 189: zmienić `html.Span('💾', className='draft-indicator')` na `html.Div(className='draft-indicator')`. W `panel.css` dodać:
  ```css
  .draft-indicator{width:8px;height:8px;border-radius:50%;background:#f5a623;flex-shrink:0;display:none}
  .draft-indicator.visible{display:block}
  ```

### A4. Header project selector — NIEZGODNY (layout)
- **Makieta:** `max-width:480px`, przycisk "+ Utwórz" to tekst "+" w icon button 32×32px, "↻" refresh to icon 32×32px, "⋮" to icon 32×32px. Nie ma tekstu "Utwórz" widocznego pod przyciskiem.
- **Aplikacja:** Przycisk "+ Utwórz" to pełny button z tekstem "Utwórz" widocznym osobno pod przyciskiem (+). Cały selector jest szerszy. Brak icon-only variant.
- **Fix:** W `layout.py` linia 197: zmienić `button('+ Utwórz', 'create')` na `button('+', 'create', className='icon')`. W `panel.css` dodać:
  ```css
  button.icon{width:36px;padding:0;justify-content:center}
  .header-project{max-width:480px}
  .header-project button.icon{width:32px;height:32px;font-size:12px}
  ```
  Usunąć widoczny tekst "Utwórz" — w makiecie go nie ma.

### A5. Header-right "Projekt wybrany" pill — NIEZGODNY
- **Makieta:** Pill badge zielony z tekstem "Projekt wybrany" (`.pill-ok`: `background:rgba(74,217,145,.12)`, `color:var(--ok)`, `border:1px solid rgba(74,217,145,.3)`, `border-radius:10px`, `font-size:11px`)
- **Aplikacja:** Brak tego elementu — `header-right` jest pusty lub ma tylko `header-project-status` span
- **Fix:** W `panel.css` dodać styl `.pill`:
  ```css
  .pill{font-size:11px;padding:2px 8px;border-radius:10px;display:inline-flex;align-items:center;gap:4px}
  .pill-ok{background:rgba(74,217,145,.12);color:#4ad991;border:1px solid rgba(74,217,145,.3)}
  .pill-warn{background:rgba(245,166,35,.12);color:#f5a623;border:1px solid rgba(245,166,35,.3)}
  ```
  W `layout.py`: `header-project-status` powinien renderować pill z odpowiednim statusem.

### A6. Header height — NIEZGODNY
- **Makieta:** `height:48px`, `flex:0 0 48px`
- **Aplikacja:** `height:44px` (panel.css linia 17)
- **Fix:** W `panel.css` linia 17: zmienić `height:44px` na `height:48px`

### A7. Header background — NIEZGODNY
- **Makieta:** `background:var(--surface)` (#1a2635) — wyraźny ciemny pasek
- **Aplikacja:** Brak jawnego `background` na header (dziedziczy z body `--bg`)
- **Fix:** W `panel.css` dodać do `header`: `background:var(--surface)`

---

## B. Sidebar — Stepper

### B1. Step 1 — stan done, checkmark — NIEZGODNY
- **Makieta:** Kółko z ✓ (checkmark), obramowanie zielone (`--step-done`), tło `rgba(74,217,145,.1)`. Tekst statusu: "Sieć tego komputera" w kolorze zielonym (`step-status ok`). Przycisk: "Zmień tryb ▸" (tekst + chevron).
- **Aplikacja:** Kółko z "1" (cyfrą), niebieskie tło (`--step-active` zamiast `--step-done`). Status: "Wybierz tryb odkrywania" (hint zamiast statusu). Przycisk: "⚙ Tryb odkrywania" (emoji zamiast czystego tekstu, brak chevrona ▸).
- **Fix:**
  - Stepper state: to jest kwestia callbacków (dynamiczna) — w stanie initial step1 jest `active` nie `done`, więc to jest poprawne dla stanu bez wybranego trybu. Ale po wybraniu trybu powinien przejść w `done` z ✓.
  - Przycisk: W `layout.py` linia 229: zmienić tekst z `'⚙ Tryb odkrywania'` na `[html.Span('Tryb odkrywania'), html.Span('▸', className='chev')]` lub `'Zmień tryb'`.
  - CSS: dodać `.chev{color:var(--muted);font-size:11px}`

### B2. Step hint text — NIEZGODNY
- **Makieta:** step-hint: "Interfejs, zakres IPv4, limity" (pod step-title)
- **Aplikacja:** step-hint: "Skonfiguruj sieć" (inny tekst)
- **Fix:** W `layout.py` — tekst step-hint jest renderowany dynamicznie z callbacków. Sprawdzić callback ustawiający `step2-status` — domyślny tekst powinien być "Interfejs, zakres IPv4, limity" jak w makiecie, a "Skonfiguruj sieć" to stan statusu.

### B3. Step 2 buttons — NIEZGODNY (emoji, brak chevronów)
- **Makieta:** "Konfiguruj sieć ▸" i "Limity skanowania ▸" — czyste teksty z chevronem po prawej stronie, `justify-content:space-between`
- **Aplikacja:** "🔧 Konfiguruj sieć" i "⚡ Limity skanowania" — emoji na początku, brak chevronów, tekst "Limity skanowania" zawija się na 2 linie (za mało miejsca)
- **Fix:** W `layout.py` linia 240–241: usunąć emoji z tekstów, dodać chevron:
  ```python
  button([html.Span('Konfiguruj sieć'), html.Span('▸', className='chev')], 'open-network-config', className='rail-trigger')
  button([html.Span('Limity skanowania'), html.Span('▸', className='chev')], 'open-limits-config', className='rail-trigger')
  ```
  W `panel.css` dodać/zweryfikować:
  ```css
  .rail-trigger{justify-content:space-between}
  .chev{color:var(--muted);font-size:11px;flex-shrink:0}
  ```

### B4. Step 2b (Urządzenia i dostęp) — disabled step — CZĘŚCIOWO ZGODNY
- **Makieta:** `opacity:.5`, step-num: "—" (myślnik), title: szary (`color:var(--muted)`), hint: "Wymaga trybu „Routery/switche\""
- **Aplikacja:** `.disabled-step` z `opacity:.4`, step-num: "⬡" (hexagon), title: "Urządzenia i dostęp", hint: "Wymaga trybu Routery/switche". Ma dodatkowy przycisk "🖥 Urządzenia i dostęp" widoczny nawet w disabled state.
- **Fix:**
  - `panel.css` linia 731: zmienić `opacity:.4` na `opacity:.5`
  - `layout.py` linia 247: zmienić `'⬡'` na `'—'`
  - `layout.py` linia 250: zmienić hint text "Wymaga trybu Routery/switche" na "Wymaga trybu „Routery/switche\""
  - Przycisk w disabled step nie powinien być widoczny — w makiecie go brak. Ukryć go CSS lub warunkowo.

### B5. Step 3 — Dozwolone zakresy — CZĘŚCIOWO ZGODNY
- **Makieta:** Textarea `compact-textarea` — `height:48px`, expand on focus do 80px. Label "Dozwolone zakresy zarządzania" nie ma, bo w makiecie to step-hint. Status: "⚠ Sprawdź poprawność zakresów" w kolorze warn.
- **Aplikacja:** Label "Dozwolone zakresy zarządzania [WYMAGANE]" z kółeczkiem ładowania, textarea z placeholderem. Textarea jest wyższa (110px default z `.settings textarea`).
- **Fix:** 
  - Usunąć label "[WYMAGANE]" — informacja jest w stepperze
  - `panel.css` linia 789: `#management-ranges{height:48px!important}` — OK, ale bazowy `.settings textarea{height:110px}` może nadpisywać. Sprawdzić kaskadę.
  - Dodać regułę focus-expand: `#management-ranges:focus{height:80px!important}`

### B6. Step 4 — Sprawdź konfigurację — NIEZGODNY (layout przycisków)
- **Makieta:** Tytuł: "4. Sprawdź konfigurację". Dwa przyciski w `.button-row` **obok siebie** (flex row): "Zapisz" (flex:1) i "Sprawdź — bez skanu" (flex:2). Status-box pod nimi.
- **Aplikacja:** Tytuł: "4. Sprawdź i zapisz". Przyciski jeden pod drugim (kolumna). Brak status-box.
- **Fix:**
  - `layout.py` linia 274: zmienić tytuł na "4. Sprawdź konfigurację"
  - Przyciski step 4 owinąć w `html.Div(className='button-row')` z flex row:
    ```python
    html.Div([
        button('Zapisz','save', style={'flex':'1'}),
        button('Sprawdź — bez skanu','prepare', style={'flex':'2'}, disabled=control.offline),
    ], className='button-row'),
    ```
  - CSS `.button-row`: zmienić `flex-direction:column` na `flex-direction:row`:
    ```css
    .button-row{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px;flex-direction:row}
    .button-row button{flex:1}
    ```

### B7. Separatory (hr) — CZĘŚCIOWO ZGODNY
- **Makieta:** `hr.section-divider` — `border-top:1px solid rgba(41,61,84,.4)`, `margin:12px 0`
- **Aplikacja:** `html.Hr()` — domyślny styl `margin:8px 0;border-top:1px solid #ddd` (panel.css linia 149) — za jasna linia!
- **Fix:** W `panel.css` linia 149: zmienić `border-top:1px solid #ddd` na `border-top:1px solid rgba(41,61,84,.4)`

---

## C. Sidebar Footer (sticky)

### C1. Progress bar — ZGODNY
- **Makieta:** 4 segmenty, done=zielony, active=niebieski, warn=pomarańczowy, pending=szary
- **Aplikacja:** 4 segmenty z tymi samymi kolorami ✓

### C2. SKANUJ SIEĆ button — CZĘŚCIOWO ZGODNY
- **Makieta:** `scan-btn.primary` z `background:linear-gradient(135deg,#4a9eff,#2c7aed)` — gradient!
- **Aplikacja:** `.scan-btn.primary` z `background:var(--accent)` — płaski kolor, bez gradientu
- **Fix:** W `panel.css` dodać:
  ```css
  .scan-btn.primary{background:linear-gradient(135deg,#4a9eff,#2c7aed);border-color:#4a9eff}
  .scan-btn.primary:hover{background:linear-gradient(135deg,#5aadff,#3d8aff)}
  ```

### C3. Disabled reason — ZGODNY ✓
- Tekst, kolor, pozycja — zgodne z makietą.

### C4. Sticky footer position — NIEZGODNY
- **Makieta:** `flex:0 0 auto` wewnątrz flex column sidebara (naturalny sticky)
- **Aplikacja:** `position:fixed; bottom:0; left:0; width:232px` (panel.css linia 806–810) — fixed positioning zamiast flex
- **Fix:** Problem jest z tym, że aside nie ma constrained height w gridzie. Makieta używa `display:flex;flex-direction:column;overflow:hidden;min-height:0` na aside — to powinno wystarczyć z `main{min-height:0}`. Spróbować przywrócić flex sticky:
  ```css
  .sidebar-sticky{
    flex:0 0 auto;
    padding:12px 16px;
    border-top:1px solid var(--line);
    background:var(--surface);
    /* usunąć position:fixed i width:232px */
  }
  ```
  Razem z `aside.settings{display:flex;flex-direction:column;overflow:hidden;min-height:0}` i `main{min-height:0}`.

---

## D. Workspace (środek)

### D1. Map heading — ZGODNY ✓
- Flex row z tytułem i metadanymi po prawej — zgodne.

### D2. Filter bar — NIEZGODNY (rozmiary elementów)
- **Makieta:** Elementy w filter-bar mają `height:28px`, `font-size:12px`/`11px` — kompaktowe
- **Aplikacja:** Elementy dziedziczą domyślny `height:36px` z `button{}` i `height:32px` z ogólnych input/select — za duże
- **Fix:** W `panel.css` dodać:
  ```css
  .filter-bar select,.filter-bar input{height:28px;font-size:12px;padding:0 8px}
  .filter-bar button{height:28px;font-size:11px;padding:0 10px}
  .filter-bar input[type=text]{min-width:160px;flex:1 1 auto}
  ```

### D3. Filter bar — nazwy przycisków — NIEZGODNY
- **Makieta:** "Ułóż" i "Wyczyść" (krótkie)
- **Aplikacja:** "Dopasuj i ułóż" i "Wyczyść filtry" (dłuższe)
- **Fix:** W `layout.py` linia 357: zmienić `'Dopasuj i ułóż'` na `'Ułóż'`. Linia 359: zmienić `'Wyczyść filtry'` na `'Wyczyść'`.

### D4. Filter bar — checkbox label — NIEZGODNY
- **Makieta:** "Hosty" (krótki label obok checkbox)
- **Aplikacja:** "Pokaż hosty w dużym grafie" (za długi tekst)
- **Fix:** W `layout.py` linia 356: zmienić label na `'Hosty'`:
  ```python
  dcc.Checklist(id='expand',options=[{'label':'Hosty','value':'yes'}],value=[])
  ```

### D5. Filter bar — "Pokaż wynik" button text — NIEZGODNY
- **Makieta:** "Pokaż wynik"
- **Aplikacja:** "Pokaż zapisany wynik"
- **Fix:** `layout.py` linia 350: zmienić tekst na `'Pokaż wynik'`

### D6. Legend text — CZĘŚCIOWO ZGODNY
- **Makieta:** `font-size:11px`, padding `6px 12px`, `background:rgba(41,64,84,.15)`
- **Aplikacja:** `font-size:12px`, padding `8px 12px`, `background:rgba(41,64,84,0.2)`
- **Fix:** W `panel.css` linia 180: zmienić `font-size:12px` na `font-size:11px`, `padding:8px 12px` na `padding:6px 12px`, `background:rgba(41,64,84,0.2)` na `background:rgba(41,64,84,.15)`

### D7. Empty state — CZĘŚCIOWO ZGODNY
- **Makieta:** "← Konfiguracja w panelu bocznym" jako `pill pill-info` (niebieski badge)
- **Aplikacja:** Brak tego elementu — jest tekst "Wczytaj mapę." pod empty-state
- **Fix:** W `layout.py` — pod empty-state dodać pill CTA. Usunąć "Wczytaj mapę." (to jest na linii ~368 w layout.py).

### D8. Graph placeholder background — NIEZGODNY
- **Makieta:** `background:var(--surface2)` (#132333) z `border:1px dashed var(--border)` — wyraźne tło kontenera grafu
- **Aplikacja:** Brak dashed border, graph area jest częścią workspace bez oddzielnego tła
- **Fix:** Dodać styl graph-placeholder lub dashed border na cytoscape kontener gdy pusta mapa:
  ```css
  .empty-state{border:1px dashed var(--line);border-radius:8px;background:#132333;padding:32px}
  ```

---

## E. Export Bar

### E1. Export bar element sizes — NIEZGODNY
- **Makieta:** `height:28px`, `font-size:11px`, `padding:0 8px` — kompaktowe
- **Aplikacja:** Elementy mają domyślne rozmiary (36px height) — za duże
- **Fix:** W `panel.css` dodać:
  ```css
  .export-bar select,.export-bar button{height:28px;font-size:11px;padding:0 8px}
  .export-bar .dash-dropdown{min-height:28px!important}
  ```

### E2. Export button names — NIEZGODNY
- **Makieta:** "Eksportuj" (obraz), "Zapisz", "Pobierz" (dane) — krótkie
- **Aplikacja:** "Eksportuj obraz", "Zapisz prywatny eksport", "Pobierz kopię" — za długie
- **Fix:** W `layout.py`:
  - Linia 376: zmienić `'Eksportuj obraz'` na `'Eksportuj'`
  - Linia 384: zmienić `'Zapisz prywatny eksport'` na `'Zapisz'`
  - Linia 386: zmienić `'Pobierz kopię'` na `'Pobierz'`

---

## F. Details (prawa kolumna)

### F1. Details panel text — CZĘŚCIOWO ZGODNY
- **Makieta:** "Otwórz mapę i wybierz urządzenie lub połączenie, aby zobaczyć szczegóły." (z `margin-top:8px`)
- **Aplikacja:** "Wczytaj mapę i kliknij urządzenie lub połączenie." — inny tekst
- **Fix:** W `layout.py` linia 391: zmienić tekst na `'Otwórz mapę i wybierz urządzenie lub połączenie, aby zobaczyć szczegóły.'`

### F2. Details spacing — ZGODNY ✓
- Padding, border-radius, font-size — zgodne.

---

## G. Toast Notification

### G1. Toast — ZGODNY ✓
- Pozycja, kolory, border-radius, animacja — zaimplementowane zgodnie z makietą.

---

## H. Scanning Status Bar (dół ekranu)

### H1. Scanning bar — NIEZGODNY (pozycja)
- **Makieta:** Fixed na dole ekranu, `background:var(--surface2)`, `border-top:1px solid var(--border)`, flex row ze spinnerem, tekstem i przyciskiem "Przerwij" (czerwony border)
- **Aplikacja:** Status scanowania jest częścią sidebar-sticky, nie osobnym fixed barem na dole
- **Fix:** To wymaga osobnego komponentu — fixed bar na dole strony. Dodać w `layout.py` nowy div:
  ```python
  html.Div(id='scan-bar', style={'display':'none'}, className='scan-bar', children=[...])
  ```
  CSS:
  ```css
  .scan-bar{position:fixed;bottom:0;left:0;right:0;background:#132333;border-top:1px solid var(--line);padding:12px 16px;z-index:50;display:flex;align-items:center;gap:16px}
  ```
  **Uwaga:** To jest większa zmiana wymagająca refaktoru callbacków skanowania.

---

## I. Popup (Tryb odkrywania)

### I1. Popup border — NIEZGODNY
- **Makieta:** `border:1px solid var(--accent-dim)` (#2c6cc9) — niebieskie obramowanie
- **Aplikacja:** `border:1px solid var(--line)` (#293d54) — szare obramowanie
- **Fix:** W `panel.css` linia 611: zmienić `border:1px solid var(--line)` na `border:1px solid #2c6cc9`

### I2. Popup header — NIEZGODNY
- **Makieta:** `<h4>` z `display:flex;justify-content:space-between` — tytuł i przycisk X w jednej linii
- **Aplikacja:** `rail-popup-head` z `<h3>` — generalnie zgodne, ale font-size H3 (16px) vs H4 makiety (14px)
- **Fix:** W `panel.css` linia 641–644: zmienić `font-size:14px` — już OK (14px)

### I3. Popup backdrop overlay — NIEZGODNY
- **Makieta:** `.popup-overlay` — `background:rgba(0,0,0,.3)`, position fixed, full screen
- **Aplikacja:** Brak overlay backdrop — popup jest po prostu wyświetlany bez przyciemnienia tła
- **Fix:** Dodać overlay w layout.py i sterować widocznością z callbacków:
  ```python
  html.Div(id='popup-overlay', className='popup-overlay', style={'display':'none'})
  ```
  CSS:
  ```css
  .popup-overlay{position:fixed;top:0;left:0;right:0;bottom:0;background:rgba(0,0,0,.3);z-index:19}
  ```

---

## J. Footer

### J1. Footer border — NIEZGODNY
- **Makieta:** `border-top:1px solid var(--border)`
- **Aplikacja:** Brak `border-top`
- **Fix:** W `panel.css` linia 488: dodać `border-top:1px solid var(--line)` do `footer`

### J2. Footer padding — NIEZGODNY
- **Makieta:** `padding:6px 16px`
- **Aplikacja:** `padding:20px 0` — za duży padding
- **Fix:** W `panel.css` linia 488: zmienić `padding:20px 0` na `padding:6px 16px`

---

## K. Sidebar width

### K1. Sidebar column width — NIEZGODNY
- **Makieta:** `grid-template-columns:256px 1fr 240px` — sidebar 256px
- **Aplikacja:** `grid-template-columns:232px 1fr 240px` — sidebar 232px (za wąski o 24px)
- **Fix:** W `panel.css` linia 50 i 778: zmienić `232px` na `256px`. Również zaktualizować `.sidebar-sticky` width jeśli fixed positioning zostanie.

---

## Plan naprawczy (posortowany od najważniejszego)

### Priorytet 1 — Krytyczne różnice wizualne

1. **Badge LIVE brak stylowania** — plik: `panel.css`, dodać regułę `.mode-badge` z tłem, border-radius, font-size
2. **Header background brak** — plik: `panel.css`, header: dodać `background:var(--surface)`
3. **Header height 44→48px** — plik: `panel.css` linia 17: `height:48px`
4. **Filter-bar elementy za duże** — plik: `panel.css`, dodać reguły `.filter-bar button{height:28px}`, `.filter-bar input{height:28px}`
5. **Export-bar elementy za duże** — plik: `panel.css`, dodać reguły `.export-bar button{height:28px;font-size:11px}`
6. **HR separator kolor #ddd** — plik: `panel.css` linia 149: zmienić na `rgba(41,61,84,.4)`

### Priorytet 2 — Teksty i nazwy

7. **Przycisk "Pokaż zapisany wynik" → "Pokaż wynik"** — plik: `layout.py` linia 350
8. **Checkbox "Pokaż hosty w dużym grafie" → "Hosty"** — plik: `layout.py` linia 356
9. **"Dopasuj i ułóż" → "Ułóż"** — plik: `layout.py` linia 357
10. **"Wyczyść filtry" → "Wyczyść"** — plik: `layout.py` linia 359
11. **"Eksportuj obraz" → "Eksportuj"** — plik: `layout.py` linia 376
12. **"Zapisz prywatny eksport" → "Zapisz"** — plik: `layout.py` linia 384
13. **"Pobierz kopię" → "Pobierz"** — plik: `layout.py` linia 386
14. **Details text zmienić** — plik: `layout.py` linia 391
15. **Step 4 tytuł "Sprawdź i zapisz" → "Sprawdź konfigurację"** — plik: `layout.py` linia 275

### Priorytet 3 — Stepper i sidebar

16. **Sidebar width 232→256px** — plik: `panel.css` linia 50, 778, 809
17. **Emoji w rail-trigger → tekst + chevron** — plik: `layout.py` linie 229, 240, 241, 252, 291
18. **Rail-trigger justify-content:space-between** — plik: `panel.css`, dodać regułę
19. **Dodać klasę `.chev`** — plik: `panel.css`
20. **Step 2b step-num "⬡" → "—"** — plik: `layout.py` linia 247
21. **Step 2b opacity .4 → .5** — plik: `panel.css` linia 731
22. **Draft indicator 💾 → kropka CSS** — plik: `layout.py` linia 189
23. **Button-row flex-direction: column → row** — plik: `panel.css` linia 281

### Priorytet 4 — Drobne korekty

24. **Legend font-size 12→11px** — plik: `panel.css` linia 180
25. **Legend padding 8px→6px** — plik: `panel.css` linia 184
26. **Footer padding 20px→6px 16px** — plik: `panel.css` linia 488
27. **Footer border-top dodać** — plik: `panel.css` linia 488
28. **SKANUJ button gradient** — plik: `panel.css`, dodać `background:linear-gradient(...)`
29. **Popup border kolor** — plik: `panel.css` linia 611
30. **Textarea zakresów focus expand** — plik: `panel.css`, dodać `#management-ranges:focus{height:80px}`

### Priorytet 5 — Większe zmiany strukturalne

31. **Popup backdrop overlay** — plik: `layout.py` + `panel.css` — nowy element + styl
32. **Scanning bar jako fixed bottom** — plik: `layout.py` + `panel.css` — refaktor skanowania
33. **Sidebar sticky: position:fixed → flex** — plik: `panel.css` linie 804–816 — przywrócić flex sticky
34. **Pill statusu projektu w header-right** — plik: `layout.py` + `panel.css` — nowy styl pill

---

**Łączna liczba znalezionych różnic: 34**
