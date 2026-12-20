"""Operator layout: same controller/IDs, guided configuration as default."""
from .widgets import label, info, button, help_inline


def create(control):
    from dash import dcc, html
    from .. import __version__
    import dash_cytoscape as cyto
    from .data import projects
    from .graph import STYLES
    def text(ident, placeholder='', **kw):
        return dcc.Input(id=ident, placeholder=placeholder, type='text', **kw)
    def number(ident, value, minimum=1):
        return dcc.Input(id=ident, type='number', value=value, min=minimum)
    def group(title, children, **kw):
        return html.Section([html.H3(title), *children], className='form-section', **kw)
    stores=[dcc.Store(id=i) for i in ['interface-facts','form-project','view-ref','job-ref','approval','editors-pending']]
    devices=[
        label('Urządzenia startowe', 'devices'), html.Ul(id='device-list', className='device-list'),
        dcc.Dropdown(id='device-edit', placeholder='Nowe urządzenie lub wybór do edycji', clearable=True),
        label('Adres IPv4 zarządzania', 'device-ip', required=True), 
        help_inline("Adres IPv4 do zarządzania urządzeniem (SNMP/SSH)", "192.0.2.10"),
        text('device-ip','np. 192.0.2.10'),
        html.Div(id='device-ip-status', role='alert', className='validation-error'),
        label('Profil dostępu', 'profiles', required=True), 
        help_inline("Profil zawiera poświadczenia dostępu do tego urządzenia", "np. 'Switch biuro'"),
        dcc.Dropdown(id='device-profile', options=[], placeholder='Wybierz zapisany profil'),
        label('Port usługi', 'port', optional=True), 
        help_inline("Port komunikacji na urządzeniu. Domyślnie 161 (SNMP) lub 22 (SSH)", "161, 22, 10161"),
        number('device-port',161),
        html.Div(id='device-port-status', role='alert', className='validation-error'),
        html.Details([html.Summary('Kontekst urządzenia — zaawansowane'), label('SNMP contextName','context', optional=True),
            help_inline("Wydzielona część konfiguracji SNMP na urządzeniu. Zwykle puste dla domyślnego kontekstu", "SNMP_CTX_VLAN10"),
            text('device-context','Puste dla domyślnego kontekstu'), label('Znajomość kontekstu adresacji'),
            dcc.Dropdown(id='device-context-status',value='default',clearable=False,options=[
                {'label':'Domyślny — bez potwierdzenia wspólnego VRF','value':'default'},
                {'label':'Nieustalony','value':'unknown'},{'label':'Potwierdzony wspólny kontekst','value':'known'}])]),
        html.Div([button('Dodaj urządzenie','device-add'),button('Zapisz edycję urządzenia','device-update'),
            button('Usuń z listy','device-remove'),button('Porzuć edycję urządzenia','device-cancel')],className='button-row'),
        html.Div(id='device-status',role='status'),
        html.Details([html.Summary('Profile dostępu — dodaj lub edytuj'),
            label('Profile dostępu','profile-editor'), dcc.Dropdown(id='profile-edit',placeholder='Nowy profil lub wybór do edycji'),
            label('Nazwa profilu', 'profile-id', required=True),
            help_inline("Wyróżniająca nazwa profilu dostępu", "Switch_biuro, Router_centrum"),
            text('profile-id','np. Switch biuro',maxLength=128),
            label('Protokół', 'profile-type', required=True), 
            help_inline("Protokół komunikacji z urządzeniem. SNMPv3 — zalecane, SNMPv2c — starsze, SSH — Cisco", "SNMPv3"),
            dcc.Dropdown(id='profile-type',value='snmp3',clearable=False,options=[
                {'label':'SNMPv3 — uwierzytelnianie i szyfrowanie','value':'snmp3'},
                {'label':'SNMPv2c — dostęp RO, bez szyfrowania','value':'snmp2'},
                {'label':'SSH — Cisco IOS','value':'ssh'}]),
            html.P('Wpisuj wyłącznie nazwy zmiennych ENV. Wartości przygotuj poza panelem przed startem aplikacji.',className='muted'),
            html.Div([label('Nazwa ENV użytkownika', 'profile-user', required=True),
                help_inline("Zmienna środowiskowa zawierająca login do SNMP/SSH", "MAPPER_SNMP_USER"),
                text('profile-user-env','MAPPER_SNMP_USER')],id='profile-user-fields'),
            html.Div([label('Nazwa ENV community', 'profile-community', required=True),
                help_inline("Ciąg znaków dla dostępu SNMPv2c (read-only community)", "MAPPER_SNMP_COMMUNITY"),
                text('profile-community-env','MAPPER_SNMP_COMMUNITY')],id='profile-v2-fields'),
            html.Div([label('Nazwa ENV klucza uwierzytelniania', 'profile-auth', required=True),
                help_inline("Hasło/klucz dla uwierzytelniania SNMPv3", "MAPPER_SNMP_AUTH"),
                text('profile-auth-env','MAPPER_SNMP_AUTH'),
                label('Nazwa ENV klucza szyfrowania', 'profile-priv', required=True),
                help_inline("Hasło/klucz dla szyfrowania SNMPv3 (privacy)", "MAPPER_SNMP_PRIV"),
                text('profile-priv-env','MAPPER_SNMP_PRIV'),
                label('Algorytm uwierzytelniania', 'profile-auth-protocol', optional=True),
                help_inline("Algorytm haszowania dla SNMPv3. SHA-256 jest bezpieczniejszy", "SHA-256"),
                dcc.Dropdown(id='profile-auth-protocol',value='sha256',clearable=False,
                    options=[{'label':'SHA-256','value':'sha256'},{'label':'SHA-1 — zgodność ze starszym urządzeniem','value':'sha1'}]),
                html.P('Szyfrowanie: AES-128.',className='muted')],id='profile-v3-fields'),
            html.Div([label('Nazwa ENV hasła — opcjonalnie', 'profile-password', optional=True),
                help_inline("Opcjonalnie hasło SSH lub SSH agent. Zostawić puste jeśli używasz kluczy", "MAPPER_SSH_PASSWORD"),
                text('profile-password-env','Puste: klucz lub agent SSH'),
                label('Plik zweryfikowanych kluczy known_hosts', 'profile-known', required=True),
                help_inline("Ścieżka do pliku known_hosts z podpisami hostów SSH (bezpieczeństwo)", "/home/user/.ssh/known_hosts"),
                text('profile-known-hosts','Pełna ścieżka do pliku')],id='profile-ssh-fields'),
            html.Div([button('Zapisz profil','profile-save'),button('Usuń profil','profile-remove'),button('Porzuć edycję profilu','profile-cancel')],className='button-row'),
            html.Div(id='profile-status',role='status')]),
        label('Dozwolone zakresy zarządzania', 'ranges', required=True),
        help_inline("Zakresy IPv4 w notacji CIDR. Urządzenia spoza tych zakresów będą ignorowane", "192.0.2.0/24\\n10.0.0.0/8"),
        dcc.Textarea(id='management-ranges',value='',placeholder='Jeden prefiks w wierszu, np. 192.0.2.0/24'),
        html.Div(id='management-ranges-status', role='alert', className='validation-error'),
        label('Odczyt kolejnych urządzeń przez LLDP','recursive', optional=True),
        help_inline("Automatyczne odkrywanie sąsiadów (LLDP) w dozwolonych zakresach", "Zalecane dla topologii"),
        dcc.Checklist(id='recursive',options=[{'label':'Odkrywaj sąsiadów w dozwolonym zakresie','value':'yes'}],value=[]),
        label('Profil dla sąsiadów LLDP','recursive-profile', optional=True),
        help_inline("Profil dostępu dla automatycznie odkrytych urządzeń", "np. ten sam co główny profil"),
        dcc.Dropdown(id='recursive-profile',placeholder='Profil dla sąsiadów LLDP')]
    return html.Div([
        *stores,dcc.Interval(id='poll',interval=1000),dcc.Download(id='download'),
        html.Header([html.Div([html.Span('FL / MAPPER · '+__version__,className='brand'),html.H1('Mapa Twojej sieci'),html.P('Odkrywaj, sprawdzaj i przeglądaj zapisane wyniki')]),
            html.Div(
            html.Div([
                html.Span('🔒 OFFLINE MODE', style={'fontWeight':'600','marginRight':'8px'}),
                html.Span('Skanowanie wyłączone — użyj "Demo offline" lub załaduj zapisany wynik', style={'fontSize':'12px','color':'#93a9bb'})
            ], className='badge', style={'display':'flex','alignItems':'center','gap':'8px','padding':'10px 14px'})
            if control.offline 
            else html.Div('TRYB LOKALNY · start ręczny',className='badge')
        )]),
        html.Section([label('1. Projekt'),dcc.Dropdown(id='project',options=projects(control.root),placeholder='Wybierz projekt',clearable=False),
            text('new-name','Nazwa nowego projektu',maxLength=128),button('Utwórz projekt','create'),button('Demo offline','demo'),button('Odśwież listę','refresh-projects'),
            dcc.Upload(id='upload',children=button('Importuj zapisany wynik JSON','upload-label'),multiple=False,accept='.json')],className='project-bar'),
        html.P('Zapisz konfigurację przed zmianą projektu lub odświeżeniem karty. Niezapisany szkic pozostaje tylko w tej karcie.',className='draft-note'),
        html.Details([html.Summary('Miejsce zapisu projektów'),html.Code(str(control.root))]),
        html.Div(id='message',role='status',className='message'),
        html.Main([
            html.Aside([
                group('2. Co chcesz odkryć?',[
                    dcc.Dropdown(id='source-mode',placeholder='Wybierz sposób odkrywania',clearable=False,options=[
                        {'label':'Sieć tego komputera','value':'local'},{'label':'Routery i switche','value':'managed'},
                        {'label':'Sieć komputera oraz urządzenia','value':'combined'}]),
                    html.P('Zapisany wynik można otworzyć niezależnie od tego wyboru.',className='muted')]),
                group('3. Połączenie i zakres',[
                    button('Pokaż dostępne połączenia','interfaces'),label('Połączenie sieciowe', 'interface', required=True),
                    help_inline("Interfejs sieciowy tego komputera do badania sieci", "en0, eth0, wlan0"),
                    dcc.Dropdown(id='interface',placeholder='Wybierz połączenie IPv4', searchable=True, clearable=True, maxHeight=300),label('Zakres IPv4', 'cidr', required=True),
                    help_inline("Adres sieci IPv4 w notacji CIDR. /24 = 256 adresów, /25 = 128 adresów", "192.0.2.0/24"),
                    text('cidr','np. 192.0.2.0/24'),
                    html.Div(id='cidr-status', role='alert', className='validation-error'),
                    html.Div(id='interface-info',className='muted')],id='local-section'),
                group('3. Urządzenia i dostęp',devices,id='managed-section',style={'display':'none'}),
                group('4. Limity i powtarzanie',[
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
                    html.P('Domyślnie jedno uruchomienie. Ustawienia ICMP nie dotyczą liczby urządzeń SNMP/SSH.',className='muted')]),
                html.Details([html.Summary('Zaawansowane — źródłowa konfiguracja JSON'),html.P('Edycja dla zaawansowanych. Zmiana JSON odświeża odpowiednie formularze; podgląd zawsze pokazuje aktywne źródła.',className='muted'),
                    label('Urządzenia'),dcc.Textarea(id='seeds',value='[]'),label('Profile — tylko nazwy ENV'),dcc.Textarea(id='profiles',value='{}'),
                    label('Dozwolone zakresy'),dcc.Textarea(id='ranges',value='[]'),label('Wszystkie limity'),dcc.Textarea(id='limits',value='{}')]),
                group('5. Sprawdź i rozpocznij',[
                    html.Div(id='editor-pending-text',className='muted'),button('Zapisz konfigurację','save'),
                    html.Div(id='save-success', className='save-success-message'),
                    html.Div([button('Sprawdź konfigurację — bez skanowania','prepare',disabled=control.offline),info('prepare','Sprawdzenie konfiguracji')],className='action-help'),
                    html.Pre(id='preview',children='Wybierz projekt i sposób odkrywania, następnie sprawdź konfigurację.',className='preview'),
                    html.Div([button('Rozpocznij odkrywanie','start',disabled=True,className='primary'),info('start','Rozpoczęcie odkrywania')],className='action-help'),
                    html.Div(id='start-reason',className='muted'),button('Przerwij bieżące odkrywanie','cancel'),button('Wyłącz kolejne uruchomienia','disarm'),html.Pre(id='status',className='status')])
            ],className='settings'),
            html.Section([
                html.Div([html.H2('6. Mapa i zapisane wyniki'),html.Span(id='snapshot-meta',className='muted')],className='map-heading'),
                html.Div([dcc.Dropdown(id='snapshot',options=[{'label':'Najnowszy wynik','value':'latest'}],value='latest',clearable=False),button('Pokaż zapisany wynik','load'),text('search','Szukaj IP / MAC / nazwy',debounce=True),
                    dcc.Dropdown(id='vlan',options=[{'label':'Wszystkie VLAN-y','value':'all'},{'label':'VLAN nieustalony','value':'unknown'}],value='all',clearable=False),info('vlan','Filtr VLAN'),
                    dcc.Checklist(id='expand',options=[{'label':'Pokaż hosty w dużym grafie','value':'yes'}],value=[]),button('Dopasuj i ułóż','layout'),button('Wyczyść filtry','clear-filters')],className='filters'),
                html.P('Wspólna sieć nie oznacza bezpośredniego kabla. Linie przerywane: relacja logiczna lub kandydat. Niebieska: LLDP. Zielona: przypisanie z dowodów.',className='legend'),
                html.Div(id='visible-count',className='muted'),cyto.Cytoscape(id='map',elements=[],layout={'name':'circle','padding':65},stylesheet=STYLES,minZoom=.05,maxZoom=3,responsive=False,style={'height':'60vh','minHeight':'350px','width':'100%'}),
                html.Div([button('PNG widoku','png'),button('SVG widoku','svg'),info('image','Eksport obrazu'),
                    dcc.Dropdown(id='format',value='topology-json',clearable=False,options=[{'label':t,'value':v} for t,v in [
                        ('Topologia JSON — pełny wynik','topology-json'),('Urządzenia CSV','nodes-csv'),('Relacje CSV','edges-csv'),('Źródła JSON — do odtworzenia','source-json'),('Obserwacje CSV','source-csv')]]),
                    button('Zapisz prywatny eksport','export'),button('Pobierz kopię','download-data')],className='exports'),
                html.Div(id='export-status',role='status'),html.Details([html.Summary('Historia i ograniczenia'),html.Div(id='history')],open=False)
            ],className='workspace'),html.Aside([html.H2('Szczegóły'),html.Div(id='details',children='Otwórz mapę i wybierz urządzenie lub połączenie.')],className='details')
        ]),html.Footer('Pawel Juroszek · FL Development / Dane lokalne · wyłącznie odczyt urządzeń')
    ],className='shell')
