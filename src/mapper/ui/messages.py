"""Polish UI copy. Stable domain/CLI codes remain in diagnostic details."""
import ipaddress

MESSAGES = {
 'LOCAL_INTERFACE_NOT_UNIQUE': ('Nie można dobrać połączenia do zakresu.', 'Odczytaj dostępne połączenia i wybierz jednoznaczny adres lokalny.'),
 'NETWORK_CHANGED_PREVIEW_REQUIRED': ('Ustawienia sieci zmieniły się od podglądu.', 'Ponownie sprawdź konfigurację przed startem.'),
 'ROUTE_OR_INTERFACE_CHANGED': ('Trasa nie prowadzi przez wybrane połączenie.', 'Sprawdź połączenie i VPN, następnie przygotuj nowy podgląd.'),
 'BASIC_INTERFACE_AND_CIDR_REQUIRED': ('Uzupełnij połączenie oraz zakres IPv4.', 'Oba pola są wymagane w trybie lokalnej sieci.'),
 'UI_MODE_REQUIRED': ('Wybierz, co chcesz odkryć.', 'Wskaż sieć tego komputera, routery i switche albo oba źródła.'),
 'UI_MANAGED_TARGETS_REQUIRED': ('Dodaj przynajmniej jeden router lub switch.', 'Zapisz profil dostępu, dodaj urządzenie i określ dozwolony zakres zarządzania.'),
 'UI_EDITOR_PENDING': ('Edycja urządzenia lub profilu nie została zakończona.', 'Zapisz edycję odpowiednim przyciskiem albo wybierz „Porzuć edycję”.'),
 'UI_PROFILE_IN_USE': ('Ten profil jest przypisany do urządzenia lub LLDP.', 'Zmień przypisanie przed usunięciem profilu.'),
 'UI_DEVICE_REQUIRED': ('Wybierz urządzenie do edycji.', 'Nową pozycję dodasz przyciskiem „Dodaj urządzenie”.'),
 'UI_DUPLICATE_DEVICE': ('Takie urządzenie i kontekst są już na liście.', 'Wybierz istniejącą pozycję, aby ją zmienić.'),
 'UI_PROFILE_EXISTS': ('Profil o tej nazwie już istnieje.', 'Wybierz go z listy do edycji albo podaj inną nazwę nowego profilu.'),
 'UI_PROFILE_RENAME': ('Nazwa istniejącego profilu pozostaje stała.', 'Aby użyć innej nazwy, dodaj nowy profil i zmień przypisania urządzeń.'),
 'UI_PROFILE_ID_REQUIRED': ('Podaj nazwę profilu dostępu.', 'Użyj krótkiej nazwy rozpoznawalnej na liście urządzeń.'),
 'UI_PROFILE_REQUIRED': ('Wybierz zapisany profil dostępu.', 'Najpierw utwórz profil odpowiedni dla tego urządzenia.'),
 'INVALID_PREFIX': ('Zakres IPv4 ma niepoprawny format.', 'Podaj adres sieci z maską, np. 192.0.2.0/24.'),
 'INVALID_SEED': ('Adres lub profil urządzenia jest niepoprawny.', 'Sprawdź IPv4 zarządzania i wybierz istniejący profil.'),
 'INVALID_PORT': ('Numer portu usługi jest niepoprawny.', 'Wpisz liczbę od 1 do 65535; nie jest to numer gniazda switcha.'),
 'INVALID_ENV_REFERENCE': ('Podaj nazwę zmiennej środowiskowej, nie jej wartość.', 'Dozwolone są wielkie litery, cyfry i podkreślenia, np. MAPPER_SNMP_USER.'),
 'INVALID_PROFILE': ('Profil dostępu jest niekompletny lub niepoprawny.', 'Sprawdź wymagane pola dla wybranego protokołu.'),
 'INVALID_LIMIT': ('Limit pracy ma niepoprawną wartość.', 'Sprawdź dodatnie wartości, jednostki i pola zaawansowane.'),
 'INVALID_CONCURRENCY': ('Niepoprawna liczba równoczesnych odczytów.', 'Limit SSH nie może przekraczać ogólnego limitu urządzeń; maksymalnie 64.'),
 'INVALID_ROUTE_REFRESH': ('Niepoprawny czas odświeżania tras.', 'W ustawieniach zaawansowanych wybierz od 0,1 do 2 sekund.'),
 'INVALID_CONFIG': ('Nie udało się odczytać konfiguracji.', 'Sprawdź wskazane pola; JSON w ustawieniach zaawansowanych musi mieć poprawną strukturę.'),
 'MISSING_CREDENTIAL': ('Proces aplikacji nie ma wymaganych danych dostępu.', 'Przygotuj wskazane zmienne ENV i ponownie uruchom aplikację z tego środowiska. Nie wpisuj haseł w formularz.'),
 'KNOWN_HOSTS_REQUIRED': ('Brakuje pliku zweryfikowanych kluczy SSH.', 'Wskaż przygotowany plik known_hosts przed odczytem urządzenia.'),
 'SNMP_TIMEOUT': ('Urządzenie nie odpowiedziało na odczyt SNMP.', 'Sprawdź adres zarządzania, dostęp sieciowy i konfigurację SNMP. Timeout nie potwierdza błędnego hasła.'),
 'SNMP_AUTH_ERROR': ('Urządzenie nie zaakceptowało dostępu SNMP.', 'Sprawdź profil i uprawnienia odczytu poza panelem, bez ujawniania sekretów.'),
 'SNMP_OBJECT_UNAVAILABLE': ('Urządzenie nie udostępnia tej tabeli SNMP.', 'Sprawdź obsługę tabeli i widok uprawnień. Brak odczytu nie oznacza pustej sieci.'),
 'SNMP_TRANSPORT_ERROR': ('Nie udało się przesłać zapytania SNMP.', 'Sprawdź dostęp do adresu zarządzania i portu usługi; dotychczasowe dane pozostają zapisane.'),
 'SNMP_AGENT_ERROR': ('Agent SNMP odrzucił zapytanie do tabeli.', 'Sprawdź obsługę tabeli oraz widok uprawnień odczytu.'),
 'SNMP_SESSION_TIMEOUT': ('Upłynął czas sesji SNMP.', 'Wynik może być częściowy; sprawdź dostęp i budżet urządzenia.'),
 'SNMP_SESSION_FAILED': ('Sesja SNMP nie została ukończona.', 'Sprawdź profil, dostęp do urządzenia i szczegóły diagnostyczne.'),
 'DEVICE_DEADLINE': ('Upłynął budżet odczytu urządzenia.', 'Sprawdź łączność i limit czasu; brak odczytu nie dowodzi pustej tabeli.'),
 'DEVICE_BUDGET_OR_CANCELLED': ('Odczyt urządzenia przerwany lub ograniczony budżetem.', 'Sprawdź stan zadania i limity; zachowano otrzymane dane.'),
 'SNMP_NORMALIZATION_FAILED': ('Nie udało się zinterpretować danych SNMP.', 'Zachowaj diagnostykę; urządzenie może zwracać nieobsługiwany format.'),
 'SSH_CONTEXT_NOT_SUPPORTED': ('Ten adapter SSH nie obsługuje wskazanego kontekstu.', 'Nie zmieniaj VRF na domyślny bez potwierdzenia; rozważ właściwy kontekst SNMP.'),
 'SSH_COMMAND_UNSUPPORTED': ('Urządzenie nie obsługuje polecenia odczytu SSH.', 'Sprawdź platformę i jej dostępne polecenia; brak danych nie oznacza pustej sieci.'),
 'SSH_PARSER_NOT_CONFIRMED': ('Parser nie rozpoznał odpowiedzi SSH.', 'Sprawdź zgodność platformy; nie traktuj tej odpowiedzi jako pustej tabeli.'),
 'RECORD_LIMIT': ('Odczyt osiągnął limit liczby rekordów.', 'Wynik jest częściowy; sprawdź limity przed kolejnym odczytem.'),
 'SSH_SESSION_FAILED': ('Nie udało się otworzyć sesji SSH.', 'Sprawdź dostęp, klucz hosta i zgodność platformy z profilem.'),
 'SSH_COMMAND_FAILED': ('Nie udało się odczytać danych przez SSH.', 'Sprawdź obsługę polecenia, uprawnienia i parser dla platformy.'),
 'UNSUPPORTED_SSH_PLATFORM': ('Ta platforma SSH nie jest jeszcze obsługiwana.', 'Obecny adapter obsługuje cisco_ios. Rozważ dostęp SNMP udostępniany przez urządzenie.'),
 'SEED_OUTSIDE_SCOPE': ('Urządzenie znajduje się poza dozwolonym zakresem zarządzania.', 'Sprawdź adres urządzenia i jawnie dopuszczone prefiksy.'),
 'RECURSION_NEEDS_PROFILE': ('Wybierz profil odczytu sąsiadów LLDP.', 'Odkrywanie kolejnych urządzeń wymaga profilu i dozwolonego zakresu.'),
 'TARGET_BUDGET_EXCEEDED': ('Zakres przekracza limit liczby celów.', 'Wybierz mniejszy zakres lub świadomie zmień limit w ustawieniach zaawansowanych.'),
 'PANEL_PORT_UNAVAILABLE': ('Port lokalnego panelu jest zajęty.', 'Zamknij swoją poprzednią instancję lub uruchom panel na innym porcie.'),
 'PROJECT_BUSY': ('Ten projekt jest zajęty.', 'Poczekaj na zakończenie bieżącej operacji i spróbuj ponownie.'),
 'CYCLE_ALREADY_RUNNING': ('Trwa już odkrywanie sieci.', 'Poczekaj na wynik albo przerwij bieżące zadanie.'),
 'PANEL_JOB_BUSY': ('Trwa poprzednia operacja lokalna.', 'Poczekaj chwilę na jej zakończenie.'),
 'PREVIEW_REQUIRED': ('Brakuje aktualnego podglądu.', 'Wybierz „Sprawdź konfigurację — bez skanowania”.'),
 'PREVIEW_EXPIRED': ('Podgląd stracił ważność.', 'Ponownie sprawdź konfigurację; podgląd jest ważny przez 120 sekund i pozwala na jeden start.'),
 'CONFIG_CHANGED_PREVIEW_REQUIRED': ('Konfiguracja zmieniła się od podglądu.', 'Sprawdź ją ponownie przed rozpoczęciem odkrywania.'),
 'PROJECT_FORM_NOT_READY': ('Konfiguracja projektu jeszcze się wczytuje.', 'Poczekaj na gotowość formularza.'),
 'NO_SOURCES_CONFIGURED': ('Projekt nie ma źródeł odkrywania.', 'Wybierz tryb i uzupełnij jego ustawienia.'),
 'OFFLINE_MODE': ('Włączony jest tryb offline.', 'Możesz przeglądać zapisane wyniki, demo i eksporty; odczyty urządzeń są zablokowane.'),
 'VIEW_REQUIRED': ('Najpierw otwórz zapisany wynik.', 'Wybierz projekt i kliknij „Pokaż zapisany wynik”.'),
 'VIEW_EXPIRED_RELOAD': ('Widok nie jest już dostępny w pamięci.', 'Ponownie pokaż zapisany wynik.'),
 'SNAPSHOT_NOT_FOUND': ('Projekt nie ma wskazanego wyniku.', 'Wybierz dostępny zapis lub przygotuj nowe odkrywanie.'),
 'IMPORT_SIZE_LIMIT': ('Plik przekracza limit importu.', 'Wybierz mniejszy snapshot; obsługiwane są pliki JSON do 100 MiB.'),
 'INVALID_SNAPSHOT': ('Plik nie jest obsługiwanym snapshotem.', 'Wybierz eksport źródłowy JSON mappera.'),
 'DATA_BUDGET_EXCEEDED': ('Projekt osiągnął limit miejsca.', 'Sprawdź zapisane dane i budżet projektu przed kolejną operacją.'),
 'INVALID_PROJECT_NAME': ('Podaj nazwę projektu od 1 do 128 znaków.', 'Nazwa pomaga odróżnić środowiska sieciowe.'),
}

