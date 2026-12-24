# Index — Mapper 0.5.0rc3 Instrukcja Interaktywna

## 📚 Pliki Instrukcji

Instrukcja została przygotowana w dwóch formatach dla Twojej wygody:

### 1. **INSTRUKCJA_INTERAKTYWNA.md** (55 KB, 1389 linii, 6310 słów)
   - **Format**: Markdown (czytelny w zwykłym edytorze, Githubie, CLI)
   - **Użycie**: Czytaj w terminalu, notatniku, lub skopiuj do Obsidian/Notion
   - **Zaleta**: Można wysyłać przez email, szybko przeszukiwać (`grep`, `less`)
   - **Otwórz w CLI**: 
     ```bash
     less INSTRUKCJA_INTERAKTYWNA.md
     cat INSTRUKCJA_INTERAKTYWNA.md | less
     ```

### 2. **INSTRUKCJA_INTERAKTYWNA.html** (37 KB)
   - **Format**: HTML z wbudowanym CSS
   - **Użycie**: Otwórz w przeglądarce (najlepsza czytelność)
   - **Zaleta**: Kolorowy układ, tabele, nawigacja, interaktywne elementy
   - **Otwórz**: `open INSTRUKCJA_INTERAKTYWNA.html` (macOS) lub dwuklik w Finderze

---

## 🗂️ Spis Treści — Szybki Dostęp

| Sekcja | Przeznaczenie | Gdzie znaleźć |
|--------|---------------|--------------|
| **Główny Ekran Panelu** | Zrozumienie interfejsu | Sekcja 1 |
| **Uruchomienie** | Instrukcja startowa (macOS/Windows) | Sekcja 2 |
| **Demo Offline** | Bezpieczna próba bez skanowania | Sekcja 3 |
| **Sieć tego Komputera** | Odkrywanie ICMP + ARP | Sekcja 4 |
| **Routery i Switche** | SNMP/SSH, infrastruktura | Sekcja 5 |
| **Mapa i Eksport** | Przeglądanie i pobieranie wyników | Sekcja 6 |
| **Błędy i Komunikaty** | Rozwiązywanie problemów | Sekcja 7 |

---

## 🎯 Scenariusze Użytkowania

### ✓ Scenariusz A: Pierwszy start (10 minut)
1. Uruchom `./Mapper panel --offline`
2. Kliknij **[Demo offline]**
3. Otwórz mapę: **[Pokaż zapisany wynik]**
4. Eksploruj: kliknij węzły, linie, szczegóły
5. Eksportuj: **[PNG widoku]** lub **[JSON]**

**Gdzie czytać**: Sekcja 3 (Demo Offline)

---

### ✓ Scenariusz B: Skanowanie pierwszej sieci (20 minut)
1. Uruchom `./Mapper panel --port 8050`
2. Utwórz projekt: **[Utwórz projekt]**
3. Wybierz: **Sieć tego komputera**
4. Kliknij: **[Pokaż dostępne połączenia]**
5. Wybierz interfejs WiFi/Ethernet
6. Kliknij: **[Sprawdź konfigurację — bez skanowania]**
7. Czekaj na **Podgląd** (OK = 120 s)
8. Kliknij: **[Rozpocznij odkrywanie]**
9. Obserwuj Status: postęp w real-time
10. Otwórz mapę: **[Pokaż zapisany wynik]**

**Gdzie czytać**: Sekcja 4 (Sieć tego Komputera)

---

### ✓ Scenariusz C: Skanowanie SNMP/SSH (30 minut)
1. Przygotuj zmienne ENV w terminalu:
   ```bash
   export MAPPER_SNMP_USER="admin"
   export MAPPER_SNMP_AUTH="hasło_auth"
   export MAPPER_SNMP_PRIV="hasło_priv"
   ```
2. Uruchom aplikację z tego SAMEGO terminalu
3. Utwórz projekt
4. Wybierz: **Routery i switche** (lub **Oba źródła**)
5. Rozwiń: **[Profile dostępu — dodaj lub edytuj]**
6. Dodaj profil SNMPv3 (z nazwami zmiennych ENV)
7. Dodaj urządzenia (IP, profil, port)
8. Określ: **Dozwolone zakresy zarządzania**
9. Kliknij: **[Sprawdź konfigurację — bez skanowania]**
10. Kliknij: **[Rozpocznij odkrywanie]**
11. Poczekaj na ARP/FDB/IF-MIB (może potrwać kilka minut)
12. Otwórz mapę

**Gdzie czytać**: Sekcja 5 (Routery i Switche)

---

## 🔑 Ključowe Koncepty

### Interfejs
- **Lewa strona**: Formularz konfiguracji (5 sekcji + zaawansowane)
- **Środek**: Mapa interaktywna (węzły, linie, zoom, filtry)
- **Prawa strona**: Szczegóły wybranego węzła/linii

### Projekty
- Każdy projekt = osobna sieć, baza, konfiguracja
- Dane zapisują się w: `~/Library/Application Support/MapperSieci/projects/`
- Snapshoty (wyniki skanów) w: `projektu/snapshots/`

### Sekrety (Hasła)
- **Nigdy** nie wpisuj w formularz
- Zawsze używaj zmiennych ENV: `export NAZWA="wartość"`
- Uruchom aplikację z terminalu, gdzie ustawiłeś zmienne

### Scenariusze Odkrywania
1. **Sieć tego komputera** (ICMP + ARP) — najprostszy, bez poświadczeń
2. **Routery i switche** (SNMP/SSH) — wymaga dostępu do urządzeń
3. **Oba źródła** — sieć + infrastruktura naraz

