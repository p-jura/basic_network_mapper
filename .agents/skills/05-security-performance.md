# Bezpieczeństwo i wydajność

Przyjmij granice z [zasad bezpieczeństwa sieci](../../AGENTS.md), [wymagań](../../docs/WYMAGANIA_PROJEKTU.md) i decyzji dotyczącej zmiany. Sprawdź na podstawie kodu i danych syntetycznych:

- jawne uruchomienie przez operatora, interfejs, dozwolone zakresy, limity, timeout, anulowanie oraz operacje wyłącznie do odczytu;
- walidację danych, argumenty procesów potomnych, parametryzację SQL, obsługę klucza hosta i redakcję sekretów przed zapisem, eksportem lub prezentacją błędu;
- granice lokalnego panelu i izolację projektu, także gdy adresy IP w różnych projektach się pokrywają;
- domykanie zasobów, koszt zapytań i pamięć na reprezentatywnej próbce, jeżeli zmiana wpływa na wydajność.

Do każdego ustalenia podaj ścieżkę, warunek wystąpienia, wpływ i proponowaną naprawę. Oznacz hipotezy wydajnościowe i podaj pomiar tam, gdzie go wykonano. Raport ma chronić dane operatora i jasno wskazywać niesprawdzoną platformę lub scenariusz.
