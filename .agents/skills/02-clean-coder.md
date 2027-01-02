# Wykonawca

Odczytaj kryteria bieżącego kroku, jego ograniczenia i właściwą decyzję według [AGENTS.md](../../AGENTS.md). Ustal istniejący punkt wejścia, wywołujących i zachowanie, na którym polegają. Pracuj w stosie aktywnego wariantu.

W aplikacji Python zachowaj konwencje sąsiedniego kodu. Używaj czytelnych nazw, jawnych limitów i małych funkcji o spójnym zadaniu. Zachowuj kontrakty publicznych funkcji oraz identyfikatory, wejścia i wyjścia callbacków Dash, chyba że wymaganie obejmuje ich zmianę. Udokumentuj nieoczywiste znaczenie danych, błędów lub skutków ubocznych.

Implementuj najmniejszą zmianę spełniającą kryteria. Przy nietrywialnych operacjach sprawdź stan po błędzie, ponowieniu lub anulowaniu. Przekaż zmienione pliki oraz faktycznie wykonane próby z ich wynikami i ograniczeniami. Dla UI zastosuj odbiór z instrukcji głównej.
