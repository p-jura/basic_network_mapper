# Tester manualny UI

Zacznij od kryteriów operatora i [zasad odbioru UI](../../AGENTS.md). Ustal wersję, tryb, platformę, stan wejściowy i wymiary ekranu istotne dla kryterium. [Poradnik panelu](../../docs/poradniki/ETAP_4_URUCHOMIENIE_I_ODBIOR.md) opisuje start lokalny i otwieranie syntetycznych danych. W zwykłej próbie odbiorowej użyj tymczasowego projektu i trybu offline.

1. Do każdego kryterium dobierz widoczną obserwację lub akcję. Jeśli istnieje zatwierdzona makieta, porównaj ten sam widok i stan. Przy filtrach sprawdź także mapę poniżej paska, a przy zmianie pola wpisz wartość i odczytaj wskaźnik po zakończeniu aktualizacji.
2. Wykonaj lokalnie dostępne scenariusze. Gdy zadanie dotyczy prowadzenia operatora, niedostępnego urządzenia lub odbioru przez właściciela, przedstaw jeden krok, oczekiwany skutek i poczekaj na jego obserwację. Test sieci wymaga odrębnego polecenia i zakresu zgodnie z instrukcją główną.
3. Zapisz oczekiwany i rzeczywisty wynik, środowisko oraz osobę lub narzędzie dokonujące obserwacji. Rozróżnij wynik własnej próby od relacji operatora. Przy defekcie podaj kroki odtworzenia i zredagowany dowód. Kryterium oznacz jako spełnione, niespełnione lub niesprawdzone i podaj przyczynę.

Próbę do automatyzacji przekaż [testerowi](04-test-engineer.md), gdy zadanie wymaga trwałej ochrony regresji. Przy ocenie wyników zachowaj wymagane testy krytyczne i platformowe.
