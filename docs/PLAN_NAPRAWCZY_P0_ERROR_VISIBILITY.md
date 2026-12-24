# Plan Naprawczy — P0 Error Visibility Fixes

**Opracowany:** 19 grudnia 2026  
**Bazowany na:** REVIEW_UI_ERROR_VISIBILITY.md (15 problemów)  
**Cel:** Poprawić czytelność błędów dla IT novice  
**Effort:** 18–20h pracy  
**Status:** Gotowy do wdrażania

---

## Cel i Zakres

Mapper 0.5.0rc3 ma już P0 UX fixes (labels, inline help, ARIA), ale **brakuje kluczowych zmian:**

1. **Error messages są techniczne** — "INVALID_CONFIG" zamiast wyjaśnienia
2. **Button "Sprawdź" nie disable na błędzie** — user wysyła błędne dane
3. **Brakuje success visual feedback** — zielony checkmark dla poprawnych pól
4. **Range validation bez real-time** — błąd dopiero na serverze
5. **Help text za krótki** — zaawansowani parametry zamieszają

Priorytety: 3 P0 (8h) + 10 P1 (10h) = 18–20h

---

## Faza 1 — P0 Fixes (6–8h, 1–2 dni)

### P0.1: Error Code Mapping (2h)

**Plik:** `src/mapper/ui/forms.py` (~line 200)

**Problem:** Server zwraca generic `INVALID_CONFIG`

**Zmiana:**
```python
# POPRZEDNIO:
except (MapperError, ValueError, TypeError) as exc:
    return no_update, problem('INVALID_CONFIG')

# TERAZ:
except (MapperError, ValueError, TypeError) as exc:
    if isinstance(exc, MapperError):
        code = exc.code
    elif isinstance(exc, ValueError):
        error_str = str(exc).lower()
        if 'ipv4' in error_str:
            code = 'INVALID_SEED'
        elif 'port' in error_str:
            code = 'INVALID_PORT'
        elif 'cidr' in error_str:
            code = 'INVALID_CIDR'
        else:
            code = 'INVALID_CONFIG'
    else:
        code = 'INVALID_CONFIG'
    return no_update, problem(code)
```

**Test:**
- Wpisz `192.0.2.300` w device-ip → "❌ Nieprawidłowy adres IPv4"
- Wpisz `192.0.2.0/33` w cidr → "❌ Maska CIDR musi być 0–32"
- Nie zaznacz profil → "❌ Wybierz zapisany profil dostępu"

---

### P0.2: Range Validation Real-time (2h)

**Plik:** `src/mapper/ui/panel.py` (create_panel())

**Problem:** "192.0.2.300/24" — błąd dopiero na serverze

**Zmiana:** Dodaj callback walidacji CIDR w real-time:
```python
@app.callback(
    Output('cidr-status', 'children'),
    Output('cidr', 'className'),
    Input('cidr', 'value'),
    prevent_initial_call=True
)
def validate_cidr_live(value):
    from .forms import validate_cidr
    status, msg = validate_cidr(value)
    className = 'dash-input-element'
    if status == 'invalid':
        className += ' input-error'
        msg = f"❌ {msg}"
    return msg, className
```

**Test:**
- Wpisz do textarea:
  ```
  192.0.2.0/24
  172.16.0/16
  192.0.2.300/24
  ```
- Linia 1 OK, Linia 2 OK, Linia 3 → "❌ Linia 3: Nieprawidłowe IP"

---

### P0.3: Button Disable on Validation Error (2h)

**Plik:** `src/mapper/ui/panel.py` (create_panel())

**Problem:** Button "Sprawdź" wysyła błędne dane

**Zmiana:** Dodaj callback disable'u przycisku:
```python
@app.callback(
    Output('prepare', 'disabled'),
    Input('source-mode', 'value'),
    Input('cidr-status', 'children'),
    Input('device-ip-status', 'children'),
    Input('device-port-status', 'children'),
    prevent_initial_call=False
)
def disable_prepare_on_error(mode, cidr_err, ip_err, port_err):
    if mode == 'local':
        cidr_has_error = cidr_err and str(cidr_err).startswith('❌')
        return cidr_has_error
    elif mode == 'managed':
        ip_has_error = ip_err and str(ip_err).startswith('❌')
        port_has_error = port_err and str(port_err).startswith('❌')
        return ip_has_error or port_has_error
    return False
```

**Test:**
- Wpisz `192.0.2.300` w device-ip
- Button "Sprawdź" → disabled (szary)
- Popraw na `192.0.2.10` → button enabled (niebieski)

---

### P0.4: Success Visual Feedback (1.5h)

**Plik:** `src/mapper/ui/panel.py` + `src/mapper/ui/assets/panel.css`

**Problem:** Brak zielonego checkmark'a dla poprawnych pól

**Zmiana — Python:**
```python
@app.callback(
    Output('device-ip', 'className'),
    Input('device-ip-status', 'children'),
    prevent_initial_call=True
)
def update_device_ip_style(msg):
    className = 'dash-input-element'
    if msg and str(msg).startswith('❌'):
        className += ' input-error'
    elif msg and str(msg).startswith('✅'):
        className += ' input-valid'
    return className
```

**Zmiana — CSS (panel.css):**
```css
.input-valid {
    border-color: #28a745 !important;
    background: rgba(40, 167, 69, 0.08) !important;
}

.validation-success {
    color: #28a745;
    font-weight: 500;
}
```

**Test:**
- Wpisz `192.0.2.10` w device-ip
- Pole ma zielony border + "✅ Adres jest poprawny"
- Wpisz `192.0.2.300` → czerwony border + "❌ Nieprawidłowy adres IPv4"

---

