# Plan Naprawczy UI/UX — Intuicyjność Interfejsu

**Data:** 19 grudnia 2026  
**Zgłaszający:** Użytkownik — UI nieintuicyjny, brak wyjaśnień, błędy w złych miejscach  
**Status:** Nowy plan do wdrażania  
**Effort:** 20–24h pracy

---

## Główne Problemy

### 1. Nieaktywne Przyciski Bez Tooltip (KRYTYCZNE)

**Problem:** Przyciski "Zapisz konfigurację", "Sprawdź konfigurację", "Rozpocznij odkrywanie" są disabled (szare), ale brak wyjaśnienia dlaczego.

**Gdzie:** layout.py linie 135–139
- Przycisk `save` — disabled gdy projekt nie załadowany
- Przycisk `prepare` — disabled gdy offline lub nie ma projektu
- Przycisk `start` — disabled gdy nie ma podglądu/zatwierdzonego planu

**Żądana zmiana:**
```
Nieaktywny przycisk → hover wyświetla tooltip z powódem
Przykład tooltip:
  "Zapisz konfigurację" (szary)
  Tooltip: "Wybierz projekt i poczekaj na wczytanie ustawień"
  
  "Sprawdź konfigurację" (szary, offline)
  Tooltip: "Tryb offline — podgląd nie wysyła sond. Otwórz projekt i używaj offline snapshotów."
  
  "Rozpocznij odkrywanie" (szary)
  Tooltip: "Sprawdź konfigurację — bez skanowania' przed uruchomieniem"
```

---

### 2. Błędy Pojawiają Się w Losowych Miejscach (WYSOKOŚĆ PRIORYTETU)

**Problem:** Błędy walidacji (CIDR, IP, PORT) wyskakują w `div#cidr-status`, `div#device-ip-status` itp. zamiast jako wyraźne powiadomienie dla użytkownika.

**Żądana zmiana:**
- Błędy pojawiają się **przy polu** (tam gdzie trzeba coś zmienić)
- Ale równocześnie pojawia się **jasny komunikat w `#message`** lub popup
- Przykład:

```
Pole CIDR:    192.0.2.300/24
              ❌ Nieprawidłowy adres IP
              
Komunikat top (message): "Błąd zakresu: IP 192.0.2.300 spoza normy (max 255). Popraw wartość w polu Zakres IPv4."
```

---

### 3. Niejasny Badge "OFFLINE — odczyty urządzeń zablokowane"

**Problem:** Nie jest jasne co to znaczy i co użytkownik powinien zrobić.

**Żądana zmiana:**
```
Stary: "OFFLINE — odczyty urządzeń zablokowane"
Nowy: 
  - Jeśli offline mode: "📴 OFFLINE — tylko podgląd zapisanych wyników"
  - Jeśli try lokalny: "✓ ONLINE — panel gotowy do odkrywania"
  
  Tooltip (hover): "Offline mode: otwórz zapisane wyniki, nie wykonuj nowych skanów. Online mode: odkrywaj nowe sieci."
```

---

### 4. Brak Potwierdzenia, Że Konfiguracja Została Zapisana (UX)

**Problem:** Po kliknięciu "Zapisz konfigurację" pojawia się komunikat, ale przycisk nadal wygląda tak samo.

**Żądana zmiana:**
```
Po kliknięciu → Przycisk na moment zielenieje lub wyświetla checkmark:
  "✓ Zapisano" (zielony tekst, 2 sekundy)
  Następnie wraca do normalnego stanu
```

---

### 5. Zbyt Wiele Informacji w Jednym Panelu (ZŁOŻONOŚĆ)

**Problem:** Formularz ma 50+ pól, nie wiadomo od czego zacząć.

**Żądana zmiana:** Propozycja prostszej ścieżki dla początkujących:

**Krok 1 — DISCOVERY MODE (najpierw to):**
```
□ Sieć tego komputera (ICMP ping + ARP)
□ Routery i switche (SNMP/SSH)
□ Oba (kombinacja)
```

**Krok 2 — INTERFACE + RANGE:**
```
Interfejs: [Pokaż dostępne] → dropdown
Zakres: [Auto suggest z maski] lub [ręczne]
```

**Krok 3 — URZĄDZENIA (tylko jeśli "Routery i switche"):**
```
[Dodaj urządzenie] [Profil dostępu] [Port]
```

**Krok 4 — REVIEW:**
```
Podgląd planu → [Sprawdź bez skanowania]
Plan OK? → [Rozpocznij odkrywanie]
```

---

## Plan Implementacji

### Faza 1: Tooltip na Nieaktywne Przyciski (4–5h)

**Plik:** `src/mapper/ui/widgets.py` + `src/mapper/ui/assets/panel.css`

```python
def button(label, button_id, **kwargs):
    # POPRZEDNIO:
    # return html.Button(label, id=button_id, **kwargs)
    
    # TERAZ:
    disabled = kwargs.pop('disabled', False)
    title = kwargs.pop('title', '')
    
    # Jeśli disabled, dodaj title/tooltip
    if disabled and title:
        btn = html.Button(label, id=button_id, disabled=True, title=title, **kwargs)
    else:
        btn = html.Button(label, id=button_id, disabled=disabled, **kwargs)
    
    return btn
```

