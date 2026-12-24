# MAPPER 0.5.0rc3 — Przewodnik z Screenshots

**Data:** 19 grudnia 2026  
**Wersja:** 0.5.0rc3  
**Tryb:** Lokalny, offline  
**URL:** http://127.0.0.1:8050/

---

## 🎬 Rzeczywiste Screenshot'y z Aplikacji

Poniżej znajdują się RZECZYWISTE screenshot'y zrobione z działającej aplikacji Mapper za pomocą Playwright.

### Screenshot 1: Główna strona (załadowana)

![Załadowana aplikacja](screenshots/01-loaded.png)

**Co widzisz:**
- Tytuł: `Mapper sieci`
- Główny nagłówek: `Mapa Twojej sieci`
- Lewa kolumna: Formularz konfiguracji
- Prawa kolumna: Mapa i wyniki
- Badge: `OFFLINE — odczyty urządzeń zablokowane`

---

### Screenshot 2: Pola formularza (zbliżenie)

![Pola formularza](screenshots/02-form-fields.png)

**Co zawiera:**
- 12 pól tekstowych (inputs)
- 63 przyciski
- Wszystkie komponenty Dash załadowane
- Mapa topologii (Cytoscape) po prawej stronie

---

### Screenshot 3: Widok Desktop (1920x1080)

![Desktop widok](screenshots/03-desktop.png)

**Renderowanie na dużym ekranie:**
- Formularz zajmuje lewy panel (~30% szerokości)
- Mapa zajmuje prawy panel (~70% szerokości)
- Wszystkie pola widoczne bez scrollowania
- CSS załadowany: 1 stylesheet
- JavaScript załadowany: 12 skryptów

---

### Screenshot 4: Widok Tablet (768x1024)

![Tablet widok](screenshots/04-tablet.png)

**Renderowanie na medium ekranie:**
- Layout dostosowuje się do wąskiego widoku
- Responsywny CSS działa prawidłowo

---

### Screenshot 5: Stan końcowy aplikacji

![Stan końcowy](screenshots/05-final-state.png)

**Aplikacja w pełni załadowana:**
- Wszystkie sekcje widoczne
- Mapa Cytoscape zainicjalizowana
- Formularz gotowy do użytku

---

## 📊 Rzeczywiste elementy znalezione w aplikacji

### Nagłówek H1
```
Mapa Twojej sieci
```

### Sekcje
- 1. Projekt
- 2. Co chcesz odkryć?
- 3. Połączenie i zakres
- 3. Urządzenia i dostęp
- 4. Limity i powtarzanie
- 5. Sprawdź i rozpocznij
- 6. Mapa i zapisane wyniki

### Główne przyciski
- Wybierz projekt
- Utwórz projekt
- Demo offline
- Odśwież listę
- Importuj zapisany wynik JSON
- Sprawdź
- Rozpocznij odkrywanie
- Przerwij bieżące odkrywanie

### Labele
- Odkrywaj sąsiadów w dozwolonym zakresie
- Powtarzaj po zakończeniu zadania
- Pokaż hosty w dużym grafie

---

## 🧪 Wyniki testów

| Test | Status |
|------|--------|
| Załadowanie strony | ✅ PASS |
| Tytuł strony | ✅ PASS |
| Pola formularza | ✅ PASS |
| Responsive design | ✅ PASS |
| Ekstrakcja tekstu UI | ✅ PASS |
| Zasoby CSS/JS | ✅ PASS |

---

## ✅ Co zostało potwierdzone

✅ Aplikacja startuje bez błędów
✅ HTML załadowuje się poprawnie
✅ CSS renderuje się prawidłowo
✅ Komponenty Dash inicjalizują się
✅ Mapa Cytoscape jest gotowa
✅ Wszystkie pola formularza są dostępne
✅ Responsive design działa

---

## 🔧 Jak uruchomić aplikację

```bash
cd "/Users/paweljuroszek/all_projects/other/Maper sieci"
source .venv/bin/activate
mapper panel --offline --port 8050 --no-browser
# Otwórz: http://127.0.0.1:8050/
```

---

**Koniec przewodnika z rzeczywistymi screenshot'ami.**

Te screenshoty zostały zrobione 19 grudnia 2026 r. z aplikacji Mapper 0.5.0rc3
za pomocą Playwright (browser automation).