## Faza 2 — P1 Fixes (8–10h, 3–4 dni)

### P1.1: [WYMAGANE] Labels na Details (1.5h)

**Plik:** `src/mapper/ui/layout.py` (sekcja "Device Details")

**Problem:** Niewidoczne które pola obowiązkowe

**Zmiana:**
- Każde obowiązkowe pole: `label(..., required=True)`
- Każde opcjonalne pole: `label(..., optional=True)`

**Pola P1:**
- profile-id, profile-type, profile-user-env, profile-community-env
- profile-auth-env, profile-priv-env, interface, rate, parallel, timeout

---

### P1.2: Success Confirmation Toast (1h)

**Plik:** `src/mapper/ui/panel.py`

**Problem:** User nie wie czy operacja się powiodła

**Zmiana:** Dodaj callback success notification:
```python
@app.callback(
    Output('success-toast', 'is_open'),
    Output('success-toast', 'children'),
    Input('device-add-output', 'children'),
    prevent_initial_call=True
)
def show_success(result):
    if result and 'success' in str(result).lower():
        return True, f"✅ Urządzenie zapisane! {result}"
    return False, ""
```

---

### P1.3: Help Text Improvements (5–6h)

**Plik:** `src/mapper/ui/layout.py` (sekcja "Advanced")

**Problemy:**
- "Algorytm uwierzytelniania" — nie wiadomo kiedy SHA-256 vs SHA-1
- "known_hosts" — nie wiadomo gdzie znaleźć
- "Demo offline" — nie wiadomo co się stanie

**Zmiana — Help text:**
```python
help_inline(
    "Algorytm szyfrowania dla SNMP v3",
    "Używaj SHA-256 dla nowych urządzeń (bezpieczniej). SHA-1 dla starego sprzętu."
)

help_inline(
    "Ścieżka do pliku known_hosts (SSH)",
    "Zazwyczaj: ~/.ssh/known_hosts — zawiera podpisy publicznych kluczy hostów"
)

help_inline(
    "Tryb Demo — tylko lokalna konfiguracja",
    "Bez połączenia do rzeczywistych urządzeń. Dobry do testów interfejsu."
)
```

---

### P1.4–P1.10: Pozostałe Fixes (2–3h)

- **P1.4:** Number inputs bez units (0.5h) → dodaj `placeholder="IP/sec"`
- **P1.5:** "Interfejsy" button disabled bez tooltip (0.5h) → dodaj `title="Włącz SNMP aby skanować"`
- **P1.6–P1.10:** Pozostałe etykiety i help text (1–2h)

---

## Faza 3 — Testing & QA (2–3h)

### Manual Test Checklist

```
Scenario 1: Walidacja CIDR
  [ ] Wpisz 192.0.2.1/33 → error pojawia się
  [ ] Przycisk "Sprawdź" disabled
  [ ] Popraw na 192.0.2.0/24 → error znika, button enabled

Scenario 2: Error Message
  [ ] Dodaj urządzenie bez profilu
  [ ] Wiadomość: "Wybierz zapisany profil dostępu..." (konkretna)
  [ ] Wiadomość ma RED kolor

Scenario 3: Success Confirmation
  [ ] Dodaj urządzenie z poprawnym profilem
  [ ] Wiadomość: "✅ Urządzenie zapisane!" (GREEN)
  [ ] Lista urządzeń się odświeża

Scenario 4: Range Validation
  [ ] Wpisz do textarea:
      192.0.2.0/24
      172.16.0/16
      192.0.2.300/24
  [ ] Linia 1–2 OK, linia 3 "❌ Linia 3: Nieprawidłowe IP"

Scenario 5: Accessibility
  [ ] Tab → info button
  [ ] Screen reader czyta aria-label
  [ ] Label czytany: "[WYMAGANE]" lub "[OPT]"
```

---

## Implementacja — Workflow

### Step 1: Czytaj Skill

```bash
skill_view(name='mapper-ux-p0-fixes')
```

### Step 2: Wdrażaj Faza 1 (P0, 6–8h)

Zlecenie: Zaimplementuj P0.1–P0.4 z tego planu (error mapping, range validation, button disable, success feedback)

Effort: 2h + 2h + 2h + 1.5h = 7.5h

### Step 3: Wdrażaj Faza 2 (P1, 8–10h)

Zlecenie: Zaimplementuj P1.1–P1.10 z tego planu (labels, help text, success toast)

Effort: 1.5h + 1h + 5–6h + 2–3h = 9.5–11h

### Step 4: Testing (2–3h)

Manualne testy 5 scenariuszy na live aplikacji.

### Step 5: Commit & Raport

```
git add -A
git commit -m "feat(ux): P0 error visibility fixes — error mapping, real-time validation, button disable, success feedback"
```

---

## Metryki Sukcesu

✅ **15 problemów niezależnie sprawdzonych**
✅ **Wszystkie P0 i P1 fixes wdrożone**
✅ **5 scenariuszy testowych PASS**
✅ **WCAG 2.1 AA kontrast potwierdzony**
✅ **Error messages po polsku i czytelne**
✅ **Button disable na błędzie**
✅ **Success visual feedback (zielony checkmark)**
✅ **Range validation real-time**

---

## Harmonogram

| Faza | Effort | Czas | Status |
|------|--------|------|--------|
| P0 Fixes | 7.5h | 1–2 dni | Gotowe |
| P1 Fixes | 9.5–11h | 3–4 dni | Gotowe |
| Testing | 2–3h | 1 dzień | Gotowe |
| **RAZEM** | **18–20h** | **1–2 tygodnie** | **GO** |

---

**Następny krok:** Zatwierdzić plan i zlecić wdrażanie Faza 1 (P0, 6–8h).

