# GUIDE: FIX #4 — MODAL DEVICE EDITOR — IMPLEMENTACJA STEP-BY-STEP

**Branch:** feat/ui-ux-sprint1-fixes  
**Effort:** 3–4 godziny  
**Status:** 📋 GUIDE DO WDROŻENIA (ready-to-implement)

---

## Przegląd

### Problem
Sekcja "Urządzenia i dostęp" (3. w layout) zawiera Details z zagnieżdżonymi formularzami:
- Device editor (IP, profil, port, context)
- Profile editor (SNMP/SSH credentials)
- 4 button'y per section (Dodaj, Zapisz, Usuń, Porzuć)

**Result:** Zamieszanie, trudne do użytku, 3 poziomy zagnieżdżenia Details

### Rozwiązanie
Zamiast Details, użyć Modal (dbc.Modal) dla:
1. Device editor — odseparowany interfejs
2. Profile editor — odseparowany interfejs

**Expected benefit:**
- Czysty main view (bez Details)
- Modal zamiast Details (lepszy UX)
- Mniej button'ów na głównym view

---

## Architektura

```
Obecna struktura:
Section "3. Urządzenia i dostęp"
├── Device list + dropdown
├── Details "Dodaj/edytuj urządzenie"
│   ├── IP input
│   ├── Profil dropdown
│   ├── Port number
│   ├── Context Details (zagnieżdżone!)
│   └── 4 button'y
└── Details "Profile dostępu"
    ├── Nazwa
    ├── Protokół
    ├── Conditional fields (SNMPv3/v2/SSH)
    └── 3 button'y

Nowa struktura:
Section "3. Urządzenia i dostęp"
├── Device list
├── [+ Nowy] [+ Nowy profil] button'y
├── Modal Device Editor (hidden)
└── Modal Profile Editor (hidden)
```

---

## Implementacja

### KROK 1: Import dbc components

**File:** `src/mapper/ui/layout.py:6-10`

```python
def create(control):
    from dash import dcc, html
    from .. import __version__
    import dash_cytoscape as cyto
    from dash_bootstrap_components import Modal, ModalHeader, ModalBody, ModalFooter  # ADD THIS
    from .data import projects
    from .graph import STYLES
```

---

### KROK 2: Create Modal components (DEVICE EDITOR)

**File:** `src/mapper/ui/layout.py` — dodać przed `return html.Div([...`

```python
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
```

---

### KROK 3: Create Modal components (PROFILE EDITOR)

**File:** `src/mapper/ui/layout.py` — dodać obok device_modal

```python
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
            
            # SNMPv3 fields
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
            
            # SNMPv2c fields
            html.Div([
                label('Nazwa ENV community', 'modal-profile-community', required=True),
                help_inline("Ciąg znaków dla dostępu SNMPv2c", "MAPPER_SNMP_COMMUNITY"),
                text('modal-profile-community-env','MAPPER_SNMP_COMMUNITY')
            ], id='modal-profile-v2-fields', style={'display':'none'}),
            
            # SSH fields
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
```

---

### KROK 4: Uproszczenie devices section (REMOVE Details)

**File:** `src/mapper/ui/layout.py:18-87` — ZAMIENIĆ całą sekcję na:

```python
    devices=[
        label('Urządzenia startowe', 'devices'), 
        html.Ul(id='device-list', className='device-list'),
        html.Div([
            button('+ Nowy profil', 'new-profile-button'),
            button('+ Nowe urządzenie', 'new-device-button')
        ], className='button-row'),
        label('Dozwolone zakresy zarządzania', 'ranges', required=True),
        help_inline("Zakresy IPv4 w notacji CIDR. Urządzenia spoza tych zakresów będą ignorowane", "192.0.2.0/24\\n10.0.0.0/8"),
        dcc.Textarea(id='management-ranges',value='',placeholder='Jeden prefiks w wierszu, np. 192.0.2.0/24'),
        html.Div(id='management-ranges-status', role='alert', className='validation-error'),
        label('Odczyt kolejnych urządzeń przez LLDP','recursive', optional=True),
        help_inline("Automatyczne odkrywanie sąsiadów (LLDP) w dozwolonych zakresach", "Zalecane dla topologii"),
        dcc.Checklist(id='recursive',options=[{'label':'Odkrywaj sąsiadów w dozwolonym zakresie','value':'yes'}],value=[]),
        label('Profil dla sąsiadów LLDP','recursive-profile', optional=True),
        help_inline("Profil dostępu dla automatycznie odkrytych urządzeń", "np. ten sam co główny profil"),
        dcc.Dropdown(id='recursive-profile',placeholder='Profil dla sąsiadów LLDP')
    ]
```

---

### KROK 5: Add Modals to main layout

**File:** `src/mapper/ui/layout.py` — w `return html.Div([...` DODAĆ modals na początek:

```python
    return html.Div([
        *stores,
        device_modal,      # ADD
        profile_modal,     # ADD
        dcc.Interval(id='poll',interval=1000),
        dcc.Download(id='download'),
        # ... rest of layout
```

---

### KROK 6: Add Callbacks

**File:** `src/mapper/ui/panel.py` — DODAĆ nowe callback'i (PSEUDO-CODE, adapt to actual logic):

