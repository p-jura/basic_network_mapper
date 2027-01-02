# Instrukcja Mappera

## Otwórz panel

W wersji źródłowej z przygotowanym środowiskiem uruchom z katalogu repozytorium:

```sh
./.venv/bin/mapper panel --offline
```

Dla paczki z dołączonym runtime użyj [instrukcji dystrybucji](packaging/standalone/START_TUTAJ.md).
Otwórz adres podany przez uruchomiony proces. Jeśli wybrany port jest zajęty,
podaj wolny port opcją `--port`. Tryb offline pozwala obejrzeć wyniki bez sondowania urządzeń.

## Wybierz scenariusz

| Cel | Gdzie zacząć |
|---|---|
| Obejrzenie mapy na danych przykładowych | W nagłówku wybierz **⋮ → Demo offline**, następnie **Pokaż wynik**. Kliknij węzeł, aby zobaczyć jego szczegóły. |
| Odbiór bieżącego interfejsu | [Plan i próba Phase 2](docs/plans/PLAN_UI_PHASE2.md#faza-f--uruchomienie-i-weryfikacja) opisują test na osobnym projekcie. [Makieta](DESIGN_UI_PHASE2.html) przedstawia zatwierdzony wygląd. |
| Konfiguracja odczytów i eksport wyniku | [Poradnik operatora](docs/poradniki/ETAP_5B_URUCHOMIENIE_I_OBSLUGA.md) omawia tryby, zakresy, profile i eksporty. Aktywny odczyt wymaga osobnego wyboru autoryzowanego zakresu, sprawdzenia planu i uruchomienia przez operatora. |
| Znaczenie pól, pojęć i komunikatów w rc3 | [Instrukcja HTML](INSTRUKCJA_INTERAKTYWNA.html) i [wersja tekstowa](INSTRUKCJA_INTERAKTYWNA.md) opisują widoki sprzed Phase 2. Nazwy i położenie kontrolek bieżącego ekranu sprawdzisz w planie Phase 2. |

Pełny spis poradników i decyzji znajduje się w [indeksie dokumentacji](docs/README.md).
