"""Operator layout: same controller/IDs, guided configuration as default."""
from .widgets import label, button, help_inline


def create(control):
    from dash import dcc, html
    from .. import __version__
    import dash_cytoscape as cyto
    from dash_bootstrap_components import Modal, ModalHeader, ModalBody, ModalFooter
    from .data import projects
    from .graph import STYLES
    def text(ident, placeholder='', **kw):
        return dcc.Input(id=ident, placeholder=placeholder, type='text', **kw)
    def number(ident, value, minimum=1):
        return dcc.Input(id=ident, type='number', value=value, min=minimum)
    def group(title, children, **kw):
        return html.Section([html.H3(title), *children], className='form-section', **kw)
    def rail_popup(popup_id, title, children):
        heading = html.Div([
            html.H3(title, id=popup_id + '-title'),
            button('✕', popup_id + '-close', className='rail-popup-close', title='Zamknij'),
        ], className='rail-popup-head')
        return html.Div(html.Div([heading, *children], className='rail-popup-content'),
                        id=popup_id, className='rail-popup', role='dialog',
                        style={'display': 'none'}, **{'aria-labelledby': popup_id + '-title'})
    stores=[dcc.Store(id=i) for i in ['interface-facts','form-project','view-ref','job-ref','approval','editors-pending',
                                       'editing-device-index','editing-profile-name',
                                       'pending-delete-device-index','pending-delete-profile-name']]
    devices=[
        label('Profile dostępu', 'profiles'),
        html.Ul(id='profile-list', className='entity-list'),
        label('Urządzenia startowe', 'devices'), 
        html.Ul(id='device-list', className='entity-list'),
        html.Div([
            button('+ Nowy profil', 'new-profile-button'),
            button('+ Nowe urządzenie', 'new-device-button')
        ], className='button-row'),
        label('Odczyt kolejnych urządzeń przez LLDP','recursive', optional=True),
        help_inline("Automatyczne odkrywanie sąsiadów (LLDP) w dozwolonych zakresach", "Zalecane dla topologii"),
        dcc.Checklist(id='recursive',options=[{'label':'Odkrywaj sąsiadów w dozwolonym zakresie','value':'yes'}],value=[]),
        label('Profil dla sąsiadów LLDP','recursive-profile', optional=True),
        help_inline("Profil dostępu dla automatycznie odkrytych urządzeń", "np. ten sam co główny profil"),
        dcc.Dropdown(id='recursive-profile',placeholder='Profil dla sąsiadów LLDP')
    ]
    
    # Device Editor Modal (FIX #4)
    device_modal = Modal([
        ModalHeader("Dodaj/edytuj urządzenie startowe", close_button=True),
        ModalBody([
            label('Adres IPv4 zarządzania', 'modal-device-ip', required=True), 
            help_inline("Adres IPv4 do zarządzania urządzeniem (SNMP/SSH)", "192.0.2.10"),
            text('modal-device-ip','np. 192.0.2.10'),
            html.Div(id='modal-device-ip-status', role='alert', className='validation-error'),
            
            label('Profil dostępu', 'modal-device-profile', required=True), 
            help_inline("Profil zawiera poświadczenia dostępu do tego urządzenia", "np. 'Switch biuro'"),
            dcc.Dropdown(id='modal-device-profile', options=[], placeholder='Wybierz zapisany profil'),
            
            label('Port usługi', 'modal-device-port', optional=True), 
            help_inline("Port komunikacji na urządzeniu. Domyślnie 161 (SNMP) lub 22 (SSH)", "161, 22, 10161"),
            number('modal-device-port',161),
            html.Div(id='modal-device-port-status', role='alert', className='validation-error'),
            
            html.Details([html.Summary('Kontekst urządzenia — zaawansowane'), 
                label('SNMP contextName','modal-device-context', optional=True),
                help_inline("Wydzielona część konfiguracji SNMP na urządzeniu. Zwykle puste", "SNMP_CTX_VLAN10"),
                text('modal-device-context','Puste dla domyślnego kontekstu'), 
                label('Znajomość kontekstu adresacji', 'modal-device-context-status', optional=True),
                dcc.Dropdown(id='modal-device-context-status',value='default',clearable=False,options=[
                    {'label':'Domyślny — bez potwierdzenia wspólnego VRF','value':'default'},
                    {'label':'Nieustalony','value':'unknown'},
                    {'label':'Potwierdzony wspólny kontekst','value':'known'}
                ])]),
            
            html.Div(id='modal-device-status',role='status')
        ]),
        ModalFooter([
            button('Anuluj','modal-device-cancel', className='secondary'),
            button('Dodaj urządzenie','modal-device-save', className='primary')
        ])
    ], id='device-modal', centered=True, size='lg', is_open=False, backdrop='static')
    # Profile Editor Modal (FIX #4)
    profile_modal = Modal([
        ModalHeader("Dodaj/edytuj profil dostępu", close_button=True),
        ModalBody([
            label('Nazwa profilu', 'modal-profile-id', required=True),
            help_inline("Wyróżniająca nazwa profilu dostępu", "Switch_biuro, Router_centrum"),
            text('modal-profile-id','np. Switch biuro',maxLength=128),
            html.Div(id='modal-profile-id-status', role='alert', className='validation-error'),
            
            label('Protokół', 'modal-profile-type', required=True), 
            help_inline("Protokół komunikacji z urządzeniem", "SNMPv3"),
            dcc.Dropdown(id='modal-profile-type',value='snmp3',clearable=False,options=[
                {'label':'SNMPv3 — uwierzytelnianie i szyfrowanie','value':'snmp3'},
                {'label':'SNMPv2c — dostęp RO, bez szyfrowania','value':'snmp2'},
                {'label':'SSH — Cisco IOS','value':'ssh'}
            ]),
            
            html.P('Wpisuj wyłącznie nazwy zmiennych ENV. Wartości przygotuj poza panelem.',className='muted'),
            
            html.Div([
                label('Nazwa ENV użytkownika', 'modal-profile-user', required=True),
                help_inline("Zmienna środowiskowa zawierająca login do SNMP/SSH", "MAPPER_SNMP_USER"),
                text('modal-profile-user-env','MAPPER_SNMP_USER'),
                label('Nazwa ENV klucza uwierzytelniania', 'modal-profile-auth', required=True),
                help_inline("Hasło/klucz dla uwierzytelniania SNMPv3", "MAPPER_SNMP_AUTH"),
                text('modal-profile-auth-env','MAPPER_SNMP_AUTH'),
                label('Nazwa ENV klucza szyfrowania', 'modal-profile-priv', required=True),
                help_inline("Hasło/klucz dla szyfrowania SNMPv3 (privacy)", "MAPPER_SNMP_PRIV"),
                text('modal-profile-priv-env','MAPPER_SNMP_PRIV'),
                label('Algorytm uwierzytelniania', 'modal-profile-auth-protocol', optional=True),
                help_inline("Algorytm haszowania dla SNMPv3. SHA-256 jest bezpieczniejszy", "SHA-256"),
                dcc.Dropdown(id='modal-profile-auth-protocol',value='sha256',clearable=False,
                    options=[{'label':'SHA-256','value':'sha256'},{'label':'SHA-1','value':'sha1'}]),
                html.P('Szyfrowanie: AES-128.',className='muted')
            ], id='modal-profile-v3-fields'),
            
            html.Div([
                label('Nazwa ENV community', 'modal-profile-community', required=True),
                help_inline("Ciąg znaków dla dostępu SNMPv2c", "MAPPER_SNMP_COMMUNITY"),
                text('modal-profile-community-env','MAPPER_SNMP_COMMUNITY')
            ], id='modal-profile-v2-fields', style={'display':'none'}),
            
            html.Div([
                label('Nazwa ENV hasła — opcjonalnie', 'modal-profile-password', optional=True),
                help_inline("Opcjonalnie hasło SSH. Zostawić puste jeśli używasz kluczy", "MAPPER_SSH_PASSWORD"),
                text('modal-profile-password-env','Puste: klucz lub agent SSH'),
                label('Plik zweryfikowanych kluczy known_hosts', 'modal-profile-known', required=True),
                help_inline("Ścieżka do pliku known_hosts z podpisami hostów SSH", "/home/user/.ssh/known_hosts"),
                text('modal-profile-known-hosts','Pełna ścieżka do pliku')
            ], id='modal-profile-ssh-fields', style={'display':'none'}),
            
            html.Div(id='modal-profile-status',role='status')
        ]),
        ModalFooter([
            button('Anuluj','modal-profile-cancel', className='secondary'),
            button('Zapisz profil','modal-profile-save', className='primary')
        ])
    ], id='profile-modal', centered=True, size='lg', is_open=False, backdrop='static')
    
    # FIX #16: Modal for network configuration
    network_config_modal = Modal([
        ModalHeader("Konfiguruj sieć", close_button=True),
        ModalBody([
            button('Pokaż dostępne połączenia','interfaces'),
            label('Połączenie sieciowe', 'interface', required=True),
            help_inline("Interfejs sieciowy tego komputera do badania sieci", "en0, eth0, wlan0"),
            dcc.Dropdown(id='interface',placeholder='Wybierz połączenie IPv4', searchable=True, clearable=True, maxHeight=300),
            label('Zakres IPv4', 'cidr', required=True),
            help_inline("Adres sieci IPv4 w notacji CIDR. /24 = 256 adresów, /25 = 128 adresów", "192.0.2.0/24"),
            text('cidr','np. 192.0.2.0/24'),
            html.Div(id='cidr-status', role='alert', className='validation-error'),
            html.Div(id='interface-info',className='muted')
        ]),
        ModalFooter([
            button('Zamknij','network-config-close', className='secondary')
        ])
    ], id='network-config-modal', centered=True, size='lg', is_open=False)
    
    # FIX #16: Modal for scanning limits
    limits_modal = Modal([
        ModalHeader("Limity skanowania", close_button=True),
        ModalBody([
            label('Nowe cele ICMP na sekundę','rate', optional=True),
            help_inline("Ile adresów IP pingować na sekundę. Mniej = wolniej ale bezpieczniej dla sieci", "5 = 5 IP/sec, 1 = 1 IP/sec"),
            number('rate',5,0.1),
            label('Równoczesne cele ICMP','parallel', optional=True),
            help_inline("Ile adresów IP badać jednocześnie (równolegle)", "4 = 4 jednocześnie"),
            number('ping-parallel',4),
            label('Budżet lokalnego skanu (sekundy)','timeout', optional=True),
            help_inline("Maksymalny czas badania sieci. Po upływie wynik może być częściowy", "240 = 4 minuty"),
            number('basic-timeout',240),
            label('Kolejne uruchomienia','repeat', optional=True),
            help_inline("Automatyczne powtarzanie skanowania po zakończeniu poprzedniego", "Zaawansowane"),
            dcc.Checklist(id='repeat',options=[{'label':'Powtarzaj po zakończeniu zadania','value':'yes'}],value=[]),
            label('Interwał od zakończenia (minuty)', 'repeat-interval', optional=True),
            help_inline("Czekaj N minut przed następnym skanowaniem", "15 minut"),
            number('minutes',15),
            html.P('Domyślnie jedno uruchomienie. Ustawienia ICMP nie dotyczą liczby urządzeń SNMP/SSH.',className='muted')
        ]),
        ModalFooter([
            button('Zamknij','limits-close', className='secondary')
        ])
    ], id='limits-modal', centered=True, size='lg', is_open=False)
    
    return html.Div([
        *stores,device_modal,profile_modal,network_config_modal,limits_modal,dcc.Interval(id='poll',interval=1000),dcc.Download(id='download'),
        dcc.ConfirmDialog(id='confirm-delete-device', message='Usunąć to urządzenie z listy? Tej operacji nie można cofnąć w edytorze.'),
        dcc.ConfirmDialog(id='confirm-delete-profile', message='Usunąć ten profil dostępu? Upewnij się, że żadne urządzenie go nie używa.'),
        html.Header([
            html.Div(className='header-left', children=[
                html.Span('MAPPER · '+__version__, className='brand'),
                html.Span('OFFLINE' if control.offline else 'LIVE',
                         className='mode-badge offline' if control.offline else 'mode-badge', title='Tryb offline — bez aktywnego sondowania sieci.'
                         if control.offline else 'Tryb na żywo — aktywne odkrywanie sieci jest możliwe.'),
                html.Div(className='draft-indicator', id='draft-indicator', title='Niezapisany szkic pozostaje tylko w tej karcie')
            ]),
            html.Div(className='header-project', children=[
                html.Div(dcc.Dropdown(id='project', options=projects(control.root), placeholder='Wybierz projekt…',
                                    clearable=False),
                         title='Wybierz projekt roboczy. Każdy projekt ma osobną, izolowaną konfigurację i historię.'),
                dcc.Input(id='new-name', type='text', placeholder='Nowy projekt…'),
                button('+', 'create', title='Utwórz nowy projekt', **{'aria-label': 'Utwórz nowy projekt'}),
                button('↻', 'refresh-projects', title='Odśwież listę projektów', **{'aria-label': 'Odśwież listę projektów'}),
                html.Div(className='project-menu-more', children=[
                    html.Button('⋮', id='project-menu-toggle', className='menu-toggle',
                               title='Więcej opcji', **{'aria-label': 'Więcej opcji projektu'}),
                    html.Div(id='project-menu-dropdown', className='project-menu-dropdown',
                            style={'display': 'none'}, children=[
                        dcc.Upload(children=html.A('⬆️ Importuj JSON', href='#'),
                                  id='upload', multiple=False, accept='.json',
                                  style={'display': 'block', 'padding': '8px 12px'}),
                        html.A('📋 Demo offline', href='#', id='demo-link',
                              style={'display': 'block', 'padding': '8px 12px'},
                              n_clicks=0),
                    ])
                ])
            ]),
            html.Div(id='header-status', className='header-right', children=[
                html.Span(html.Span(id='header-info'), id='header-project-status', className='header-project-status')
            ]),
        ]),

        html.Div('Gotowy do konfiguracji', id='message', role='status', className='message'),
        html.Div([
            html.Span('✓ Konfiguracja zapisana'),
            button('✕', 'dismiss-save', title='Zamknij powiadomienie', **{'aria-label': 'Zamknij powiadomienie'}),
        ], id='save-success', role='status', className='toast-notification', hidden=True),
        html.Main([
            html.Aside([
                # ── sidebar-scroll: scrollable configuration steps ──
                html.Div([
                    # Step 1: Tryb odkrywania
                    html.Div([
                        html.Div('1', id='step1-num', className='step-num'),
                        html.Div([
                            html.Div('1. Tryb odkrywania', className='step-title'),
                            html.Div(id='step1-status', className='step-status pending'),
                            button(['Zmień tryb', html.Span('▸', className='chev')],'open-source-mode-popup', className='rail-trigger',
                                   title='Wybierz, co chcesz odkryć: sieć tego komputera, routery/switche lub oba źródła.'),
                        ], className='step-body'),
                    ], id='step1-container', className='step'),

                    # Step 2: Sieć i zakres
                    html.Div([
                        html.Div('2', id='step2-num', className='step-num'),
                        html.Div([
                            html.Div('2. Sieć i zakres', className='step-title'),
                            html.Div(id='step2-status', className='step-status pending'),
                            button(['Konfiguruj sieć', html.Span('▸', className='chev')],'open-network-config', className='rail-trigger'),
                            button(['Limity skanowania', html.Span('▸', className='chev')],'open-limits-config', className='rail-trigger'),
                        ], className='step-body'),
                    ], id='step2-container', className='step'),

                    # Step 2b: Urządzenia i dostęp (disabled by default)
                    html.Div([
                        html.Div('—', id='step2b-num', className='step-num'),
                        html.Div([
                            html.Div('Urządzenia i dostęp', className='step-title'),
                            html.Div('Wymaga trybu \u201eRoutery/switche\u201c', className='device-mode-hint step-hint'),
                            html.Div(id='step2b-status', className='step-status pending'),
                            button(['Urządzenia i dostęp', html.Span('▸', className='chev')],'open-devices-popup', className='rail-trigger',
                                   title='Dodaj profile dostępu i urządzenia startowe do odczytu SNMP/SSH.'),
                        ], className='step-body'),
                    ], id='step-devices', className='step disabled-step'),

                    # Step 3: Dozwolone zakresy
                    html.Div([
                        html.Div('3', id='step3-num', className='step-num'),
                        html.Div([
                            html.Label('3. Dozwolone zakresy', htmlFor='management-ranges', className='step-title'),
                            html.Div(html.Span('Zakresy IPv4 w notacji CIDR', id='help-ranges'), className='step-hint', id='ranges-label',
                                     title='Zakresy dozwolone dla odczytów zarządzanych urządzeń.'),
                            dcc.Textarea(id='management-ranges',value='',placeholder='192.0.2.0/24',
                                         title='Jeden prefiks IPv4 w wierszu'),
                            html.Div(id='step3-status', className='step-status pending'),
                            html.Div(id='management-ranges-status', role='alert', className='validation-error'),
                        ], className='step-body'),
                    ], id='step3-container', className='step'),

                    html.Hr(className='section-divider'),

                    # Step 4: Sprawdź i zapisz
                    html.Div([
                        html.Div('4', id='step4-num', className='step-num'),
                        html.Div([
                            html.Div('4. Sprawdź konfigurację', className='step-title'),
                            html.Div(id='editor-pending-text',className='muted'),
                            html.Div([
                                button('Zapisz','save'),
                                button('Sprawdź — bez skanu','prepare',disabled=control.offline,
                                       title='Sprawdza konfigurację i pokazuje plan bez sondowania hostów ani odczytów SNMP/SSH. Podgląd jest ważny 120 sekund.'),
                            ], className='button-row'),
                            html.Pre(id='preview',children='Wybierz projekt i sposób odkrywania, następnie sprawdź konfigurację.',className='preview'),
                        ], className='step-body'),
                    ], id='step4-container', className='step'),

                    html.Hr(className='section-divider'),

                    # Advanced JSON editor trigger (less prominent)
                    button(['Zaawansowane (JSON)', html.Span('▸', className='chev')],'open-advanced-popup', className='rail-trigger',
                           title='Edycja źródłowego JSON urządzeń, profili, zakresów i limitów.'),

                ], className='sidebar-scroll'),

                # ── Rail popups (fixed position, outside scroll) ──
                html.Button(id='rail-popup-backdrop', className='popup-overlay', tabIndex=-1,
                            style={'display': 'none'}, **{'aria-label': 'Zamknij panel konfiguracji'}),
                rail_popup('source-mode-popup', 'Tryb odkrywania', [
                    dcc.Dropdown(id='source-mode',placeholder='Wybierz sposób odkrywania',clearable=False,options=[
                        {'label':'Sieć tego komputera','value':'local'},{'label':'Routery i switche','value':'managed'},
                        {'label':'Sieć komputera oraz urządzenia','value':'combined'}]),
                    html.P('Zapisany wynik można otworzyć niezależnie od tego wyboru.',className='muted'),
                    html.Div(html.P('Sieć i limity konfiguruj w kroku 2 poniżej.',className='muted'), className='button-group', id='local-section'),
                ]),

                rail_popup('devices-popup', 'Urządzenia i dostęp', [
                    html.P('Ta sekcja dotyczy tylko trybu odkrywania „Routery i switche" lub '
                           '„Sieć komputera oraz urządzenia". Wybierz jeden z nich w „Tryb odkrywania", '
                           'aby dodać profile dostępu i urządzenia startowe.',
                           id='managed-section-hint', className='muted'),
                    html.Div(devices, id='managed-section', style={'display':'none'}),
                ]),

                rail_popup('advanced-popup', 'Zaawansowane — źródłowa konfiguracja JSON', [
                    html.P('Edycja dla zaawansowanych. Zmiana JSON odświeża odpowiednie formularze; podgląd zawsze pokazuje aktywne źródła.',className='muted'),
                    label('Urządzenia'),dcc.Textarea(id='seeds',value='[]'),label('Profile — tylko nazwy ENV'),dcc.Textarea(id='profiles',value='{}'),
                    label('Dozwolone zakresy'),dcc.Textarea(id='ranges',value='[]'),label('Wszystkie limity'),dcc.Textarea(id='limits',value='{}')
                ]),

                # ── sidebar-sticky: always visible scan controls ──
                html.Div([
                    html.Div([
                        html.Div(id='prog-1', className='progress-segment'),
                        html.Div(id='prog-2', className='progress-segment'),
                        html.Div(id='prog-3', className='progress-segment'),
                        html.Div(id='prog-4', className='progress-segment'),
                    ], id='config-progress', className='progress-bar'),
                    button('🔍 SKANUJ SIEĆ','start',disabled=True,className='scan-btn primary',
                           title='Uruchamia dokładnie sprawdzony plan. Najpierw wybierz projekt, zapisz edycję urządzeń/profili i przygotuj aktualny podgląd.'),
                    html.Div(id='start-reason', className='disabled-reason'),
                    button('Wyłącz kolejne uruchomienia','disarm',style={'display':'none'}),
                    html.Pre(id='status',className='status'),
                ], className='sidebar-sticky'),
            ],className='settings'),
            html.Section([
                html.Div([html.H2('Mapa i zapisane wyniki'),html.Span(id='snapshot-meta',className='muted')],className='map-heading'),
                html.Div([html.Div(dcc.Dropdown(id='snapshot',options=[{'label':'Najnowszy wynik','value':'latest'}],value='latest',clearable=False),
                                    title='Wybierz, który zapisany wynik wczytać do podglądu mapy.'),
                    button('Pokaż wynik','load',
                           title='Wczytuje wybrany zapisany wynik bez uruchamiania nowego skanowania.'),
                    html.Div(className='filter-sep'),
                    text('search','Szukaj IP / MAC / nazwy',debounce=True),
                    html.Div(dcc.Dropdown(id='vlan',options=[{'label':'Wszystkie VLAN-y','value':'all'},{'label':'VLAN nieustalony','value':'unknown'}],value='all',clearable=False),
                                 title='Filtruje VLAN ustalony z danych infrastruktury. Nie zmienia VLAN-u laptopa; sam adres IPv4 nie potwierdza numeru VLAN.'),
                    dcc.Checklist(id='expand',options=[{'label':'Hosty','value':'yes'}],value=[]),
                    html.Div(className='filter-sep'),
                    button('Ułóż','layout',
                           title='Przelicza układ grafu i dopasowuje widok do wszystkich widocznych węzłów.'),
                    button('Wyczyść','clear-filters',
                           title='Resetuje wyszukiwanie, VLAN i przełącznik hostów do wartości domyślnych.'),
                ],className='filter-bar'),
                html.P('Wspólna sieć ≠ bezpośredni kabel. Przerywana: logiczna/kandydat. Niebieska: LLDP. Zielona: z dowodów.',className='legend'),
                html.Div(id='visible-count',className='muted'),
                html.Div([
                    cyto.Cytoscape(id='map', elements=[], layout={'name':'circle','padding':65},
                                   stylesheet=STYLES, minZoom=.05, maxZoom=3, responsive=True,
                                   style={'width':'100%', 'height':'100%'}),
                    html.Div(id='map-empty-state', className='empty-state', children=[
                        html.Div('🗺', className='empty-state-icon'),
                        html.Div('Mapa jest pusta', className='empty-state-title'),
                        html.Div('Wybierz projekt i otwórz zapisany wynik lub wybierz demo offline.'
                                 if control.offline else
                                 'Wybierz projekt, skonfiguruj tryb odkrywania i zakres, a następnie uruchom skanowanie aby zobaczyć topologię sieci.',
                                 className='empty-state-desc'),
                        html.A('↑ Wybierz zapisany wynik' if control.offline else '← Konfiguracja w panelu bocznym',
                               href='#load' if control.offline else '#open-source-mode-popup',
                               className='map-empty-action'),
                    ]),
                ], className='map-frame'),
                html.Div([
                    html.Div([
                        html.Span('Obraz:', className='export-group-label'),
                        html.Div(dcc.Dropdown(id='image-format',value='png',clearable=False,
                                options=[{'label':'PNG','value':'png'},{'label':'SVG','value':'svg'}]),
                                        title='Format pliku obrazu eksportowanego z widoku mapy.'),
                        button('Eksportuj','export-image',
                               title='Obraz obejmuje widoczny kadr i aktualne filtry. Eksport JSON/CSV zawiera pełny wybrany wynik.'),
                    ], className='export-group'),
                    html.Div([
                        html.Span('Dane:', className='export-group-label'),
                        html.Div(dcc.Dropdown(id='format',value='topology-json',clearable=False,options=[{'label':t,'value':v} for t,v in [
                            ('Topologia JSON','topology-json'),('Urządzenia CSV','nodes-csv'),('Relacje CSV','edges-csv'),('Źródła JSON','source-json'),('Obserwacje CSV','source-csv')]]),
                                     title='Format danych do eksportu: pełna topologia, same węzły/relacje w CSV, lub surowe źródła do odtworzenia.'),
                        button('Zapisz','export',
                               title='Zapisuje eksport lokalnie w katalogu projektu; sekrety są redagowane przed zapisem.'),
                        button('Pobierz','download-data',
                               title='Pobiera wybrany format danych jako plik na dysk.'),
                    ], className='export-group'),
                ],className='export-bar'),
                html.Div(id='export-status',role='status'),html.Details([html.Summary('Historia i ograniczenia'),html.Div(id='history')],open=False)
            ],className='workspace'),html.Aside([html.H2('Szczegóły'),html.Div(id='details',children='Otwórz mapę i wybierz urządzenie lub połączenie, aby zobaczyć szczegóły.')],className='details')
        ]),
        html.Div([
            html.Div(className='spinner'),
            html.Div([
                html.Div('Skanowanie w toku…', className='spinner-text'),
                html.Div(id='spinner-progress', className='spinner-progress'),
            ], className='scan-progress-text'),
            button('Przerwij', 'cancel', title='Przerwij bieżące odkrywanie'),
        ], id='spinner-container', role='status', style={'display': 'none'}),
        html.Footer('Paweł Juroszek · FL Development / Dane lokalne · wyłącznie odczyt urządzeń')
    ],className='shell')
