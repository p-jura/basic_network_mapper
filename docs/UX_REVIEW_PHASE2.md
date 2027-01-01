# UX Review — Mapper sieci Phase 2

**Data:** 2027-01-01  
**Wersja aplikacji:** 0.5.0rc3  
**Viewport testowy:** 1366×768  
**Porównanie:** działająca aplikacja (http://127.0.0.1:8050) vs makieta DESIGN_UI_PHASE1.html

---

## 1. Co działa dobrze w obecnej aplikacji

1. **Ciemny motyw** — spójny, profesjonalny, dopasowany do narzędzia sieciowego. Kontrast tekstu na tle wystarczający.
2. **Layout 3-kolumnowy** (sidebar / mapa / szczegóły) — klasyczny wzorzec znany z Wireshark, Grafana. Dobrze rozdziela konfigurację od wyników.
3. **Rail menu (3 przyciski → popup)** — oszczędza miejsce w sidebarze, nie zmusza do scrollowania całej strony.
4. **Zakresy zarządzania zawsze widoczne** — krytyczne pole bezpieczeństwa nie jest ukryte w popupie. Zgodne z AGENTS.md.
5. **Modale dla edycji profili/urządzeń** — dobrze izolują złożone formularze od głównego layoutu.
6. **Tooltips na przyciskach** — zapewniają kontekst bez zaśmiecania UI.
7. **Legenda grafu** — jasno wyjaśnia znaczenie linii (LLDP, dowody, kandydaci).
8. **Sekcja eksportu** — kompletna, oferuje wiele formatów.

## 2. Problemy UX

### HIGH — Blokujące efektywny workflow

| # | Problem | Uzasadnienie |
|---|---------|-------------|
| H1 | **Brak wizualnej kolejności kroków** — Sidebar nie komunikuje sekwencji „1→2→3→Skanuj". Operator nie wie, od czego zacząć. | Angry IP Scanner: linearna sekwencja IP range → Start. Tu 3 przyciski wyglądają jak równoważne opcje, nie jak kroki. |
| H2 | **Przycisk SKANUJ SIEĆ poniżej foldu** — Na viewport 768px „Sprawdź i rozpocznij" wymaga scrollowania sidebara. Główna akcja jest niewidoczna. | Każde narzędzie scan: przycisk Start jest stale widoczny (Angry IP, Nmap Zenmap). |
| H3 | **Disabled SKANUJ bez wyjaśnienia** — Przycisk disabled (opacity 0.4) bez informacji *dlaczego*. Operator nie wie, co musi uzupełnić. | UX best practice: disabled button + tooltip/inline text z warunkami odblokowania. |
| H4 | **Stan pusty mapy nie prowadzi do akcji** — „Wczytaj mapę." to tekst bierny. Brak CTA (np. „Wybierz projekt aby rozpocząć"). | Portainer/Grafana: puste stany zawierają przycisk/link do następnego kroku. |
| H5 | **Brak wskaźnika postępu konfiguracji** — Operator skonfigurował tryb, ale sidebar tego nie pokazuje. Nie widać, które kroki są ukończone. | Wizardy instalacyjne, Grafana onboarding — checkmarki/ikony statusu przy krokach. |

### MED — Obniżają jakość doświadczenia

| # | Problem | Uzasadnienie |
|---|---------|-------------|
| M1 | **Project bar na pełną szerokość** — „Nazwa nowego projektu" zajmuje całą szerokość pod headerem. Tworzenie projektu jest rzadką akcją, nieproporcjonalnie eksponowaną. | Portainer: selektor projektu w headerze, tworzenie w dropdown/modal. |
| M2 | **Popup fixed position (left:264px)** — Na szerszych/węższych ekranach popup jest odłączony od przycisku-wyzwalacza. Brak strzałki/wskaźnika kierunku. | Popovers powinny być wizualnie powiązane z elementem otwierającym. |
| M3 | **Textarea „Dozwolone zakresy" wysoka na sidebarze** — Zajmuje ~120px wysokości, spychając sekcję „Sprawdź i rozpocznij" poniżej foldu. | Pole powinno być kompaktowe (2 wiersze max) z expand-on-focus. |
| M4 | **Filtry mapy w jednym rzędzie wrap** — Na viewport 1366px filtry zawijają się i zajmują 2-3 rzędy. Checkbox „Pokaż hosty" wygląda jak tekst, nie jak kontrolka. | Wireshark: filtry w jednym pasku z clear. Grafana: dropdown filtrów. |
| M5 | **Brak visual feedback po „Zapisz konfigurację"** — Animacja fadeInOut 3s jest subtelna i łatwo ją przeoczyć. | Toast/snackbar z wyraźnym kolorem sukcesu i dłuższym czasem wyświetlania. |
| M6 | **Header info chaotyczny** — Wersja, LIVE badge, info projektu, draft indicator — wszystko w jednym rzędzie bez separacji. | Grupowanie: [brand + wersja] | [status] | [projekt info]. |

