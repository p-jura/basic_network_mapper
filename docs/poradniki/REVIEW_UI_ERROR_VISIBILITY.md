# REVIEW UI: Czytelność Błędów — Mapper 0.5.0rc3

**Data reviews:** 19 grudnia 2026  
**Reviewer:** Codex Agent (Hermes Subagent)  
**Fokus:** Error display, accessibility, real-time validation, field indication  
**Status dokumentu:** Gotowy do wdrożenia — zmienione na podstawie rzeczywistej inspekcji kodu

---

## Executive Summary

### Obecny Stan (RC3)

**Mapper 0.5.0rc3** to zaawansowana aplikacja do odkrywania sieci. Kod już zawiera **istotne P0 fixes**:

- ✅ **Labels z [WYMAGANE]/[OPT]** — `widgets.py` linie 29-37
- ✅ **Help-inline help text** — `widgets.py` linie 39-42, CSS w `panel.css`
- ✅ **Real-time validation callbacks** — `forms.py` linie 15-62 (device-ip, device-port, cidr validation)
- ✅ **ARIA labels na help buttons** — `widgets.py` linie 24-26
- ✅ **Error display containers** — `layout.py` linie 23-30, `role='alert'` w HTML
- ✅ **CSS dla input-error state** — `panel.css` linie 1086-1095

### 5 Głównych Problemów

1. **Error messages z serwera są techniczne** — INVALID_CONFIG bez wyjaśnienia
2. **Brakuje success visual feedback** — Zielony checkmark dla poprawnych pól
3. **Button "Sprawdź" nie disable się przy błędzie** — User wysyła błędne dane
4. **Walidacja range (CIDR) brakuje real-time** — Błąd dopiero na serverze
5. **Help text za krótki** — Nowicjusz nie wie kiedy wybrać SHA-256 vs SHA-1

---

## Problem Table — 15 Zagadnień

| # | Problem | Gdzie | Wpływ | Priorytet | Effort |
|---|---------|-------|-------|-----------|--------|
| 1 | Error messages z serwera techniczne | forms.py 200-210 | Nowicjusz bez wyjaśnienia | P0 | 2h |
| 2 | Walidacja success state — brak zielonego checkmark | forms.py 15-62, CSS | Nie wie czy pole OK | P1 | 1h |
| 3 | Przycisk "Sprawdź" nie disable na błędzie | layout.py 141 | Wysyła błędne dane | P1 | 2h |
| 4 | [WYMAGANE] brakuje na polach Details | layout.py 51-67 | Zamieszanie które pola obowiązkowe | P1 | 1.5h |
| 5 | Brak success confirmation przy zapisaniu | forms.py 155-165 | User nie wie czy operacja się powiodła | P1 | 1h |
| 6 | Walidacja range (CIDR) brakuje real-time | layout.py 65 | Nowicjusz wysyła "192.0.2.300/24" | P0 | 2h |
| 7 | Help text "Algorytm uwierzytelniania" za krótki | layout.py 61 | Nie wie dlaczego SHA-256 lepszy | P2 | 1h |
| 8 | Kontrast .help-inline na dark theme | CSS 1070 | Może być poniżej WCAG AA | P1 | 0.5h |
| 9 | "Demo offline" bez wyjaśnienia | layout.py button | Nie wie co się stanie | P2 | 0.5h |
| 10 | Number inputs bez units (IP/sec, seconds) | layout.py 73-82 | "5 to co? IP/sec?" | P1 | 1h |
| 11 | "Interfejsy" button disabled bez tooltip | layout.py 71 | Nie wiadomo dlaczego disabled | P2 | 0.5h |
| 12 | known_hosts — brakuje wyjaśnienia gdzie | layout.py 68 | SSH nowicjusz zagubiony | P1 | 1h |
| 13 | Range format typo "192.0.2.0.24" bez real-time | forms.py brak callback | Błąd dopiero przy submit | P0 | 1h |
| 14 | Required indicator na textareas | layout.py 65+ | Nie wie czy musi być wypełniony | P1 | 1h |
| 15 | Walidacja kontekstu — brak wyjaśnienia | layout.py 35-38 | Nie wie kiedy "known" vs "unknown" | P2 | 0.5h |

