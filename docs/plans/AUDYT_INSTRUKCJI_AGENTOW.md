# Audyt instrukcji agentów Mappera

## Plan i kryteria odbioru

1. Zinwentaryzować role w `.agents/skills/` i porównać wymagane przez każdą rolę pliki, uprawnienia, narzędzia i format wyniku z [instrukcją główną](../../AGENTS.md). Oddzielić aktywne instrukcje od historycznych raportów.
2. Poprawić wskazówki, które kierują do innego stosu technologicznego, wymagają niedostępnego runnera, zmieniają zakres zadania albo pozwalają zaakceptować kryterium bez obserwacji.
3. Dla każdej roli potwierdzić istnienie lokalnych odsyłaczy i możliwość wykonania procedury na tym projekcie. Przejść ścieżki odbioru UI, testu kolektora, migracji SQLite, wyboru zależności i publikacji PR. Zestawić wyniki z zakresem rzeczywiście wykonanych prób.

## Inwentaryzacja ról przed poprawkami

| Rola | Ustalenie |
|---|---|
| 01 Architekt | Wskazówki kierują do obcej ścieżki ADR i brakującego dokumentu architektury. Wymagają dokładnych sygnatur nawet dla prostych zmian. |
| 02 Wykonawca | Limity po formatowaniu kodu w Dart, obowiązkowe klasy i przykład rozliczeń gry pomijają konwencje Pythona i kontrakty callbacków Dash. |
| 03 Reviewer | Zależność od reguł Darta i brakującej procedury PR odciąga przegląd od kryteriów Mappera. |
| 04 Tester | Zakaz dostępu do systemu plików wyklucza część dotychczasowych prób z tymczasową bazą. Podano niewłaściwy stos testowy. |
| 05 Bezpieczeństwo i wydajność | Zestaw źródeł dotyczy innego produktu. Brakuje granic sondowania i kryteriów dla danych sieciowych. |
| 07 Git i GitHub | Wymaga identyfikatora projektu PCM oraz nieistniejącego workflow. |
| 08 Debugger | Wskazane źródła wyboru testów nie istnieją w repozytorium. |
| 09 Migracje | Opisano ładowanie plików `.up.sql` i testy PostgreSQL. Mapper jawnie wykonuje migracje SQLite. |
| 10 Zależności | Dokument podaje obcy format specyfikacji wersji i zewnętrzne manifesty, pomija locki paczek Mappera. |
| 11 Tester manualny UI | Wymaga wyniku od użytkownika również w próbie możliwej do wykonania lokalnie i odsyła do brakującej macierzy testów. |

## Wynik weryfikacji ról

- **Odsyłacze.** Przed zmianą każda z 10 ról zawierała brakujący cel lokalnego linku (17 wystąpień). Po poprawkach sprawdzono 27 względnych odsyłaczy Markdown w tych 10 plikach. Wszystkie cele istnieją w repozytorium. Kontrola ścieżek nie ocenia treści dokumentu, dlatego odrębnie sprawdzono opisane poniżej przykłady.
- **Odbiór UI.** Prześledzono przekazanie kryterium kroku 3 od wykonawcy przez testera do review. [Test przeglądarkowy](../../tests/browser/test_phase2_layout.py) wpisuje zakres w każdym z trzech trybów, odczytuje znak i obliczony kolor, a następnie sprawdza błędny zakres i puste pole. Nowa instrukcja kieruje do obserwacji w panelu offline oraz do przekazania otwartego kryterium, gdy obserwacja jest niemożliwa. Była to inspekcja scenariusza i kodu próby.
- **Kolektor.** Prześledzono scenariusz timeoutu. Architekt określa budżet i status wyniku częściowego, tester stosuje atrapę, a reviewer sprawdza wpływ na prezentację. Polecenie odbioru UI lub rola recenzenta nie upoważnia do aktywnego skanowania.
- **Persystencja.** Sprawdzono użycie nazwanych skryptów w repozytorium SQLite i wykonano `PYTHONPATH=tests/critical:src python -m unittest test_stage3.PersistenceTests.test_migration_backup_rollback_and_replay_idempotence test_stage3.PersistenceTests.test_migration_transaction_failure_preserves_v1` z interpreterem projektowego venv. Dwa testy przeszły na syntetycznych bazach.
- **Zależność i dystrybucja.** Inspekcja manifestu, katalogu locków standalone i not licencyjnych potwierdziła właściwe źródła dla audytora. Zmiana ról nie dodaje komponentów do paczki.
- **Publikacja PR.** W ścieżce Git sprawdzono rozróżnienie stanu lokalnego, dozwolonej operacji zdalnej i potwierdzenia jej skutku na wskazanym repozytorium.
- **Granice.** Wykonano `git diff --check` oraz wyszukiwanie odwołań do obcych procedur w rolach. Scenariusze poza dwiema próbami migracji sprawdzono przez analizę instrukcji i istniejących źródeł. Przyszłe wykonanie tych instrukcji przez konkretne środowisko wymaga obserwacji w danej sesji.
