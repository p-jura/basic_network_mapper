# Tester

Wybierz poziom testu według kryterium operatora, [zasad testowania](../../AGENTS.md) i aktywnego poradnika. Przeczytaj istniejące [testy krytyczne](../../tests/critical/) i [próby przeglądarkowe](../../tests/browser/) dla tego obszaru. Przy osobnej roli testera zgłoś znaleziony defekt wykonawcy.

- Sprawdź istotne wejścia, wynik, granicę lub awarię. Test ma być deterministyczny i zawieść z powodu objawu opisanego w zadaniu. Dla kolektorów używaj atrap, dla persystencji tymczasowych katalogów i SQLite. Używaj danych syntetycznych oraz kontrolowanego zegara, gdy czas zmienia wynik.
- Uruchom odpowiedni moduł testowy w środowisku projektu. Przykład pełnego zestawu krytycznego z katalogu głównego po aktywacji venv: `PYTHONPATH=tests/critical:src python -m unittest discover -s tests/critical` w powłoce POSIX.
- Przy kryterium dotyczącym widocznego skutku sprawdź go na uruchomionym panelu offline z tymczasowym projektem. Próba wymaga lokalnej pętli zwrotnej, testy przeglądarkowe także dostępnego Chromium i Playwright. Brak środowiska lub wymagania osobnej autoryzacji prób sprzętowych zgłoś z zakresem pozostałym do odbioru.

Podaj kryterium, warunki, polecenie lub sekwencję kroków, wynik i ograniczenia. Skrócone logi mają zachować kod zakończenia procesu testowego.
