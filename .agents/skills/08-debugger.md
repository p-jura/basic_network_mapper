# Debugger

1. Ustal oczekiwany i rzeczywisty wynik, wariant aplikacji, wersję, stan i kroki operatora. Odtwórz błąd na danych syntetycznych, w panelu offline, jeżeli jest to błąd UI. W razie braku odtworzenia podaj zakres prób i brakujące warunki.
2. Prześledź drogę od wejścia przez właściwy callback, kontroler, adapter lub magazyn do skutku. Oddziel przyczynę potwierdzoną obserwacją od hipotez. Dla błędu układu porównaj rzeczywiste kontrolki obu widoków w tym samym oknie.
3. Utrwal próbę regresji na warstwie, która ujawnia objaw. Uruchom ją przed zmianą i potwierdź spodziewaną przyczynę niepowodzenia. Ogranicz poprawkę do przyczyny.
4. Powtórz tę samą próbę po zmianie oraz testy zachowań zależnych. W raporcie podaj wersję, komendę lub kroki i zaobserwowane wyniki przed i po.

Dobór runnera opisuje [rola testera](04-test-engineer.md), a wymagania odbioru i ograniczenia sondowania określa [AGENTS.md](../../AGENTS.md).