### LOW — Kosmetyczne / nice-to-have

| # | Problem | Uzasadnienie |
|---|---------|-------------|
| L1 | **Ikony emoji (⚙🖥⚡💾🔄)** — Rendering zależy od platformy, mogą nie wyglądać spójnie. | SVG ikony lub Unicode symbole z fallback. |
| L2 | **Sekcja eksportów wizualnie płaska** — Dwa rzędy dropdownów + przycisków bez grupowania. | Zgrupuj „obraz" i „dane" jako osobne bloki. |
| L3 | **Footer z autorem** — Zajmuje miejsce, nie dodaje wartości operacyjnej. | Przenieść do „O programie" / tooltip na wersji. |
| L4 | **Brak skrótu klawiszowego** — Ctrl+Enter do uruchomienia skanu, Escape do zamknięcia popupów. | Profesjonalne narzędzia (Wireshark, DevTools) mają skróty. |

## 3. Wnioski z porównania z innymi narzędziami

### Angry IP Scanner
- **Siła:** Linearny, oczywisty przepływ: zakres → Skanuj → wyniki. Zero kognitywnego obciążenia.
- **Wniosek dla Mappera:** Sidebar powinien komunikować kroki w kolejności (1. Tryb → 2. Sieć/Urządzenia → 3. Skanuj). Przycisk Start zawsze widoczny.

### Wireshark
- **Siła:** Panel boczny z listą interfejsów = jeden klik do startu. Filters bar jest kompaktowy i stale widoczny. Rozdzielenie capture vs display.
- **Wniosek dla Mappera:** Główna sekcja robocza (mapa) powinna dominować. Konfiguracja to setup-once, nie stała interakcja — sidebar może być zwężony po konfiguracji.

### Grafana / Portainer (dashboardy DevOps)
- **Siła:** Empty states z CTA. Selector projektu w headerze, nie w osobnym barze. Stepper/wizard dla onboardingu. Breadcrumbs dla kontekstu.
- **Wniosek dla Mappera:** Pusty stan mapy powinien prowadzić użytkownika. Selektor projektu w headerze. Stepper z krokami konfiguracji.

## 4. Propozycje zmian pogrupowane tematycznie

### A. Workflow — Stepper w sidebarze
1. **Numerowane kroki konfiguracji** (1. Wybierz projekt → 2. Tryb odkrywania → 3. Konfiguracja sieci/urządzeń → 4. Sprawdź i skanuj)
2. **Wizualny status kroków** — ikona ✓/⚠/○ przy każdym kroku (ukończony / wymaga uwagi / nierozpoczęty)
3. **Przycisk SKANUJ SIEĆ sticky na dole sidebara** — zawsze widoczny, nie wymaga scrollowania
4. **Disabled state z inline reason** — pod przyciskiem tekst „Wybierz projekt i tryb odkrywania"

### B. Layout — Kompaktyfikacja
5. **Selektor projektu w headerze** — dropdown + „+ Utwórz" w jednym rzędzie headera, bez osobnego project-bar
6. **Textarea zakresów — kompaktowa** (2 wiersze, expand on focus do 4)
7. **Sekcja „Sprawdź i rozpocznij" → „Uruchom"** — krótszy nagłówek, mniej tekstu pomocniczego

### C. Empty states i feedback
8. **Pusty stan mapy z CTA** — „Wybierz projekt i skonfiguruj sieć, aby rozpocząć skanowanie" z przyciskiem/strzałką kierującą do sidebara
9. **Toast/snackbar dla sukcesu zapisu** — wyraźny, 5s, z przyciskiem zamknięcia
10. **Progress indicator w sekcji status** — ile warunków spełniono (np. „2/4 wymaganych kroków")

### D. Popupy i modalne
11. **Popup connected to trigger** — strzałka/wskaźnik łączący popup z przyciskiem
12. **Animacja otwarcia/zamknięcia** — fade + slide, nie instant display:block/none
13. **Overlay backdrop dla popupów** — click-outside-to-close, delikatne przyciemnienie

### E. Filtry i eksport
14. **Filtry mapy w toolbar-bar** — jeden rząd, dropdown „Więcej filtrów" dla rzadkich opcji
15. **Eksport zgrupowany** — „Eksport obrazu" i „Eksport danych" jako dwie grupy z etykietami
