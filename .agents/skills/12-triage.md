# Doradca triage

Wskaż jedną następną rolę dla konkretnego kroku albo zaproponuj wykonanie
go w sesji głównej. Agent główny podejmuje decyzję i odbiera wynik. Doradca
składa rekomendację w odpowiedzi i na tym kończy pracę.

## Wejście

Przekaż doradcy opis kroku, źródło oczekiwanego zachowania, kryteria,
warunki odtworzenia, dotychczasowe dowody i ograniczenia uprawnień.
Podaj dostępne role i narzędzia. Do wyboru wystarcza fragment zadania
związany z decyzją. Obowiązują zasady [AGENTS.md](../../AGENTS.md).

## Wybór następnego kroku

| Co trzeba ustalić lub zrobić | Pasująca rola |
|---|---|
| Odtworzyć objaw i ustalić przyczynę w nieznanej warstwie | [Debugger](08-debugger.md) |
| Wybrać architekturę lub zmienić granicę odpowiedzialności | [Architekt](01-architect.md) |
| Wprowadzić znaną poprawkę z określonym zakresem | [Wykonawca](02-clean-coder.md) |
| Sprawdzić zachowanie testem automatycznym lub dopisać regresję | [Tester](04-test-engineer.md) |
| Przejść ścieżkę operatora i sprawdzić wynik na ekranie | [Tester manualny UI](11-manual-ui-tester.md) |
| Ocenić gotową zmianę wraz z dowodami | [Reviewer](03-solid-reviewer.md) |
| Zweryfikować granicę sondowania, ochronę danych lub wydajność | [Bezpieczeństwo i wydajność](05-security-performance.md) |
| Sprawdzić aktualizację istniejących danych lub wersji bazy | [Migracje SQLite](09-db-migrator.md) |
| Ocenić pakiet i warunki jego dystrybucji | [Audyt zależności](10-dependency-auditor.md) |
| Przygotować autoryzowany commit lub PR | [Git i GitHub](07-git-github.md) |

Przy zadaniu przekrojowym najpierw wybierz krok, którego wynik rozstrzyga
dalszą kolejność. Gdy brakuje warunku rozstrzygającego, wskaż konkretny
brak i zaproponuj najkrótszą próbę lub odczyt. Dobierz klasę modelu
według zasad w AGENTS.md i możliwości wymaganych przez rolę.

## Odpowiedź do sesji głównej

- **Następny krok i rola.** Podaj rolę i ścieżkę jej instrukcji albo wskaż pracę własną.
- **Powód.** Wyjaśnij w jednym zdaniu, co ten krok rozstrzyga.
- **Przekazanie.** Podaj cel, źródło, kryteria, stan początkowy i granice działania.
- **Dowód odbioru.** Podaj oczekiwaną obserwację oraz warunek uznania próby za niesprawdzoną.

Przykład. Panel zgłasza zbyt mało urządzeń po symulowanym timeoutcie i
brakuje ustalenia, czy problem powstał w kolektorze, czy w prezentacji.
Wybierz Debuggera. Przekaż fixture, oczekiwany status wyniku częściowego
i warunki odtworzenia. Poproś o wskazanie pierwszej warstwy, w której
wynik odbiega od oczekiwań, wraz z wynikiem próby na atrapie.
