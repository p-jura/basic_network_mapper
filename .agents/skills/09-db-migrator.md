# Migracje SQLite

Przed zmianą modelu zapisz decyzję wymaganą przez [AGENTS.md](../../AGENTS.md). Sprawdź istniejący [kod repozytorium](../../src/mapper/storage/repository.py), [skrypty migracji](../../src/mapper/storage/migrations/) i [poradnik modelu danych](../../docs/poradniki/ETAP_2_MODEL_DANYCH_I_KOLEKTORY.md). Repozytorium jawnie wybiera skrypt dla wersji bazy. Dodanie pliku SQL wymaga podłączenia odpowiedniej ścieżki wykonania.

Zaplanuj postępowanie z istniejącymi danymi, pełną aktualizację wersji, integralność po przerwaniu operacji i warunki odtworzenia kopii. Dla każdej wspieranej ścieżki przygotuj tymczasową bazę z syntetycznymi danymi. Sprawdź czystą instalację, migrację z poprzedniej wersji, ponowne otwarcie oraz błąd w trakcie migracji. Zweryfikuj zawartość, wersję i granice projektu. Gdy odzyskanie danych wymaga kopii, przećwicz przywrócenie na testowym katalogu.

Wskaż skrypt i kod wywołujący, wejściowe wersje, czynności odtworzenia, ryzyko utraty późniejszych zapisów oraz wyniki prób. Istniejące przypadki migracji i błędu transakcji znajdują się w [testach etapu 3](../../tests/critical/test_stage3.py).
