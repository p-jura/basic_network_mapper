# 🗺️ Mapper 0.5.0rc3 — Instrukcja Interaktywna

## ✨ NOWE: Rzeczywiste przewodniki

Zamiast abstrakcyjnych schematów przygotowaliśmy **praktyczne, krok-po-kroku instrukcje** z rzeczywistymi polami formularza, rzeczywistymi wartościami i rzeczywistymi błędami.

### 📄 Dostępne dokumenty:

#### 1. **INSTRUKCJA_Z_PRZEWODNIKIEM.html** ⭐ GŁÓWNY DOKUMENT
   - **Format:** HTML z responsywnym CSS
   - **Zawartość:** Rzeczywiste kroki dla trzech scenariuszy
   - **Jak otwórz:** Dwuklik w Finderze LUB `open INSTRUKCJA_Z_PRZEWODNIKIEM.html`
   - **Zawiera:**
     - ✓ Rzeczywiste pola formularza z podpowiedziami
     - ✓ Gdzie dokładnie kliknąć
     - ✓ Jakie wartości wpisać
     - ✓ Co zobaczyć po każdym kroku
     - ✓ 15+ tabel z błędami i rozwiązaniami
     - ✓ Legenda węzłów i linii na mapie
     - ✓ FAQ z częstymi pytaniami

#### 2. **INSTRUKCJA_Z_PRZEWODNIKIEM.md** (opcjonalnie)
   - **Format:** Markdown — do czytania w terminalu
   - **Zawartość:** Taka sama co HTML, ale tekstowo
   - **Jak otwórz:** `less INSTRUKCJA_Z_PRZEWODNIKIEM.md`

---

## 🎯 Trzy główne scenariusze (z instrukcjami)

### 1️⃣ **Demo Offline** (5 minut)
   Bezpieczna próba bez skanowania — tylko pokazanie interfejsu.
   
   **Kroki:**
   1. Załaduj projekt "Demo offline"
   2. Kliknij "Pokaż zapisany wynik"
   3. Eksploruj mapę (kliknij węzły, przesuwaj, zoom)
   4. Eksportuj wynik (PNG, SVG, JSON)
   
   **Plik:** Sekcja "Scenariusz 1" w INSTRUKCJA_Z_PRZEWODNIKIEM.html

### 2️⃣ **Sieć tego Komputera** (10-15 minut)
   Rzeczywisty skan lokalny — ping i ARP.
   
   **Kroki:**
   1. Utwórz nowy projekt
   2. Wybierz interfejs IPv4
   3. Sprawdź zakres IPv4
   4. [Sprawdź bez skanowania] — podgląd
   5. [Rozpocznij odkrywanie] — skan
   6. Przeglądaj mapę
   
   **Plik:** Sekcja "Scenariusz 2" w INSTRUKCJA_Z_PRZEWODNIKIEM.html

### 3️⃣ **Routery i Switche** (20 minut)
   Zaawansowany: SNMP/SSH, VLAN-y, porty, topologia.
   
   **Warunek:** Przygotuj zmienne ENV:
   ```bash
   export MAPPER_SNMP_COMMUNITY="public"
   # lub SNMPv3, SSH — patrz instrukcja
   ```
   
   **Kroki:**
   1. Utwórz profil dostępu (SNMPv2c/v3/SSH)
   2. Dodaj urządzenia (IP zarządzania)
   3. Ustaw zakresy dozwolone
   4. [Sprawdź bez skanowania]
   5. [Rozpocznij odkrywanie]
   6. Przeglądaj topologię
   
   **Plik:** Sekcja "Scenariusz 3" w INSTRUKCJA_Z_PRZEWODNIKIEM.html

---

## 📊 Gdzie znajdę odpowiedź na pytanie?

| Pytanie | Plik | Sekcja |
|---------|------|--------|
| Jak uruchomić aplikację? | .html | "Uruchomienie aplikacji" |
| Jaki interfejs wybrać? | .html | "Scenariusz 2" Krok 3 |
| Co to znaczy "Zakres IPv4"? | .html | "Scenariusz 2" Krok 4 |
| Gdzie wpisać poświadczenia SNMP? | .html | "Scenariusz 3" Krok 1 |
| Jak odczytać mapę? | .html | "Mapa i eksport" |
| Błąd: port zajęty | .html | "Błędy" |
| Błąd: SNMP timeout | .html | "Błędy" |
| Co to jest FDB, ARP, LLDP? | .html | "Mapa i eksport" > Legenda |