**Callback w `panel.py`:**
```python
@app.callback(
    Output('save', 'title'),
    Output('prepare', 'title'),
    Output('start', 'title'),
    Input('project', 'value'),
    Input('form-project', 'data'),
    Input('source-mode', 'value'),
    Input('approval', 'data'),
    Input('editors-pending', 'data')
)
def button_tooltips(pid, loaded, mode, approval, editing):
    save_title = ''
    prepare_title = ''
    start_title = ''
    
    if not pid or loaded != pid:
        save_title = 'Wybierz projekt i poczekaj na wczytanie'
        prepare_title = 'Wybierz projekt i poczekaj na wczytanie'
        start_title = 'Wybierz projekt i poczekaj na wczytanie'
    elif editing:
        save_title = 'Zapisz lub porzuć edycję urządzenia/profilu'
        prepare_title = 'Zapisz lub porzuć edycję urządzenia/profilu'
        start_title = 'Zapisz lub porzuć edycję urządzenia/profilu'
    elif mode not in {'local', 'managed', 'combined'}:
        prepare_title = 'Wybierz sposób odkrywania'
        start_title = 'Wybierz sposób odkrywania'
    else:
        if control.offline:
            prepare_title = 'Tryb offline — użyj "Pokaż zapisany wynik"'
            start_title = 'Tryb offline — tylko podgląd resultów'
        elif not approval:
            start_title = 'Sprawdź konfigurację — bez skanowania'
    
    return save_title, prepare_title, start_title
```

---

### Faza 2: Błędy w Komunikacie Głównym (5–6h)

**Plik:** `src/mapper/ui/forms.py` + `panel.py`

Zamiast tylko wyświetlać błąd w `div#device-ip-status`, dodaj do `#message`:

```python
def show_error(code, field_name, suggestion):
    # Wyświetl w validation-error div
    validation_div = f'❌ {field_name}: {suggestion}'
    
    # I dodaj do głównego komunikatu
    message = f'⚠️ Błąd konfiguracji\n{field_name}: {suggestion}\nPopraw wartość i spróbuj ponownie.'
    
    return validation_div, message
```

**Przykład:**
```
Błąd: INVALID_CIDR
  Validation div: "❌ Zakres IPv4: Maska CIDR musi być 0–32 (wpisałeś /33)"
  Message: "⚠️ Błąd zakresu
           Zakres IPv4: Maska CIDR musi być 0–32 (wpisałeś /33).
           Popraw wartość w polu 'Zakres IPv4' i kliknij 'Sprawdź'."
```

---

### Faza 3: Badge i Stany (3–4h)

**Plik:** `layout.py` linia 91 + `panel.py` callback

```python
# layout.py
badge_text = 'OFFLINE — tylko podgląd zapisanych wyników' if control.offline else '✓ ONLINE — panel gotowy'
badge = html.Div(badge_text, className='badge', title='Offline: otwórz wyniki. Online: odkrywaj sieci.')

# panel.py callback
# Zaktualizuj badge dynamicznie w zależności od stanu
```

---

### Faza 4: Success Feedback (2–3h)

**Plik:** `panel.py` + `panel.css`

Po kliknięciu "Zapisz":
```python
@app.callback(
    Output('save', 'children'),
    Output('save', 'className'),
    Input('save', 'n_clicks'),
    State('project', 'value')
)
def save_feedback(n_clicks, pid):
    if n_clicks > 0:
        return '✓ Zapisano', 'button success'
        # Callback resetuje po 2 sekundach
    return 'Zapisz konfigurację', 'button'
```

---

### Faza 5: UX — Uproszczony Przepływ (8–10h) [OPCJONALNE]

**Propozycja:** Nowy layout zamiast całego formularza od razu:
- Wizard-like interface: Krok 1 → Krok 2 → Krok 3 → Podgląd → Start
- Albo: Collapsible sections domyślnie schowane, rozwijane na żądanie

---

## Kryteria Odbioru

✅ **Nieaktywny przycisk ma tooltip** — najechanie pokazuje powód  
✅ **Każdy błąd pojawia się w `#message`** — jasny, czytany od razu  
✅ **Badge jasno mówi OFFLINE vs ONLINE**  
✅ **Po "Zapisz" pojawia się `✓` feedback na 2 sekundy**  
✅ **Użytkownik bez znajomości kodu zna następny krok** z każdego stanu UI

---

## Prioritety

**P0 (musi być):** Tooltip na przyciski (Faza 1) + Błędy w #message (Faza 2)  
**P1 (powinno być):** Badge (Faza 3) + Success feedback (Faza 4)  
**P2 (może być):** Uproszczony flow (Faza 5)

---

## Następny Krok

1. Zatwierdzić plan
2. Wdrożyć Fazy 1–2 (9–11h) → test
3. Wdrożyć Fazy 3–4 (5–7h) → test  
4. Opcjonalnie Faza 5 po odbiorze
