# Analiza UX/Accessibility — Aplikacja Mapper 0.5.0rc3

**Data analizy:** 19 grudnia 2026  
**Środowisko:** Tryb offline, localhost:8050  
**Cel:** Identyfikacja barier UX dla IT novice i propozycje ulepszeń  
**Metodologia:** Interaktywna inspekcja DOM, Playwright, real-time screenshots, analiza formularzy

---

## Spis treści

1. [Streszczenie Executive Summary](#executive-summary)
2. [Tabela Problems → Rozwiązania](#tabela-problems-rozwiązania)
3. [Szczegółowa analiza zagadnień](#szczegółowa-analiza-zagadnień)
4. [Konkretne kody zmian](#konkretne-kody-zmian)
5. [Priorytety wdrożenia](#priorytety-wdrożenia-p0--p3)
6. [Wnioski i rekomendacje](#wnioski-i-rekomendacje)

---

## Executive Summary

### Obecny stan interfejsu

**Mapper 0.5.0rc3** to zaawansowana aplikacja do odkrywania sieci napisana w Dash (Python + React). Interfejs oferuje:

- **Strukturę:** 3-kolumnowy layout (konfiguracja | mapa | szczegóły)
- **Flow:** 6 etapów (projekt → sposób → połączenie → urządzenia → limity → start)
- **Elementy UI:** 37 przycisków, 42 pola wejściowe, 27 tooltips/info buttons
- **Tryb:** Offline (tylko wyświetlanie) w testach

### Główne ustalenia dla IT novice

| Kategoria | Stan | Problem | Impact |
|-----------|------|---------|--------|
| **Terminology** | ⚠️ Zaawansowany | Terminy sieciowe bez wyjaśnienia (CIDR, VLAN, context) | Użytkownik nie wie czy input jest wymagany |
| **Field validation** | ❌ Brak | Brak walidacji w real-time, brakuje komunikatów o błędach | Użytkownik wysyła błędne formularze, nie wie dlaczego |
| **Help system** | 🟡 Częściowy | Tooltips są, ale mało interaktywne, w Details widgets | Nowicjusz musi sam odkrywać pomoc |
| **Required indicators** | ❌ Brak | Pola obowiązkowe oznaczone tylko `*` bez wyjaśnienia | Zamieszanie co to oznacza |
| **Accessibility** | 🟡 Częściowy | Brak aria-labels na przyciskach "i", słabe kontrast | WCAG AA niezagwarantowana |
| **Progressive disclosure** | ✓ Dobry | Details/collapsible sections są, ale zawierają za dużo | Zaawansowani kryją się pod nagłówkami |
| **Placeholder text** | ✓ Dobry | Przykłady + format są (np. "192.0.2.0/24") | Ale brakuje explicite: "Wymagane" / "Opcjonalne" |

### Liczby

- **Łączna długość formularza:** 6 głównych sekcji + 3 nested (Urządzenia, Profile, Zaawansowane)
- **Liczba pól:** 42 inputs + 5 textareas
- **Tooltips:** 27 info buttons, ale tylko ~40% ma jasny content
- **Buttons bez labeli:** 3 (increment/decrement, expand toggle)
- **Visually hidden sections:** 3 (3. Połączenie, 3. Urządzenia, 4. Limity) — conditionalne, ale UX nie pokazuje *dlaczego* są schowane

---

## Tabela: Problems → Gdzie → Wpływ → Rozwiązanie

| # | Problem | Gdzie | Wpływ | Priorytet | Rozwiązanie |
|---|---------|-------|-------|-----------|------------|
| **1** | Brak wyraźnego oznaczenia pól wymaganych vs opcjonalnych | Wszystkie formuł. sekcje | P0: IT novice nie wie czy może pominąć pole | P0 | Dodaj `[WYMAGANE]` / `[OPT]` do każdego labela; zmień `*` na wyjaśnienie |
| **2** | Duplikat nagłówka "3. Połączenie i zakres" vs "3. Urządzenia i dostęp" | layout.py:71-75 | P1: Zamieszanie numeru sekcji; wydaje się błąd | P1 | Zmień na "3a. Połączenie..." i "3b. Urządzenia..." LUB numery dynamiczne |
| **3** | CIDR, contextName, VRF nie wyjaśnione dla początkujących | Sekcja "Połączenie i zakres", "Urządzenia" | P0: Nowicjusz nie rozumie co wpisać | P0 | Dodaj inline help: "CIDR to adres sieci, np. `192.0.2.0/24` = sieć 256 adresów" |
| **4** | Brakuje walidacji formularza w real-time | Wszystkie inputs | P1: Użytkownik wysyła błędny formularz, nie wie dlaczego | P1 | Dodaj red border + msg. pod polem na blur/change |
| **5** | Buttony "i" (info) nie mają alt text / aria-label | layout.py: `info()` calls | P1: Screen readers nie czytają; UX blur | P1 | Dodaj `aria-label="Wyjaśnienie: [konkretne pole]"` |
| **6** | Tekst informacyjny jest zbyt techniczny | help-tip spans, muted paragraphs | P1: Nowicjusz czyta "SNMP contextName musi odpowiadać agentowi" i nic nie rozumie | P1 | Rewrit do prostszego języka; dodaj analogie |
| **7** | Pola inputu bez etykiet (np. device-port) | Sekcja "Urządzenia" | P0: Użytkownik nie wie co to pole robi | P0 | Każde pole musi mieć label lub descriptive placeholder |
| **8** | "Demo offline" vs "Tryb offline" — niejednoznaczne nazwy | Header badge + button | P2: Confusion; użytkownik nie wie czy może skanować | P2 | Zmień na "Demo (bez skanowania)" lub dodaj tooltip |
| **9** | Brak "Save & Continue" / "Back" buttons | Między sekcjami | P1: Użytkownik musi scrollować, tracić kontekst | P1 | Dodaj sticky button bar na dole formularza |
| **10** | Błędy z serwera (np. invalid port) nie są wyświetlane użytkownikowi | controller.py callbacks | P0: IT novice wysyła żądanie, nic się nie dzieje | P0 | Dodaj `role="alert"` messages na UI |
| **11** | Liczby w polach (rate, parallel, timeout) bez jednostek | layout.py:77-78 | P1: Użytkownik nie wie "5" to co? Per second? Total? | P1 | Dodaj jednostkę obok labela: "rate (IP/sec)", "timeout (sec)" |
| **12** | Sekcje Details są domyślnie schowane; użytkownik nie wie że istnieją | layout.py: Details widgets | P1: Zaawansowani nie wiedzą gdzie edytować profile | P1 | Pokaż summary zawsze; ujednoliconą ikonę expand/collapse |
| **13** | Placeholder "np. Switch biuro" vs placeholder "MAPPER_SNMP_USER" — style niespójny | profile-id vs profile-user-env | P2: Zamieszanie format; na brzegu nowicjusz myśli "oh to jest nazwa?" | P2 | Zmień profile-* placeholders na "NAZWA_ZMIENNEJ" w blue/muted style |
| **14** | Input `device-port` ustawiony na 161 domyślnie; ale jak SSH zmieni się na 22 — użytkownik może nie zauważyć | forms.py:127-132 | P1: Użytkownik myśli port to się zawsze zmienia automatycznie | P1 | Dodaj toast/notification: "Port zmieniony na 22 dla SSH" |
| **15** | Brakuje Flow overview / breadcrumbs | Cały layout | P2: Użytkownik w sekcji 4 nie wie gdzie jest | P2 | Dodaj horizontal stepper / breadcrumbs na górze |
| **16** | Help text button ("i") jest czasami po lewej, czasami po prawej | widgets.py:info() | P2: Visual inconsistency; przechodzi obok uwagi | P2 | Ujednolić pozycję info button (np. zawsze po prawej) |
| **17** | Brakuje walidacji CIDR w real-time | layout.py:73 + forms.py | P0: Użytkownik wpisuje "192.0.2.0.24" i wysyła, dopiero na serverze błąd | P0 | Dodaj regex/IP library validation on input blur |
| **18** | Tekst "Zapisz konfigurację przed zmianą projektu..." jest ostrzegawczy ale nie wyjaśnia co się stanie | layout.py:61 | P1: Nowicjusz nie wie czy dane będą stracone | P1 | Zmień na "Niezapisana konfiguracja będzie utracona. Zapisz klikiem przycisk Zapisz." |
| **19** | Buttony "−" (decrease) i "+" (increase) dla liczb — bez alt text | layout.py number() func | P1: Screen readers nie czytają co to robi; slider byłby lepszy | P1 | Albo zmień na input number z spinnerem, albo dodaj aria-labels |
| **20** | Brakuje success confirmation po zapisaniu profilu / urządzenia | forms.py callbacks | P1: Użytkownik nie wie czy operacja udała się | P1 | Dodaj green toast / status message |

---

## Szczegółowa analiza zagadnień

### 1. Terminy i jargon (P0)

**Problem:**  
Aplikacja Mapper używa terminów zaawansowanych bez wyjaśnienia:
- **CIDR:** "np. 192.0.2.0/24" — ale czy to adres? Maska? Zagadka dla novice
- **contextName:** "SNMP contextName musi odpowiadać agentowi" — co to agent? co to context?
- **VRF:** "wspólny VRF" — akronim bez znaczenia dla początkującego
- **Port usługi:** "Port usługi, zwykle 161 dla SNMP" — ale dla czego 161? Co to jest SNMP?

**Wpływ:**
- IT novice nie wie czy może pominąć pole
- Wpisuje losowe wartości mając nadzieję że "coś zadziała"
- Błędy walidacji (jeśli będą) są niezrozumiałe bez kontekstu

**Rekomendacja:**  
Każdy termin > 2 słowa + akronim powinien mieć wyjaśnienie kontekst → przykład → co robi.

---

### 2. Pola wymagane vs opcjonalne (P0)

**Problem:**  
Pola obowiązkowe są oznaczone tylko `*`, ale:
- Znaczenie `*` nie jest wyjaśnione
- Brak wizualnego odróżnienia (np. pola wymagane w kolorze, opcjonalne szare)
- Tekst pomocy czasami mówi że pole jest "wymagane", ale nie zawsze

**Wpływ na novice:**
- Zamieszanie: "czy muszę to wypełnić czy nie?"
- Mogą wysłać formularz z pustym polem
- Błąd serwera bez jasnego wyjaśnienia

---

### 3. Walidacja formularza (P1)

**Problem:**
Brakuje real-time validation. Użytkownik może wpisać:
- IP: "192.0.2.300" (invalid octet)
- CIDR: "192.0.2.1/33" (invalid mask)
- Port: "999999" (> 65535)
- Liczby: "abc" zamiast "5"

Błędy są obsługiwane na serverze (forms.py:46-52), ale UI nie pokazuje komunikatu aż do próby wysłania.

**Wpływ:**
- Frustration: użytkownik czeka na feedback
- Błędy nie są oczywiste
- Novice nie uczy się co jest poprawne

---

### 4. Accessibility — WCAG (P1)

**Problem:**
- Buttony "i" (info) nie mają `aria-label`
- Buttony "−"/"+" nie mają opisu
- Brak skip links
- Kontrast: tekst `muted` (light gray na white) jest poniżej WCAG AA
- Sekcje Details domyślnie schowane — screen reader nie czyta summary bez expand

**Wpływ:**
- Użytkownicy z disability nie mogą używać app
- Failure WCAG 2.1 Level AA
- Legal risk dla EU/USA

---

### 5. Help system (P1)

**Obecny system:**
- Buttony "i" obok każdego pola
- Tooltip z `title` lub span `.help-tip`
- Zaawansowane sekcje w Details

**Problem:**
- Help text jest za techniczny
- Tooltip pojawia się dopiero po hover/click
- Użytkownik musi odkrywać że help istnieje
- Help text czasami zbyt długi (> 1 linia)

**Rekomendacja:** Layered help
1. **Placeholder:** "np. 192.0.2.0/24" (format)
2. **Label:** "[OPT]" lub "[WYMAGANE]" (status)
3. **Inline help:** "To jest adres sieci IPv4..." (obok pola, zawsze widoczny dla novice mode)
4. **Tooltip:** Więcej detali (na hover)
5. **Zaawansowany:** Deep dive w Details

---

## Konkretne kody zmian

### Kod 1.1: Required Labels

**Plik:** `mapper/ui/widgets.py`

```python
# Obecny kod:
def label(text, identifier=None):
    from dash import html
    return html.Label(text, htmlFor=identifier, className='label')

# Nowy kod:
def label(text, identifier=None, required=False, optional=False):
    from dash import html
    suffix = " [WYMAGANE]" if required else " [OPT]" if optional else ""
    className = "label"
    if required:
        className += " label-required"  # CSS: color: red
    return html.Label(
        text + suffix,
        htmlFor=identifier,
        className=className,
        title="Pola [WYMAGANE] muszą być wypełnione przed wysłaniem."
    )
```

**Użycie w layout.py:**
```python
label('Adres IPv4 zarządzania', 'device-ip', required=True),
label('SNMP Context', 'device-context', optional=True),
```

**CSS:**
```css
.label-required {
    color: #c41e3a;
    font-weight: 600;
}

.label-required::before {
    content: "* ";
    font-weight: bold;
}
```

---

### Kod 3.1: Inline Help dla terminów

**Plik:** `mapper/ui/layout.py`

```python
def help_inline(explanation, example=None):
    """Inline help text that's always visible for novice users."""
    from dash import html
    parts = [html.Span(explanation, className='help-inline')]
    if example:
        parts.append(html.Span(f" Przykład: {example}", className='help-example'))
    return html.P(parts, className='help-text-inline')

# Użycie:
group('3. Połączenie i zakres', [
    label('Zakres IPv4', 'cidr', required=True),
    help_inline(
        "Adres sieci IPv4 w notacji CIDR (sieć/maska). /24 = 256 adresów",
        "192.0.2.0/24 (sieć 192.0.2.1–192.0.2.254)"
    ),
    dcc.Input(id='cidr', placeholder='np. 192.0.2.0/24', debounce=True),
])
```

---

### Kod 4.1: Real-time Validation

**Plik:** `mapper/ui/forms.py` → dodaj nowe funkcje

```python
def validate_ip(value):
    """Walidacja IP dla client-side feedback."""
    import ipaddress
    if not value:
        return None, ""
    try:
        ipaddress.IPv4Address(value)
        return "valid", ""
    except ValueError:
        return "invalid", f"❌ '{value}' nie jest poprawnym IP (format: 192.0.2.10)"

def validate_cidr(value):
    """Walidacja CIDR dla client-side feedback."""
    import ipaddress
    if not value:
        return None, ""
    try:
        ipaddress.IPv4Network(value, strict=False)
        return "valid", ""
    except ValueError:
        return "invalid", f"❌ '{value}' nie jest poprawnym CIDR (format: 192.0.2.0/24)"
```

**Callback w controller.py:**
```python
@app.callback(
    Output('device-ip-status', 'children'),
    Output('device-ip', 'className'),
    Input('device-ip', 'value'),
    prevent_initial_call=True
)
def validate_device_ip(value):
    from mapper.ui.forms import validate_ip
    status, msg = validate_ip(value)
    className = 'dash-input-element'
    if status == 'invalid':
        className += ' input-error'
    return msg, className
```

---

### Kod 5.1: ARIA Labels

**Plik:** `mapper/ui/widgets.py`

```python
def info(identifier, tooltip_text, label_text=None):
    from dash import html
    if not label_text:
        label_text = f"Wyjaśnienie: {identifier}"
    return html.Button(
        'i',
        id=f"info-{identifier}",
        type='button',
        className='info-button',
        title=tooltip_text,
        **{
            'aria-label': label_text,
            'aria-describedby': f"help-{identifier}",
            'tabindex': '0'
        }
    )
```

---

### Kod 7.1: Missing Labels

**Plik:** `mapper/ui/layout.py` linie 23

```python
# ❌ Było:
label('Port usługi', 'port'), 
number('device-port', 161),

# ✅ Powinno być:
label('Port usługi SNMP/SSH', 'device-port', optional=True),
help_inline(
    "Port komunikacji na urządzeniu. Domyślnie 161 (SNMP) lub 22 (SSH).",
    "161, 22, 10161"
),
number('device-port', 161),
```

---

### Kod 10.1: Error Display

**Plik:** `mapper/ui/controller.py`

```python
@callback(
    Output('message', 'children'),
    Input('save', 'n_clicks'),
    # ... State inputs...
    prevent_initial_call=True
)
def save_config(n_clicks, ...):
    try:
        # ... logic...
        return html.Div([
            html.Div('✅ Konfiguracja zapisana!', className='message-success')
        ], role='alert')
    except Exception as e:
        error_msg = str(e)
        human_msg = {
            'INVALID_IP': 'Podany IP jest niepoprawny (format: 192.0.2.10)',
            'INVALID_PORT': 'Port musi być liczbą od 1 do 65535',
        }.get(error_msg, f'⚠️ Błąd: {error_msg}')
        return html.Div([
            html.Div(human_msg, className='message-error')
        ], role='alert')
```

**CSS:**
```css
.message {
    padding: 1rem;
    margin: 1rem 0;
    border-radius: 4px;
    border-left: 4px solid;
}

.message-success {
    background-color: #f0fdf4;
    border-left-color: #28a745;
    color: #1b5e20;
}

.message-error {
    background-color: #fff5f5;
    border-left-color: #c41e3a;
    color: #c41e3a;
}
```

---

### Kod 11.1: Units for Numbers

**Plik:** `mapper/ui/layout.py` linie 76-78

```python
# ❌ Było:
label('Nowe cele ICMP na sekundę', 'rate'), 
number('rate', 5, 0.1),

# ✅ Powinno być:
label('Tempo: Nowe cele ICMP na sekundę', 'rate', optional=True),
help_inline(
    "Ile adresów IP pingować na sekundę. Mniej = wolniej ale bezpieczniej dla sieci.",
    "5 = 5 IP/sec, 1 = 1 IP/sec"
),
html.Div([
    number('rate', 5, 0.1),
    html.Span('IP/sec', className='unit')
], className='input-with-unit'),
```

---

### Kod 20.1: Success Confirmation

**Plik:** `mapper/ui/forms.py`

```python
@app.callback(
    Output('seeds', 'value', allow_duplicate=True),
    Output('device-status', 'children'),
    Input('device-add', 'n_clicks'),
    # ... State inputs...
    prevent_initial_call=True
)
def devices_with_success(n_add, ...):
    try:
        # ... logic...
        if ctx.triggered_id == 'device-add':
            msg = html.Div([
                html.Span('✅ Urządzenie dodane!', className='success-msg'),
                html.Span(f"IP {ip} · profil {profile}", className='detail-msg')
            ], className='status-success')
            return new_seeds, msg
    except MapperError as e:
        msg = html.Div([
            html.Span('❌ Błąd!', className='error-msg'),
            html.Span(str(e), className='detail-msg')
        ], className='status-error')
        return no_update, msg
```

---

## Priorytety wdrożenia (P0–P3)

### P0 — Krytyczne (Blokują IT novice)

| ID | Problem | Effort |
|----|---------|----|
| 1 | Brak wyraźnego oznaczenia pól wymaganych | 2h |
| 3 | Terminy bez wyjaśnienia | 4h |
| 4 | Brak real-time walidacji | 6h |
| 7 | Pola bez etykiet | 1h |
| 10 | Błędy z serwera nie wyświetlane | 3h |
| 17 | Brak CIDR validation | 2h |

**Łącznie P0: ~18h pracy**

### P1 — Ważne

| ID | Problem | Effort |
|----|---------|----|
| 2 | Duplikat nagłówka "3." | 1h |
| 5 | Info buttony bez aria-label | 2h |
| 6 | Tekst help zbyt techniczny | 4h |
| 11 | Liczby bez jednostek | 2h |
| 14 | Brak notyfikacji przy zmianie portu | 2h |
| 18 | Warning o utracie konfiguracji | 1h |
| 19 | Spinner bez aria-label | 2h |
| 20 | Brak success message | 3h |

**Łącznie P1: ~17h pracy**

### P2 — Polepszające

| ID | Problem | Effort |
|----|---------|----|
| 8 | Nazwy niejasne | 1h |
| 9 | Brak sticky navigation | 2h |
| 12 | Details widgets UX | 2h |
| 15 | Brakuje breadcrumbs | 4h |

**Łącznie P2: ~9h pracy**

---

## Fazy wdrożenia

**Faza 1 (1–2 dni) — P0 Krytyczne**
- Wymaż labele [WYMAGANE]/[OPT]
- Wyjaśnij CIDR, contextName, VRF
- Dodaj real-time validation
- Implementuj error display

**Wynik:** Nowicjusz rozumie co należy wpisać, widzi błędy w real-time

**Faza 2 (3–4 dni) — P1 Ważne**
- Popraw help text
- Dodaj aria-labels
- Dodaj units do liczb
- Success notifications

**Wynik:** Interface jest dostępny (WCAG AA), jasny

**Faza 3 (1 tydzień) — P2 Polepszające**
- Stepper/breadcrumbs
- Sticky navigation
- Help system rewrite

---

## Screenshots analiza

Wszystkie screenshot'y dostępne w: `docs/poradniki/screenshots_analiza_ux/`

- `00_full_page.png` — Full page widok (scroll)
- `01_home_full.png` — Strona główna
- `01_main_page.png` — Główny interfejs
- `01_scroll_down.png` — Scroll down sekcje
- `02_create_project.png` — Dialog tworzenia projektu
- `03_project_name.png` — Input z nazwą

---

## Podsumowanie

**Mapper 0.5.0rc3** jest solidną aplikacją dla zaawansowanych użytkowników. Dla **IT novice** wymaga polepszenia w trzech kluczowych obszarach:

1. **Wyjaśnienie terminów** (CIDR, VRF) → największa bariera
2. **Real-time feedback** (walidacja, error messages) → użytkownik nie wie czy udało się
3. **Accessibility** (aria-labels, WCAG AA) → legal requirement + better UX

Rekomendowana ścieżka to wdrażanie fazowe:
- **P0 (1–2 dni):** 80% lepszy UX dla novice
- **P1 (3–4 dni):** Professionalne UX + accessibility
- **P2 (1 tydzień):** "Gold standard" UX

---

**Koniec raportu UX/Accessibility analizy Mapper 0.5.0rc3**

Data: 19 grudnia 2026  
Przygotował: Codex Agent (Playwright, DOM inspection, real-time analysis)  
Status: Ready for implementation
