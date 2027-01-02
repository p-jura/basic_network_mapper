# Design Prompt — Mapper sieci v0.5.0rc3

Materiał roboczy sprzed zatwierdzenia Phase 2. Dla zmian obecnego panelu użyj
[zatwierdzonej makiety](DESIGN_UI_PHASE2.html) i [planu odbioru](docs/plans/PLAN_UI_PHASE2.md).

## Kontekst aplikacji

**Mapper sieci** to desktop aplikacja (Python 3.13 + Dash) do mapowania lokalnych sieci IPv4.
- **Cel**: Odkrywanie i wizualizacja urządzeń, interfejsów, połączeń
- **Tryb**: Offline (bez internetu), dark mode
- **Użytkownik**: Administrator sieci, inżynier sieciowy
- **Język UI**: Polski

## Architektura UI

### Layout (2-column, responsive)
```
┌─────────────────────────────────────────────────────────────────┐
│ HEADER (44px): Logo | Title | OFFLINE Badge | Buttons | Menu   │
├──────────────────┬──────────────────────────────────────────────┤
│  SIDEBAR (280px) │  MAIN CONTENT (1fr)                         │
│  - Settings      │  - Cytoscape Graph (network viz)           │
│  - Buttons       │  - Results table                           │
│  - Toggles       │  - Export/Save buttons                     │
└──────────────────┴──────────────────────────────────────────────┘
```

## Problemy do naprawy

1. **Header layout** — Elementy nie wyrównane, devider wchodzi na buttony
2. **Sidebar spacing** — Zbyt mały margin/padding, tekst za mały
3. **Typography** — H3 14px (powinno 16px), Body 12px (powinno 13px)
4. **Overflow** — Panel wychodzi poza ekran
5. **Visual hierarchy** — Elementy nie odróżnialne

## Design Guidelines

### Spacing System (8px grid)
- 4px: minimal
- 8px: button padding, minor gaps
- 12px: input padding, section gaps
- 16px: header padding, section gaps
- 20px: major sections
- 24px: form-section margins

### Typography
- H1/Title: 18px bold
- H3/Headers: **16px** (zwiększone z 14px)
- Body/Labels: **13px** (zwiększone z 12px)
- Monospace (code): 12px

### Colors (Dark Mode)
- BG: #0b1520
- Surface: #1a2635
- Border: #293d54
- Text: #e5edf3
- Accent: #4a9eff

### Components
- Header: **44px** height
- Sidebar: 280px width
- Button: 36px height (zmienione z 32px)
- Input: 32px height
- Form-section: 24px margin-bottom (zmienione z 20px)
- Modal: 500-600px width

## Deliverables

1. High-fidelity mockup (desktop/tablet/mobile)
2. Component library
3. CSS/HTML code
4. Spacing documentation
5. Accessibility notes (WCAG AAA)

---
**Status**: Design phase - ready for tool selection