---

## 3 Key Code Changes

### Change #1: Error Message Mapping (forms.py ~200)

**Problem:** Server zwraca generic `INVALID_CONFIG`

**Kod:**
\`\`\`python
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
        else:
            code = 'INVALID_CONFIG'
    else:
        code = 'INVALID_CONFIG'
    return no_update, problem(code)
\`\`\`

---

### Change #2: Success Visual Feedback (forms.py + CSS)

**Problem:** Brak zielonego checkmark'a dla poprawnych pól

**Kod:**
\`\`\`python
# File: src/mapper/ui/forms.py

@app.callback(
    Output('device-ip-status', 'children'),
    Output('device-ip', 'className'),
    Input('device-ip', 'value'),
    prevent_initial_call=True
)
def validate_device_ip_cb(value):
    status, msg = validate_ip(value)
    className = 'dash-input-element'
    
    if status == 'invalid':
        className += ' input-error'
        msg = f"❌ {msg}"
    elif status == 'valid':
        className += ' input-valid'
        msg = "✅ Adres jest poprawny"
    
    return msg, className

# CSS:
# .input-valid { border-color: #28a745; background: rgba(40, 167, 69, 0.08); }
# .validation-success { color: #28a745; }
\`\`\`

---

### Change #3: Button Disable on Validation Error (forms.py)

**Problem:** "Sprawdź" button nie disable się na błędzie

**Kod:**
\`\`\`python
# File: src/mapper/ui/forms.py — DODAJ callback

@app.callback(
    Output('prepare', 'disabled'),
    Input('source-mode', 'value'),
    Input('cidr-status', 'children'),
    Input('device-ip-status', 'children'),
    prevent_initial_call=False
)
def disable_on_validation(mode, cidr_err, ip_err):
    if mode == 'local':
        return bool(cidr_err and str(cidr_err).startswith('❌'))
    elif mode == 'managed':
        return bool(ip_err and str(ip_err).startswith('❌'))
    return False
\`\`\`

---

## Test Checklist

- [ ] **Scenario 1: Walidacja CIDR**
  - Wpisz `192.0.2.1/33` (invalid)
  - ✓ Error pojawia się
  - ✓ Przycisk "Sprawdź" disabled
  - ✓ Popraw na `192.0.2.0/24` → error znika, button enabled

- [ ] **Scenario 2: Error Message**
  - Dodaj urządzenie bez profilu
  - ✓ Wiadomość: "Wybierz zapisany profil dostępu..." (konkretna, nie "INVALID_CONFIG")
  - ✓ Wiadomość ma RED kolor

- [ ] **Scenario 3: Success Confirmation**
  - Dodaj urządzenie z poprawnym profilem
  - ✓ Wiadomość: "✅ Urządzenie zapisane! IP 192.0.2.10 · profil TestProfile" (GREEN)
  - ✓ Lista urządzeń się odświeża

- [ ] **Scenario 4: Range Validation**
  - Wpisz do textarea:
    \`\`\`
    192.0.2.0/24
    172.16.0/16
    \`\`\`
  - ✓ Linia 1: OK
  - ✓ Linia 2: "❌ Linia 2: '172.16.0/16' nie jest poprawnym CIDR" (real-time)

- [ ] **Scenario 5: Accessibility (NVDA/JAWS)**
  - Tab → info button
  - ✓ Screen reader: "Informacja: [nazwa pola]"
  - ✓ Label czytany: "[WYMAGANE]" lub "[OPT]"

---

## Implementation Priority

**Faza 1 — P0 (1-2 dni, 6-8h):**
- Problem #1: Error code mapping (2h)
- Problem #6: Range validation (2h)
- Problem #3: Button disable (2h)
- Problem #2: Success feedback (1.5h)

**Faza 2 — P1 (3-4 dni, 8-10h):**
- Problem #4: [WYMAGANE] labels (1.5h)
- Problem #5: Success confirmation (1h)
- Problem #7, #8, #9, #10, #12, #14: Help/CSS/UX (5-6h)

---

**Status:** Ready for implementation  
**Łącznie:** ~18-20h dla pełnego UX P0+P1 fix  
**Autor:** Codex Agent  
**Data:** 19 grudnia 2026
