# Deployment Faza 1 — Raport Uruchomienia

Raport historyczny. Do dzisiejszych prób i wyboru portu użyj
[procedury offline w planie Phase 2](plans/PLAN_UI_PHASE2.md). Polecenia i
identyfikatory procesów poniżej dotyczą opisanej wówczas wersji.

**Data:** 19 grudnia 2026  
**Branch:** main  
**Commit:** d989dd8f1a1c8107e61909048a0b8fe608be3b77  
**Status:** ✅ Aplikacja startuje i nasłuchuje prawidłowo

---

## 1. Komenda Uruchomienia

```bash
cd "/Users/paweljuroszek/all_projects/other/Maper sieci"
python3 -m mapper.ui.server
```

**Opis:**
- Moduł: `mapper.ui.server` (punkt wejścia aplikacji Dash)
- Uruchamia lokalny serwer HTTP z interfejsem użytkownika
- Aplikacja zamiast `mapper panel --offline` — komenda `mapper panel` nie jest w repo jako zainstalowany skrypt (jest możliwością w przyszłości)

---

## 2. Proces i Port

| Parametr | Wartość |
|----------|---------|
| **PID** | 67258 |
| **Port** | 8050 |
| **URL** | http://127.0.0.1:8050 |
| **Host** | localhost (localhost-only binding) |
| **Stan** | ✅ Nasłuchuje i odpowiada (HTTP 200 OK) |

---

## 3. Weryfikacja Startu

```bash
# Potwierdzenie HTTP 200
curl -I http://127.0.0.1:8050

# Odpowiedź:
# HTTP/1.1 200 OK
# Server: Werkzeug/3.1.9 Python/3.13.0
# Content-Type: text/html; charset=utf-8
```

Aplikacja zwraca pełny HTML Dash (React entry point, zasoby CSS/JS) — loader pokazuje "Loading...".

---

## 4. Instrukcja dla Użytkownika — Otwarcie w Przeglądarce

### Krok 1: Upewnij się że aplikacja biegnie
```bash
ps aux | grep mapper.ui.server
# Powinna pokazać: python3 -m mapper.ui.server
```

### Krok 2: Otwórz w przeglądarce

**Opcja A: Automatycznie (macOS)**
```bash
open http://127.0.0.1:8050
```

**Opcja B: Ręcznie**
- Uruchom przeglądarkę (Chrome, Safari, Firefox)
- Wklejadres w pasek URL:  
  ```
  http://127.0.0.1:8050
  ```
- Naciśnij Enter

**Opcja C: Z terminala (Linux/macOS)**
```bash
# Firefox
firefox http://127.0.0.1:8050

# Chrome
chrome http://127.0.0.1:8050

# Safari (z AppleScript)
osascript -e 'open location "http://127.0.0.1:8050"'
```

### Krok 3: Czekaj na pełne załadowanie
- Strona wyświetli "Loading..." przez kilka sekund (React komponent się inicjalizuje)
- Po załadowaniu powinna być widoczna aplikacja: dashboard, opcje odkrywania sieci, itp.

---

## 5. Testowanie P0 Error Visibility Fixes

Commit **d989dd8** zawiera: `feat(ux): P0 error visibility fixes — error mapping, range validation, button disable, success feedback`

### Scenariusze do przetestowania:

#### A. **Button Disable** — sprawdź że przycisk jest wyłączony w stanie błędu
1. Otwórz aplikację
2. Spróbuj uruchomić odkrywanie bez wybranego zakresu lub z błędnym adresem
3. **Oczekiwane:** Przycisk Discovery/Scan powinien być **disabled** (szary, nieaktywny), błąd powinien być wyświetlony

#### B. **Error Mapping** — pokaż rzeczywiste komunikaty błędów
1. Podaj niewłaściwy zakres IP (np. `999.999.999.999`)
2. Spróbuj połączyć się z niedostępnym hostem
3. **Oczekiwane:** Aplikacja pokazuje konkretny komunikat błędu (nie ogólne "Something went wrong")

#### C. **Range Validation** — walidacja zakresu przed wysłaniem
1. Wpisz niepoprawny format: `192.168.1.xxx` lub `192.168.1.0-999`
2. Naciśnij "Start Discovery"
3. **Oczekiwane:** Błąd pojawia się *przed* wysłaniem żądania, przycisk jest wyłączony

#### D. **Success Feedback** — potwierdzenie sukcesu
1. Uruchom odkrywanie na lokalnym zakresie (np. `127.0.0.1/32`)
2. Czekaj na wynik
3. **Oczekiwane:** Zielony komunikat potwierdzenia, ilość znalezionych urządzeń, lista wyników

#### E. **Button State Transitions**
- Obserwuj zmianę przycisku:
  - `[Załadowanie...]` podczas skanowania (spinner)
  - `[Wyłączony]` przy błędzie
  - `[Aktywny]` gdy formularz jest poprawny

---

## 6. Dodatkowe Sprawdzenia

### Logi aplikacji (konsola)
Uruchom w terminalu i obserwuj output:
```bash
python3 -m mapper.ui.server
# Powinna pokazywać: INFO:werkzeug:..., INFO:mapper.ui...
```

### Cache/Assets
Jeśli CSS/JS się nie załadowuje prawidłowo:
```bash
# Oczyść cache przeglądarki (F12 → Application → Clear Storage)
# lub uruchom nowe okno incognito
```

### Zatrzymanie aplikacji
```bash
# Znalezź proces
ps aux | grep mapper.ui.server | grep -v grep

# Zatrzymaj (graceful SIGTERM)
kill -TERM <PID>

# Jeśli nie odpowiada (ostateczność)
kill -9 <PID>
```

---

## 7. Stany i Troubleshooting

| Stan | Objawy | Rozwiązanie |
|------|--------|------------|
| **Aplikacja startuje** | HTTP 200, HTML załadowany | ✅ Normalnie — otwórz przeglądarkę |
| **Port zajęty (Address already in use)** | `OSError: [Errno 48] Address already in use` | `kill -TERM <PID>` poprzedniego procesu lub zmień port: `DASH_PORT=8051 python3 -m mapper.ui.server` |
| **Moduł nie znaleziony** | `ModuleNotFoundError: mapper` | `pip install -e .` w repo, lub sprawdź venv |
| **CSS/JS się nie ładuje** | HTML ładuje się, ale brak stylów/funkcji | Oczyść cache przeglądarki, sprawdź console (F12) |
| **React nie inicjalizuje** | Wciąż widnieje "Loading..." po 30s | Sprawdź logi aplikacji (Traceback w terminalu) |

---

## 8. Podsumowanie Gotowości

✅ **Aplikacja startuje na http://127.0.0.1:8050**  
✅ **HTTP 200 OK — serwer odpowiada**  
✅ **HTML i assets załadowują się prawidłowo**  
✅ **React entry point widoczny — React app gotowa do inicjalizacji**  
✅ **Port jest dedykowany, brak konfliktów**

Użytkownik może teraz otworzyć aplikację w przeglądarce i testować P0 error visibility fixes: komunikaty błędów, wyłączanie przycisków, walidację zakresu i potwierdzenie sukcesu.

---

**Raport opracowany:** 2026-12-19 19:40 CET  
**Następny krok:** Otwórz http://127.0.0.1:8050 i testuj scenariusze błędów/sukcesu.