### Podgląd Konfiguracji
- Zawsze kliknij **[Sprawdź konfigurację — bez skanowania]** PRZED startem
- Podgląd **nie wysyła sond** — to tylko test formularza
- Ważny przez 120 sekund
- Pozwala na jeden start; zmiana ustawień wymaga nowego podglądu

---

## 🚀 Szybkie Komendy

### Uruchom offline (bez skanowania)
```bash
./Mapper panel --offline --port 8050
```

### Uruchom normalnie (z możliwością skanowania)
```bash
./Mapper panel --port 8050
```

### Zmień port (jeśli 8050 jest zajęty)
```bash
./Mapper panel --port 8051
```

### Zmień lokalizację danych
```bash
./Mapper panel --port 8050 --data-dir "/pełna/ścieżka/do/folderu"
```

### Zatrzymaj aplikację
```
Wciśnij Ctrl+C w terminalu
```

---

## 📋 Eksportowe Formaty Danych

| Format | Zawiera | Plik | Użycie |
|--------|---------|------|--------|
| **PNG** | Obraz mapy | .png | Zrzut do dokumentu |
| **SVG** | Wektory mapy | .svg | Edycja w Illustrator/Inkscape |
| **Topologia JSON** | Pełny graf | .json | Analiza danych, archiwum |
| **Urządzenia CSV** | Lista IP/MAC/nazwy | .csv | Import do Excela |
| **Relacje CSV** | Połączenia, porty, VLAN | .csv | Mapa kablowni |
| **Źródła JSON** | Oryginalna konfiguracja | .json | Powtórzenie skanowania |
| **Obserwacje CSV** | Każdy dowód/event | .csv | Audyt |

---

## ⚠️ Częste Błędy i Rozwiązania

| Błąd | Przyczyna | Rozwiązanie |
|-----|----------|------------|
| **Port 8050 zajęty** | Inna instancja aplikacji | `--port 8051` lub `Ctrl+C` poprzednią |
| **Zakres nie należy do lokalnej sieci** | Wpisałeś inną podsieć | Sprawdź maskę interfejsu; wybierz mniejszy zakres |
| **Brakuje zmiennej ENV: MAPPER_SNMP_USER** | Zmienna nie ustawiona | `export MAPPER_SNMP_USER="wartość"` w terminalu |
| **Urządzenie nie odpowiedziało SNMP** | Timeout; brak dostępu | Sprawdź IP, dostęp sieciowy (ping), czy SNMP jest włączony |
| **Port usługi jest niepoprawny** | Wpisałeś numer portu fizycznego | Użyj 161 (SNMP) lub 22 (SSH), nie numeru gniazda switcha |

---

## 📞 Gdzie Szukać Pomocy

### W aplikacji
- Przycisk **[?]** (ikona "i") — pomoc kontekstowa dla każdego pola
- **[Szczegóły diagnostyczne]** — kody błędów do wyszukania
- **Historia i ograniczenia** — dlaczego wynik jest częściowy

### W dokumentacji
- `docs/README.md` — spis całej dokumentacji
- `docs/poradniki/ETAP_5B_URUCHOMIENIE_I_OBSLUGA.md` — instrukcja uruchomienia
- `docs/WYMAGANIA_PROJEKTU.md` — wymagania MVP

### W kodzie
- `src/mapper/ui/messages.py` — wszystkie komunikaty
- `tests/critical/test_stage5b.py` — przykłady użytkowania

---

## 📊 Statystyki Instrukcji

| Miara | Wartość |
|-------|---------|
| **Całkowita zawartość (słowa)** | 6,310 słów (Markdown) + 3,140 (HTML) |
| **Liczba linii** | 1,389 (Markdown) |
| **Rozmiar pliku** | 55 KB (Markdown) + 37 KB (HTML) |
| **Liczba sekcji** | 7 głównych + dodatki |
| **Liczba scenariuszy** | 3 (Demo, Lokalna, SNMP/SSH) |
| **Liczba tabel** | 15+ |
| **Liczba diagramów ASCII** | 10+ |
| **Liczba poleceń** | 20+ |

---

## 🎓 Rekomendowana Ścieżka Nauki

```
1. Przeczytaj: Główny Ekran Panelu (5 minut)
   ↓
2. Wykonaj: Scenariusz Demo Offline (10 minut)
   ↓
3. Wykonaj: Scenariusz Sieć tego Komputera (20 minut)
   ↓
4. Przeczytaj: Scenariusz SNMP/SSH (10 minut)
   ↓
5. Zasobów: Mapa i Eksport (5 minut)
   ↓
6. Troubleshooting: Błędy i Komunikaty (w razie potrzeby)
```

**Całkowity czas**: ~60 minut

---

## 📝 Notatki do Yourself

Poniżej możesz wpisać swoje notatki, konfiguracje, IP urządzeń, itd.

```
Moje Interfejsy:
  WiFi: ___________________
  Ethernet: _______________

Moje Urządzenia SNMP:
  Router: IP ______________ Port ____
  Switch 1: IP ____________ Port ____
  Switch 2: IP ____________ Port ____

Moje Projekty:
  Projekt 1: _______________
  Projekt 2: _______________

Notatki:
  ___________________________
  ___________________________
```

---

## 🔄 Wersje

- **Instrukcja v1.0** — 8 listopada 2026 r. — Mapper 0.5.0rc3
- Formats: Markdown + HTML
- Język: Polski
- Status: Kompletna instrukcja dla RC

---

**Dziękujemy za używanie Mapper Sieci!**