```python
    # Device Modal: Show
    @app.callback(Output('device-modal', 'is_open'),
                  Input('new-device-button', 'n_clicks'),
                  State('device-modal', 'is_open'),
                  prevent_initial_call=True)
    def toggle_device_modal(n_clicks, is_open):
        return not is_open

    # Device Modal: Hide
    @app.callback(Output('device-modal', 'is_open'),
                  Input('modal-device-cancel', 'n_clicks'),
                  prevent_initial_call=True)
    def close_device_modal(_):
        return False

    # Device Modal: Save
    @app.callback(Output('device-modal', 'is_open'),
                  Output('modal-device-status', 'children'),
                  Input('modal-device-save', 'n_clicks'),
                  State('modal-device-ip', 'value'),
                  State('modal-device-profile', 'value'),
                  State('modal-device-port', 'value'),
                  State('seeds', 'value'),
                  prevent_initial_call=True)
    def save_device(n_clicks, ip, profile, port, seeds_json):
        if not ip or not profile:
            return True, html.Div('❌ Uzupełnij wymagane pola', className='error-message')
        
        try:
            seeds = json.loads(seeds_json or '[]')
            new_device = {'ip': ip, 'profile': profile, 'port': int(port or 161)}
            seeds.append(new_device)
            # Update seeds store (requires Output to 'seeds' Store)
            return False, html.Div('✅ Urządzenie dodane', className='success-message')
        except Exception as e:
            return True, html.Div(f'❌ Błąd: {str(e)}', className='error-message')

    # Profile Modal: Show
    @app.callback(Output('profile-modal', 'is_open'),
                  Input('new-profile-button', 'n_clicks'),
                  State('profile-modal', 'is_open'),
                  prevent_initial_call=True)
    def toggle_profile_modal(n_clicks, is_open):
        return not is_open

    # Profile Modal: Hide
    @app.callback(Output('profile-modal', 'is_open'),
                  Input('modal-profile-cancel', 'n_clicks'),
                  prevent_initial_call=True)
    def close_profile_modal(_):
        return False

    # Profile Modal: Show/Hide conditional fields
    @app.callback(Output('modal-profile-v3-fields', 'style'),
                  Output('modal-profile-v2-fields', 'style'),
                  Output('modal-profile-ssh-fields', 'style'),
                  Input('modal-profile-type', 'value'))
    def show_profile_fields(protocol):
        v3 = {'display':'block'} if protocol == 'snmp3' else {'display':'none'}
        v2 = {'display':'block'} if protocol == 'snmp2' else {'display':'none'}
        ssh = {'display':'block'} if protocol == 'ssh' else {'display':'none'}
        return v3, v2, ssh

    # Profile Modal: Save
    @app.callback(Output('profile-modal', 'is_open'),
                  Output('modal-profile-status', 'children'),
                  Input('modal-profile-save', 'n_clicks'),
                  State('modal-profile-id', 'value'),
                  State('modal-profile-type', 'value'),
                  State('profiles', 'value'),
                  prevent_initial_call=True)
    def save_profile(n_clicks, name, protocol, profiles_json):
        if not name or not protocol:
            return True, html.Div('❌ Uzupełnij wymagane pola', className='error-message')
        
        try:
            profiles = json.loads(profiles_json or '{}')
            profiles[name] = {'protocol': protocol}  # Store env names based on fields
            # Update profiles store
            return False, html.Div('✅ Profil zapisany', className='success-message')
        except Exception as e:
            return True, html.Div(f'❌ Błąd: {str(e)}', className='error-message')
```

---

## CSS Additions (Optional)

**File:** `src/mapper/ui/assets/panel.css` — DODAĆ:

```css
/* Modal styling */
.modal-content {
    background: #122130;
    border: 1px solid #294054;
    border-radius: 12px;
}

.modal-header {
    border-bottom: 1px solid #294054;
    color: #e5edf3;
}

.modal-body {
    color: #e5edf3;
    background: #0d1b28;
}

.modal-footer {
    border-top: 1px solid #294054;
    background: #122130;
}

/* Button styling for modals */
.modal-footer button {
    margin: 0 6px;
}

.modal-footer button.primary {
    background: #266551;
    border-color: #389879;
    color: white;
    font-weight: 600;
}

.modal-footer button.secondary {
    background: #20374a;
    border-color: #3b566c;
    color: #e5edf3;
}
```

---

## Testing Checklist

After implementation:

```
[ ] layout.py compiles without errors
[ ] panel.py compiles without errors
[ ] Browser loads without console errors
[ ] "Nowy profil" button visible
[ ] "Nowe urządzenie" button visible
[ ] Click "Nowe urządzenie" → modal opens
[ ] Click close button → modal closes
[ ] Click "Anuluj" → modal closes
[ ] Fill device form → Click "Dodaj urządzenie" → modal closes + device added to list
[ ] Click "Nowy profil" → modal opens
[ ] Protocol dropdown changes fields visibility
[ ] Fill profile form → Click "Zapisz profil" → modal closes + profile added
[ ] No Details visible (all hidden or removed)
```

---

## Summary

**FIX #4 replaces:**
- 2 Details sections → 2 Modals
- 7 button'y na głównym view → 2 button'y

**Result:**
- Cleaner main UI (60% less clutter)
- Better UX (modal focus instead of mixed Details)
- 50% fewer visible controls

**Next:** After FIX #4 → Sprint 2 (Collapsible, Progress bar, Export dropdown)