ROLES = {'local_interface':'Ten komputer', 'segment':'Segment sieci', 'endpoint':'Urządzenie',
         'collection_endpoint':'Urządzenie zarządzane', 'gateway_candidate':'Kandydat na bramę', 'lldp_neighbor':'Sąsiad LLDP'}
WARNINGS = {'LOCAL_IP_NEIGHBOR_CLAIM':'Wpis ARP dla tego komputera — MAC nie został niezależnie zweryfikowany.',
 'IP_MAC_CONFLICT':'Różne adresy MAC dla tego samego IP — sprawdź dowody.',
 'UPLINK':'Port prowadzi do dalszej części sieci; przypisanie hosta pozostaje kandydatem.',
 'CONTEXT_UNKNOWN':'Kontekst adresacji nie jest potwierdzony; dane nie zostały scalone w ciemno.'}


def describe(code, facts=None, interface=None, cidr=None):
    if code == 'LOCAL_INTERFACE_NOT_UNIQUE' and interface:
        rows = [i for i in (facts or []) if i.get('interface') == interface and i.get('is_up')]
        if len(rows) == 1:
            try:
                local = ipaddress.IPv4Network(rows[0]['ip']+'/'+rows[0]['netmask'], strict=False)
                selected = ipaddress.IPv4Network(cidr)
                if not selected.subnet_of(local):
                    return ('Wybrany zakres nie należy do sieci tego połączenia.',
                            f'Wybrany zakres: {selected}. Bieżąca sieć: {local}. Popraw pole Zakres IPv4 albo wybierz odczyt routerów i switchy.')
            except (ValueError, KeyError, TypeError):
                pass
        if not rows:
            return ('Wybrane połączenie nie jest obecnie dostępne.', 'Odczytaj dostępne połączenia i wybierz aktywny interfejs.')
    return MESSAGES.get(code, ('Nie udało się wykonać operacji.', 'Sprawdź konfigurację i szczegóły diagnostyczne. Dotychczasowe wyniki pozostają zapisane.'))


def problem(code, **context):
    from dash import html
    title, action = describe(code, **context)
    # Never echo arbitrary exception messages or untrusted diagnostic codes.
    diagnostic = code if code in MESSAGES else 'LOCAL_OPERATION_FAILED'
    return html.Div([html.Strong(title), html.Div(action), html.Details([
        html.Summary('Szczegóły diagnostyczne'), html.Code(diagnostic)])], className='notice error', role='alert')
