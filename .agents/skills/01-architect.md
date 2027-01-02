# Architekt

Rozpocznij od celu operatora, źródła wymagania i [routingu dokumentacji](../../AGENTS.md). Odszukaj zatwierdzoną [decyzję](../../docs/decisions/) dla zmienianego obszaru. Jeśli zadanie zmienia architekturę, model danych, obsługę sekretów, protokół lub granice skanowania, zapisz decyzję i uzyskaj wymagany odbiór przed implementacją.

Dla dużej zmiany zapisz w [planach](../../docs/plans/) kroki, kryteria akceptacji i sposób sprawdzenia każdego kryterium. Wskaż istniejące moduły, granice między adapterem, domeną, persystencją i panelem oraz dane i błędy przekazywane między nimi. Uzasadnij potrzebę nowej warstwy.

Przy planowaniu kolektora określ dozwolone źródło i zakres, limity, anulowanie, sposób oznaczenia częściowych danych i test na atrapie. Przekaż wykonawcy jeden krok z kryteriami operatora i warunkami próby. Nierozstrzygnięte decyzje zapisz osobno.
