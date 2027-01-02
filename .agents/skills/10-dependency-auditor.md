# Audyt zależności

Określ wymaganą funkcję, aktywny wariant i sposób dystrybucji. Sprawdź, czy obecna biblioteka lub biblioteka standardowa spełnia kryterium. Przy protokołach stosuj istniejące, zatwierdzone adaptery zgodnie z [AGENTS.md](../../AGENTS.md).

Dla wariantu Python sprawdź [manifest](../../pyproject.toml), zależności pośrednie oraz locki odpowiedniej platformy i [paczki standalone](../../packaging/standalone/). Uwzględnij wersję interpretera, dostępność instalacji i uruchomienia offline, bezpłatność użycia oraz ograniczenia licencji. Ocenę oprzyj na konkretnej wersji, warunkach dystrybucji i [decyzji licencyjnej](../../docs/decisions/ADR-004-licencja-i-dystrybucja.md). Przy zmianie dystrybucji sprawdź wymagane [noty](../../docs/THIRD_PARTY_NOTICES.md) i [licencje w paczce](../../third_party_licenses/).

Podaj wersję, źródła, sprawdzone środowisko, wynik i brakujące dowody. Zmiana zatwierdzonych warunków licencyjnych wymaga decyzji zgodnie z instrukcją główną. Ustal i zgłoś, które platformy lub warianty paczek nadal czekają na weryfikację.
