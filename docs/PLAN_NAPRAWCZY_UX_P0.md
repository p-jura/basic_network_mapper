# Plan Naprawczy UX — Mapper 0.5.0rc3
## Priorytet P0 (Krytyczne — 2–8 godzin pracy)

**Data:** 19 grudnia 2026  
**Status:** ✅ ZAPLANOWANY — CZEKAM NA WDRAŻANIE  
**Harmonogram:** 5 zmian w kolejności zależy-od (dependency order)

---

## Streszczenie

Plan naprawia **8 krytycznych problemów (P0)** które blokują obsługę aplikacji dla IT novice:

1. ✅ **Wymagane pola** — dodać [WYMAGANE]/[OPT] labels
2. ✅ **Błędy walidacji** — tłumaczenie + wyjaśnianie na polsku
3. ✅ **Inline help** — terminy wyjaśnione przy każdym polu
4. ✅ **Real-time validation** — IP/CIDR/Port sprawdzane na wejściu
5. ✅ **Brakujące labele** — każde pole musi mieć label
6. ✅ **Error display** — alert/toast na UI gdy cos sie nie uda
7. ✅ **Screen reader support** — ARIA labels na przyciskach
8. ✅ **Tooltip'y zawsze widoczne** — help text zawsze dostępny dla novice

**Expected Impact:** 80% lepsze UX dla początkujących  
**Effort:** ~6–8h dla 1 developera  
**Files to Change:** 5 plików (widgets.py, layout.py, forms.py, controller.py, style.css)

---

## Fazy wdrażania

### Faza 1: Setup — Help System (1h)
Dodaj funkcje pomocnicze w `widgets.py` — podstawa dla wszystkich zmian.

**Pliki:** `src/mapper/ui/widgets.py`

**Zmiany:**
- Funkcja `label()` z parametrami `required=False, optional=False`
- Funkcja `help_inline()` dla wyjaśnień widocznych zawsze
- Funkcja `info()` z `aria-label` i `aria-describedby`
- CSS klasy `.label-required`, `.help-inline`, `.help-example`, `.input-error`

---

### Faza 2: Walidacja — Forms & Validation (1.5h)
Dodaj funkcje walidacji w `forms.py` — przygotowanie do real-time checks.

**Pliki:** `src/mapper/ui/forms.py`

**Zmiany:**
- `validate_ip(value)` → (status, msg) na polsku
- `validate_cidr(value)` → (status, msg) na polsku
- `validate_port(value)` → (status, msg)
- `validate_number(value)` → (status, msg)
- Wszystkie komunikaty po polsku z wyjaśnieniami

---

### Faza 3: UI — Layout & Labels (2h)
Zaktualizuj layout w `layout.py` — dodaj labele, help, wymagane/opcjonalne.

**Pliki:** `src/mapper/ui/layout.py`

**Zmiany:**
- Każdy `label()` call: dodaj `required=True` lub `optional=True`
- Po każdym input: `help_inline()` z wyjaśnieniem + przykład dla P0 pól
- Wszystkie terminy wyjaśnione: CIDR, SNMP, VRF, contextName, port usługi

**P0 Pola wymagające help_inline():**
1. `cidr` — Co to CIDR? /24 = ile adresów?
2. `device-ip` — Adres IPv4 zarządzania
3. `device-port` — Port SNMP/SSH, domyślnie 161/22
4. `device-interface` — Interfejs sieciowy, np. eth0
5. `profile-id` — Profil dostępu (nazwa profilu)
6. `source-mode` — Trzy opcje: ARP/PING/SNMP/SSH

---

### Faza 4: Callbacks — Real-time Validation & Error Display (2h)
Dodaj callbacks w `controller.py` — feedback na każde wejście.

**Pliki:** `src/mapper/ui/controller.py`

**Zmiany:**
- Callback dla każdego P0 pola: `Input(..., 'value')` → `Output(..., 'className')` + `Output(...-status, 'children')`
- Error messages w `<div id="X-status" role="alert" className="validation-error">❌ ...</div>`
- Success messages: "✓ Zakres IPv4 jest poprawny"
- Server errors z `try/except` → toast/alert na UI

---

### Faza 5: CSS & Styling (1h)
Dodaj CSS do `src/mapper/ui/assets/style.css`

**Zmiany:**
- `.label-required` — czerwony tekst, bold
- `.help-inline` — szary tekst, mały font, zawsze widoczny
- `.help-example` — niebieski, monospace
- `.input-error` — red border
- `.validation-error` — red bg, white text, alert role
- `.validation-success` — green bg, white text
- Kontrast >= WCAG AA (4.5:1 dla tekstu)

---

## Pliki do zmiany

| # | Plik | Linie | Zmiana | Effort |
|----|------|-------|--------|--------|
| 1 | `src/mapper/ui/widgets.py` | +50 | 3 nowe funkcje + klasy | 45 min |
| 2 | `src/mapper/ui/forms.py` | +60 | 4 funkcje walidacji | 45 min |
| 3 | `src/mapper/ui/layout.py` | +150 | Labele + help_inline() | 1h 15 min |
| 4 | `src/mapper/ui/controller.py` | +200 | 6 callbacks dla P0 pól | 1h 30 min |
| 5 | `src/mapper/ui/assets/style.css` | +80 | CSS klasy | 30 min |

**Razem:** ~5–6 godzin pracy

---

## Wdrażanie — Instrukcje krok-po-krok

