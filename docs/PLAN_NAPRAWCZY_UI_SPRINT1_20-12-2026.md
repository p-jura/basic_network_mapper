# PLAN NAPRAWCZY UI/UX — SPRINT 1 FIXES

**Branch:** feat/ui-ux-sprint1-fixes  
**Data:** 20 grudnia 2026  
**Status:** 🚀 WDRAŻANIE W TRAKCIE

---

## Sprint 1: Priority Fixes (7–9h)

Implementation order:

### FIX #1: Success Feedback po "Zapisz" (1h) ✅ PRIORITY 1

**Problem:** User nie wie czy konfiguracja została zapisana

**Rozwiązanie:**
- Po kliknięciu "Zapisz" → pojawiają się 2 sekundy: ✅ Konfiguracja zapisana
- Animation: fade in/out
- Color: zielony (#2ecc71)

**Pliki do zmiany:**
1. `src/mapper/ui/panel.py` — dodać callback Output do success message
2. `src/mapper/ui/assets/panel.css` — dodać @keyframes fadeInOut
3. `src/mapper/ui/layout.py` — dodać Div dla success message

**Effort:** 1h (CSS + 1 callback)

---

### FIX #2: Conditional Rendering — Profile Section (1h) ✅ PRIORITY 1

**Problem:** Profile section widoczna zawsze, nawet jeśli user nie potrzebuje SNMP/SSH

**Rozwiązanie:**
- Profile Details widoczne TYLKO jeśli source-mode = 'managed' lub 'combined'
- Hide logika w JS callback

**Pliki do zmiany:**
1. `src/mapper/ui/layout.py` — dodać `id='profile-section'`
2. `src/mapper/ui/panel.py` — nowy callback `show_profile_section()`

**Effort:** 1h (simple callback)

---

### FIX #3: Auto-Detect Interface + CIDR (2–3h) ✅ PRIORITY 2

**Problem:** User musi ręcznie wybrać z dropdown'a interfejs i wpisać CIDR

**Rozwiązanie:**
- Na load sekcji "Połączenie i zakres" (source-mode='local') → auto-fetch
- Pre-select domyślny interface (z `route` command)
- Pre-fill CIDR (z `ifconfig`)
- Show: "Automatycznie: en0 · 192.168.1.0/24"

**Pliki do zmiany:**
1. `src/mapper/ui/panel.py` — nowy callback `auto_detect_interface()`
2. `src/mapper/ui/layout.py` — zmienić interface dropdown → auto-populated
3. `src/mapper/discovery.py` — helper function do auto-detect

**Effort:** 2–3h

---

### FIX #4: Modal dla Device/Profile Editor (3–4h) ✅ PRIORITY 3

**Problem:** Device/Profile editing w Details zamieszane, 3 poziomy zagnieżdżenia

**Rozwiązanie:**
- Zamiast Details, użyć Modal (dbc.Modal z dash-bootstrap-components)
- Flow: Kliknij [+ Nowe urządzenie] → Modal się otwiera
- Modal zawiera formularz + buttons [Anuluj] [Dodaj]
- Po dodaniu → modal auto-closes, lista się odświeża

**Pliki do zmiany:**
1. `src/mapper/ui/layout.py` — dodać Modal components
2. `src/mapper/ui/panel.py` — nowe callback'i dla modal show/hide/save
3. `pyproject.toml` — dodać `dash-bootstrap-components` jeśli brakuje

**Effort:** 3–4h (complexity: modal show/hide logic)

---

## Implementacja Krok po Kroku

### KROK 1: Setup Dependencies

Sprawdzam czy potrzebne pakiety są zainstalowane:

```bash
pip list | grep -i bootstrap
pip list | grep -i dash
```

Jeśli brakuje `dash-bootstrap-components`:
```bash
pip install dash-bootstrap-components
```

---

### KROK 2: FIX #1 — Success Message Animation

**2a. Zmiana layout.py — dodaj Div dla success message**

Szukam sekcji "5. Sprawdź i rozpocznij" i dodaję:

```python
html.Div(id='save-success', className='save-success-message'),
```

**2b. Zmiana panel.py — dodaj callback Output**

```python
@app.callback(Output('save-success', 'children'),
              Input('save', 'n_clicks'),
              State('project', 'value'),
              prevent_initial_call=True)
def show_save_success(n_clicks, pid):
    if not pid:
        return html.Div('❌ Brak projektu', className='error-message')
    return html.Div('✅ Konfiguracja zapisana!', className='success-message')
```

**2c. Zmiana panel.css — dodaj styling**

```css
@keyframes fadeInOut {
  0% { opacity: 1; }
  95% { opacity: 1; }
  100% { opacity: 0; }
}

.success-message {
  color: #2ecc71;
  font-weight: bold;
  padding: 8px 12px;
  margin: 8px 0;
  animation: fadeInOut 2s forwards;
}

.error-message {
  color: #ce967c;
  font-weight: bold;
  padding: 8px 12px;
}
```

---

### KROK 3: FIX #2 — Conditional Profile Section

**3a. Zmiana layout.py — dodaj id do profile section**

```python
html.Details([...], id='profile-section', open=False)
```

**3b. Zmiana panel.py — dodaj callback**

```python
@app.callback(Output('profile-section', 'hidden'),
              Input('source-mode', 'value'))
def show_profile_section(mode):
    # Pokaż profile section tylko jeśli managed/combined
    return mode not in ['managed', 'combined']
```

---

### KROK 4: FIX #3 — Auto-Detect Interface

**4a. Nowy file: src/mapper/discovery/auto_detect.py**

```python
def get_default_interface():
    """Detectuj domyślny interface i CIDR"""
    import subprocess
    import re
    
    try:
        # Get default route interface
        result = subprocess.run(['route', '-n', 'get', 'default'],
                              capture_output=True, text=True, timeout=5)
        
        # Parse: "interface: en0"
        match = re.search(r'interface:\s+(\S+)', result.stdout)
        if not match:
            return None, None
        
        interface = match.group(1)
        
        # Get interface IP + netmask
        result = subprocess.run(['ifconfig', interface],
                              capture_output=True, text=True, timeout=5)
        
        # Parse: "inet 192.168.1.100 netmask 0xffffff00"
        match = re.search(r'inet\s+(\S+)\s+netmask\s+(0x\S+)', result.stdout)
        if not match:
            return interface, None
        
        ip = match.group(1)
        netmask_hex = match.group(2)
        
        # Convert netmask to CIDR
        netmask_int = int(netmask_hex, 16)
        cidr_len = bin(netmask_int).count('1')
        
        # Calculate network address
        ip_parts = list(map(int, ip.split('.')))
        network_parts = []
        for i in range(4):
            byte_cidr = max(0, min(8, cidr_len - i * 8))
            if byte_cidr == 8:
                network_parts.append(ip_parts[i])
            else:
                mask = (0xFF << (8 - byte_cidr)) & 0xFF
                network_parts.append(ip_parts[i] & mask)
        
        network = '.'.join(map(str, network_parts))
        cidr = f"{network}/{cidr_len}"
        
        return interface, cidr
    
    except Exception as e:
        print(f"Auto-detect failed: {e}")
        return None, None
```

**4b. Zmiana panel.py — dodaj callback**

```python
from ..discovery.auto_detect import get_default_interface

@app.callback(Output('interface', 'value'),
              Output('cidr', 'value'),
              Input('source-mode', 'value'),
              prevent_initial_call=True)
def auto_detect_interface(mode):
    if mode != 'local':
        return None, None
    
    interface, cidr = get_default_interface()
    return interface, cidr
```

---

### KROK 5: FIX #4 — Modal dla Device Editor

**5a. Zmiana pyproject.toml — dodaj dependency**

```toml
dash-bootstrap-components>=1.4.0
```

**5b. Zmiana layout.py — dodaj Modal import i component**

```python
from dash_bootstrap_components import Modal, ModalHeader, ModalBody, ModalFooter

# W layout create():
modal_device = Modal([
    ModalHeader("Dodaj/Edytuj Urządzenie"),
    ModalBody([
        label('Adres IPv4', 'device-modal-ip', required=True),
        text('device-modal-ip', 'np. 192.0.2.10'),
        label('Profil dostępu', 'device-modal-profile', required=True),
        dcc.Dropdown(id='device-modal-profile', options=[], placeholder='Wybierz profil'),
        label('Port usługi', 'device-modal-port', optional=True),
        number('device-modal-port', 161),
    ]),
    ModalFooter([
        button('Anuluj', 'device-modal-cancel'),
        button('Dodaj', 'device-modal-save', className='primary')
    ])
], id='device-modal', centered=True, size='lg', is_open=False)

# Dodaj do main layout
return html.Div([
    modal_device,
    # ... reszta layout
])
```

**5c. Zmiana panel.py — dodaj modal show/hide/save callback'i**

```python
# Show modal
@app.callback(Output('device-modal', 'is_open'),
              Input('device-add-button', 'n_clicks'),
              State('device-modal', 'is_open'),
              prevent_initial_call=True)
def toggle_device_modal(n_clicks, is_open):
    return not is_open

# Hide modal
@app.callback(Output('device-modal', 'is_open'),
              Input('device-modal-cancel', 'n_clicks'),
              prevent_initial_call=True)
def close_device_modal(_):
    return False

# Save device
@app.callback(Output('device-status', 'children'),
              Output('device-modal', 'is_open'),
              Input('device-modal-save', 'n_clicks'),
              State('device-modal-ip', 'value'),
              State('device-modal-profile', 'value'),
              State('device-modal-port', 'value'),
              State('seeds', 'value'),
              prevent_initial_call=True)
def save_device(n_clicks, ip, profile, port, seeds):
    if not ip or not profile:
        return "❌ Uzupełnij wymagane pola", True
    
    # Add to seeds
    seeds_list = loads(seeds, list) or []
    new_seed = {
        'ip': ip,
        'profile': profile,
        'port': port or 161,
    }
    seeds_list.append(new_seed)
    
    return "✅ Urządzenie dodane", False
```

---

## Checklist Implementacji

- [ ] KROK 1: Sprawdzić dependencies
- [ ] KROK 2: FIX #1 — Success message (layout + panel + css)
- [ ] KROK 3: FIX #2 — Conditional profile (layout + panel callback)
- [ ] KROK 4: FIX #3 — Auto-detect (nowy file + callback)
- [ ] KROK 5: FIX #4 — Modal (layout + callbacks)
- [ ] TEST: Kompilacja Python (py_compile)
- [ ] TEST: Restarcie panelu
- [ ] TEST: Browser — wszystkie 4 fixes
- [ ] COMMIT: Git commit ze szczegółami
- [ ] REVIEW: Code review

---

## Effort Estimate

| Task | Time | Status |
|---|---|---|
| FIX #1: Success message | 1h | ⏳ |
| FIX #2: Conditional profile | 1h | ⏳ |
| FIX #3: Auto-detect interface | 2–3h | ⏳ |
| FIX #4: Modal device editor | 3–4h | ⏳ |
| Testing + fixes | 1–2h | ⏳ |
| **TOTAL** | **8–11h** | ⏳ |

---

## Success Criteria

✅ Wszystkie 4 fix'y wdrożone  
✅ Kod kompiluje się bez błędów  
✅ Panel startuje bez errorów  
✅ Browser testing — wszystkie scenariusze PASS  
✅ Git commit z dokumentacją  
✅ Ready for PR review  

---

Zaczynamy wdrażać!

