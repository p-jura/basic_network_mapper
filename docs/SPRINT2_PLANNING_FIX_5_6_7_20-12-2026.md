# SPRINT 2 PLANNING — FIX #5-7

**Data:** 20 grudnia 2026  
**Po Sprint 1:** All 4 FIX'y na produkcji  
**Sprint 2 scope:** 3 kolejne FIX'y  
**Planned effort:** 5–7h

---

## Sprint 2 Overview

Po Sprint 1, następne 3 FIX'y:

1. **FIX #5: Collapsible dla zaawansowanych** (1–2h)
2. **FIX #6: Progress bar + ETA** (2–3h)
3. **FIX #7: Export dropdown** (1–2h)

---

## FIX #5: Collapsible dla Zaawansowanych — 1–2h

### Problem

Sekcja "4. Limity i powtarzanie" zawiera 7 pól:
- rate, parallel, timeout, repeat, repeat-interval
- Zamieszenie dla początkujących

### Rozwiązanie

Zamiast zawsze widoczne → HTML `<details>` collapsible:

```html
<details open=false>
  <summary>⚙️ Limity i powtarzanie (zaawansowane)</summary>
  <!-- rate, parallel, timeout, repeat fields -->
</details>
```

**Before:** 60+ pól widocznych  
**After:** ~20 pól (details collapsed)  
**Reduction:** 67% less overwhelming

---

## FIX #6: Progress Bar + ETA — 2–3h

### Problem

Użytkownik uruchamia skanowanie:
- Brak informacji czy coś się dzieje
- Brak ETA
- Brak liczby znalezionych hostów
- Status text jest mały

### Rozwiązanie

Dodaj progress bar + live stats:

```
Skanowanie: 45% (2m 30s pozostało)
Znalezione: 23 hosty, 15 switche, 3 routery
━━━━━━━━━━━━━━━━━━━━ 45% ━━━━━━━━━
```

**New callback:** `update_progress_bar()`

Impact:
- Real-time feedback
- User knows ETA
- Host count motivation
- Professional UX

---

## FIX #7: Export Dropdown — 1–2h

### Problem

Section "6. Mapa i wyniki" ma 5 export buttons:
- PNG, SVG, Eksport, Pobierz kopię
- Zamieszenie

### Rozwiązanie

Merge wszystkie w dropdown:

```
Eksport: [dropdown ▼]
├─ 📊 PNG widoku
├─ 📄 SVG widoku
├─ 📋 Topologia JSON
├─ 📊 Urządzenia CSV
├─ 🔗 Relacje CSV
├─ 📁 Źródła JSON
├─ 📝 Obserwacje CSV
└─ 💾 Pobierz kopię
```

**Before:** 4 button'y + dropdown  
**After:** 1 dropdown (menu pattern)  
**Reduction:** 50% mniej button'ów

---

## Sprint 2 Timeline

**Day 1 (3–4h):**
- 09:00–09:30: Planning
- 09:30–10:30: FIX #5 Collapsible
- 10:30–11:00: Compile + test
- 11:00–12:00: FIX #6 Progress skeleton

**Day 2 (2–3h):**
- 14:00–15:30: FIX #6 Progress finish
- 15:30–16:30: FIX #7 Export dropdown
- 16:30–17:00: Integration test
- 17:00–17:30: Documentation

**Total: 5–7h** (similar to Sprint 1)

---

## Success Criteria

### FIX #5: Collapsible
- [ ] Details tag renders
- [ ] Summary visible
- [ ] Click → expand/collapse works
- [ ] No form data loss

### FIX #6: Progress Bar
- [ ] Renders during scan (0-100%)
- [ ] ETA calculated (±10% accuracy)
- [ ] Host count increments live
- [ ] No performance lag

### FIX #7: Export Dropdown
- [ ] Dropdown renders all 8 options
- [ ] Select → download works
- [ ] Same exports as before
- [ ] No breaking changes

---

## Dependencies

**None new.**
- Collapsible: Native HTML `<details>`
- Progress: Native Dash (dcc.Progress)
- Dropdown: Native dcc.Dropdown

---

## Effort: 5–7h (similar pace to Sprint 1)

---

## Sprint 2 Ready? ✅

- [x] Sprint 1 deployed
- [x] FIX #5-7 designed
- [x] Implementation plans written
- [x] Effort estimates realistic
- [x] No blockers

**Status: Ready to start!** 🚀

---

## Next Session

When Sprint 2 starts:

```bash
git checkout main && git pull
git checkout -b feat/ui-ux-sprint2-fixes
# Implement FIX #5, #6, #7
# Test on live
# Merge to main
```

---

**Sprint 2 is planned.** Start anytime after Sprint 1 is live and stable.
