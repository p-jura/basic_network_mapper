# Karta odbioru Etapu 5B

Wersja 0.5.0rc3, raport 8 listopada 2026 r. „OK” dotyczy wyłącznie wskazanej próby. Brak automatycznego odbioru całego MVP. [Raport](RAPORT_ETAP_5B.md) · [szczegółowe wyniki](ODBIOR_2026-11-08.json).

| ID | Status | Dowód i granica |
|---|---|---|
| U1 | OK — atrapa | Utworzenie projektu, wybór połączenia/range, podgląd, start na FakeAdapter, mapa 4/3; bez JSON |
| U2 | OK — atrapa i test | Błędna podsieć opisana po polsku; źródło z aktualnych danych, bez sond; serwer wymaga nowego podglądu |
| U3 | OK — formularze i test | Profil v3, lista urządzeń, zakres, podgląd zarządzania; brak ENV blokuje start. Bez sprzętowego SNMP/SSH |
| U4 | OK — podgląd i test | Wariant łączony pokazuje oba źródła, lokalny ignoruje nieaktywne seedy; kontekst/limity zachowane, form-project chroni przed spóźnionym formularzem |
| U5 | Częściowy | Klik, fokus, Enter/Spacja/Escape zaobserwowane. Hover w CSS; pełny odbiór hover/wąskiego ekranu/dotyku otwarty |
| U6 | OK w dostępnym zakresie | Nowy ZIP: demo 3/2, pierwszy kadr i IP/MAC/nieustalony port/VLAN. Projekcja zarządzalna/filtry w regresji; brak nowego odbioru na sprzęcie |
| U7 | OK — testy krytyczne | Anulowanie, oczekiwanie na worker, powtarzanie bez nadrabiania, rozbrajanie i zmiana podglądu. Bez nowego skanu |
| U8 | Częściowy | Tryb offline blokuje kolektory; 5 eksportów danych i lokalne zasoby. Pobranie/oględziny PNG/SVG oraz fizyczne odłączenie Internetu/cache otwarte — narzędzie Chrome przekroczyło czas działania |
| U9 | OK w dostępnym zakresie | Nowy ZIP, verify/runtime/receipt, rzeczywisty URL 8053, zajęty port. Próba na tym Macu, nie czystym OS; Ctrl+C zakończone kodem 0, po backupie ponowny start rc3 na 8051 potwierdzony w przeglądarce |
| U10 | Otwarte | Zestaw 482 sumy i źródła zweryfikowane na Macu; native build i Windows 10/11 niewykonane |

Wynik kodu i dostępny odbiór techniczny przedstawiamy użytkownikowi do oceny. Nie rozpoczynamy 5C/5D ani nowych skanów na podstawie tej karty.