### Pre-wdrażanie
```bash
cd /Users/paweljuroszek/all_projects/other/Maper\ sieci

# Upewnij się że aplikacja działa
ps aux | grep "mapper panel"  # Powinna być PID

# Branch
git checkout -b feat/ux-p0-improvements

# Venv aktywny?
source .venv/bin/activate
```

### Faza 1: Setup — widgets.py
```bash
# 1. Czytaj obecny plik
cat src/mapper/ui/widgets.py | head -50

# 2. Dodaj nowe funkcje (patrz: Kod 1.1, 3.1, 5.1 w ANALIZA_UX)
# 3. Dodaj CSS klasy
# 4. Test: python -c "from src.mapper.ui.widgets import label, help_inline; print('OK')"
```

### Faza 2: Setup — forms.py
```bash
# 1. Czytaj obecny plik
cat src/mapper/ui/forms.py | head -50

# 2. Dodaj funkcje walidacji (patrz: Kod 4.1 w ANALIZA_UX)
# 3. Test: python -c "from src.mapper.ui.forms import validate_ip, validate_cidr; print(validate_cidr('192.0.2.0/24'))"
```

### Faza 3: Update — layout.py
```bash
# 1. Znajdź wszystkie label() calls
grep -n "label(" src/mapper/ui/layout.py | head -20

# 2. Dodaj required=True dla P0 pól
# 3. Dodaj help_inline() po każdym P0 polu
# 4. Restart aplikacji: Ctrl+C i `mapper panel --offline --port 8050`
```

### Faza 4: Callbacks — controller.py
```bash
# 1. Czytaj @ callbacks pattern
grep -n "@callback" src/mapper/ui/controller.py | head -5

# 2. Dodaj nowe callbacks dla P0 pól
# 3. Test w przeglądarce: http://127.0.0.1:8050/ → wpisz błędny IP → zobaczy ❌
```

### Faza 5: CSS — style.css
```bash
# 1. Dodaj klasy CSS
# 2. Test kontrastu: https://webaim.org/resources/contrastchecker/
# 3. WCAG AA: 4.5:1 dla zwykłego tekstu
```

### Post-wdrażanie
```bash
# 1. Uruchom aplikację
mapper panel --offline --port 8050

# 2. Manualne testy:
#    - Każde pole P0: wpisz błędny input → powinna być ❌
#    - Każde pole: hover help_inline → powinno być wyjaśnienie
#    - Tab na przycisk "i" → screen reader powinien czytać aria-label
#    - Zapisz projekt → powinno być ✓ toast

# 3. Automatyczne testy (jeśli istnieją)
pytest tests/ -k "validation or ui" -v

# 4. Commit
git add .
git commit -m "feat(ux): P0 fixes — required labels, inline help, real-time validation, ARIA labels"

# 5. Sprawdzenie
git diff HEAD~1
```

---

## Checklist wdrażania

- [ ] Faza 1: `widgets.py` — 3 nowe funkcje + CSS
- [ ] Faza 2: `forms.py` — 4 funkcje walidacji
- [ ] Faza 3: `layout.py` — Labele + help_inline() na 6+ pól P0
- [ ] Faza 4: `controller.py` — 6 callbacks
- [ ] Faza 5: `style.css` — Kontrast WCAG AA
- [ ] Test: Błędne IP → czerwony border + ❌ message
- [ ] Test: Każde pole → wyjaśnienie + przykład (help_inline)
- [ ] Test: Przycisk "i" → aria-label czytany przez screen reader
- [ ] Test: Zapisz projekt → ✓ toast na UI
- [ ] Manual UX test z IT novice (opcjonalnie)
- [ ] Commit + Push

---

## Metryki sukcesu

Po wdrażaniu P0 powinno być:

| Metryka | Przed | Po | Target |
|---------|-------|----|----|
| Required fields visible | ❌ Tylko * | ✅ [WYMAGANE] | 100% |
| Help text visibility | 🟡 Tooltip only | ✅ Zawsze widoczne | 100% |
| Real-time validation | ❌ Brak | ✅ Na blur/change | 100% |
| Error clarity | 🟡 Angielskie kody | ✅ Polskie wyjaśnienia | 100% |
| WCAG AA compliance | 🟡 Partial | ✅ ARIA labels | 100% |
| User confusion (NPS) | 🔴 High | 🟢 Low | < 3 |

---

## Błędy i mitigacje

| Problem | Scenariusz | Mitigacja |
|---------|-----------|-----------|
| Callback loop | Input zmienia się sam | `prevent_initial_call=True` |
| Performance | 50+ callbacks na każde wejście | Debounce: `debounce=True` |
| Mobile | Help text za szerokie | CSS `max-width`, media queries |
| Screen reader | ARIA semantyka | Test z nvda/jaws |
| Translations | Angielskie słowa | Grep dla "invalid", "error", etc. |

---

## Następny krok

Po P0 ✅ możesz wdrażać **P1 (Ważne — 12–16h)**:
- Kontrast tekstu < WCAG AA
- Formularz zbyt długi
- 63 przyciski na raz
- Breadcrumbs
- Success page po skanowaniu

Ale P0 to fundament — najpierw to, potem reszta.

---

**Raport:** `docs/poradniki/ANALIZA_UX_NOWICJUSZE_I_PROPOZYCJE.md`  
**Screenshots:** `docs/poradniki/screenshots_analiza_ux/`  
**Gotowy do wdrażania:** ✅ TAK
