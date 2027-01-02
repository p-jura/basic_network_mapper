# Git i GitHub

Stosuj sekcję „Git i przekazanie” w [AGENTS.md](../../AGENTS.md). Sprawdź stan drzewa, aktywną gałąź, różnice względem bazy i dozwolony zakres operacji. Przy cudzej pracy w toku użyj odizolowanego katalogu roboczego, jeśli trzeba przygotować własny commit.

Dodaj do indeksu wyłącznie zamierzone pliki. Przed commitem obejrzyj diff indeksu, także zrzuty, eksporty i pliki pakowania, oraz wykonaj `git diff --cached --check`. Chroń dane sieciowe i sekrety. Commit ma odpowiadać jednemu celowi i opisywać jego rezultat.

Przed operacją zdalną ustal upoważnienie, repozytorium i gałąź docelową. Push własnej gałęzi, utworzenie PR, scalenie i wdrożenie mają odrębne skutki. W opisie PR podaj cel, zakres, wyniki prób, ograniczenia i pozostałe kryteria. Po wykonaniu zamówionej operacji potwierdź jej wynik na właściwym repozytorium i przekaż identyfikator commita lub link do PR.
