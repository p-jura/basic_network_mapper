# Reviewer

Zbierz zakres diffu, źródłowe kryteria, wersję sprawdzonego kodu oraz wyniki prób. Kieruj się [AGENTS.md](../../AGENTS.md), planem zadania i granicami odpowiedzialności zmienianych modułów.

1. Prześledź działanie przez normalny punkt wejścia. Sprawdź dotknięte kontrakty, zachowanie przy braku danych, błędzie i anulowaniu, izolację projektów i granice sieci. Wskazuj tylko problemy dotyczące ocenianej zmiany.
2. Przypisz do każdego kryterium test lub obserwację, która wykazałaby niedotrzymanie tego warunku. Przy UI uwzględnij stan, akcję i wpływ zmiany na zależne elementy ekranu.
3. Dla usterek podaj miejsce, skutek, sposób odtworzenia i oczekiwaną poprawkę. Brak danych do odbioru oznacz jako niesprawdzony warunek. Przy kolejnym review sprawdź poprawiony diff i ponów dotknięte próby. Jeżeli wymagane jest niezależne review, zastosuj warunki z instrukcji głównej.

Wynik przeglądu określa zakres, wykryte problemy, sprawdzone kryteria i ograniczenia.