---

## 🚀 Szybki start (3 minuty)

```bash
# 1. Uruchom aplikację
cd "/Users/paweljuroszek/all_projects/other/Maper sieci"
./Mapper panel --offline --port 8050

# 2. Otwórz instrukcję
open INSTRUKCJA_Z_PRZEWODNIKIEM.html

# 3. Przeczytaj scenariusz 1 (Demo Offline)
# 4. Wykonaj kroki w aplikacji
```

---

## 💡 Czemu ta instrukcja jest inna?

✅ **Rzeczywiste wartości** — nie abstrakcyjne schematy  
✅ **Rzeczywiste pola formularza** — dokładnie to, co widzisz w aplikacji  
✅ **Rzeczywiste błędy** — z rozwiązaniami (testowano)  
✅ **Rzeczywiste kroki** — gdzie dokładnie kliknąć, co wpisać  
✅ **Rzeczywista mapa** — legenda węzłów i linii  
✅ **HTML + interaktywne** — najlepsze sformatowanie  

---

## 📱 Aplikacja pracuje TERAZ

Jeśli właśnie uruchomiłeś `./Mapper panel`, aplikacja jest dostępna na:
```
http://127.0.0.1:8050/
```

**Otwórz instrukcję i aplikację obok siebie:**
1. Instrukcja w przeglądarce nr 1 — tab z INSTRUKCJA_Z_PRZEWODNIKIEM.html
2. Aplikacja w przeglądarce nr 2 (lub tab nr 2) — http://127.0.0.1:8050/

Następnie wykonuj kroki z instrukcji bezpośrednio w aplikacji.

---

## 📂 Struktura dokumentacji

```
docs/poradniki/
├── QUICK_START_PANEL.md ← Szybki start (8000 słów)
├── ETAP_5B_URUCHOMIENIE_I_OBSLUGA.md ← Pełna instrukcja
└── INSTRUKCJA_PRAKTYCZNA_INTERFEJSU.md ← Rzeczywista nawigacja (w przygotowaniu)

Główny katalog:
├── INSTRUKCJA_Z_PRZEWODNIKIEM.html ⭐ GŁÓWNA (otwórz to!)
├── INSTRUKCJA_Z_PRZEWODNIKIEM.md ← Markdown (opcjonalnie)
└── README_INSTRUKCJA.md ← Ten plik
```

---

## 🎓 Następne kroki

Po przeczytaniu:

1. **Testuj Demo Offline** — 5 minut, brak ryzyka
2. **Testuj Sieć Lokalna** — 10-15 minut, Twoja sieć
3. **Zaawansowany:** SNMP/SSH — 20 minut, infrastruktura

---

## ⚙️ Trzy główne systemy w Mapper:

1. **Kolektory**
   - ICMP (ping) — zawsze
   - ARP — zawsze
   - SNMP — opcjonalnie
   - SSH — opcjonalnie
   - LLDP — opcjonalnie (przez SNMP)

2. **Topologia**
   - Model: SQLite + NetworkX
   - Historia: każdy skan jest zapisany
   - Confidence: niepewność jest jawna

3. **UI**
   - Panel: Dash (Flask + React)
   - Mapa: dash-cytoscape
   - Edycja: formularze dynamiczne

---

## 🔐 Bezpieczeństwo

✅ **Bez skanów bez zgody** — skan startuje ręcznym przyciskiem  
✅ **Poświadczenia w zmiennych ENV** — NIE w formularz, NIE w kod  
✅ **Tylko do odczytu** — SNMP GET, SSH read-only commands  
✅ **Izolacja projektów** — każdy projekt = odrębna baza danych  

---

**Zaczynaj od:** `INSTRUKCJA_Z_PRZEWODNIKIEM.html`  
**Aplikacja:** `http://127.0.0.1:8050/`  
**Uruchamianie:** `./.venv/bin/mapper panel --offline`

