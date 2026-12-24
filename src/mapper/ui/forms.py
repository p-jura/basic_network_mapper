"""Guided adapters for the existing v1 config. No credentials or network I/O."""
import copy
import ipaddress
import json
from ..config import validate_config, validate_profile
from ..errors import MapperError
from .messages import problem

MODES={'local','managed','combined'}


# Walidacja dla real-time feedback (Kod 4.1)
def validate_ip(value):
    """Walidacja IP dla client-side feedback."""
    if not value or not isinstance(value, str):
        return None, ""
    try:
        ipaddress.IPv4Address(value.strip())
        return "valid", "✅ Adres jest poprawny"
    except ValueError:
        return "invalid", f"❌ '{value}' nie jest poprawnym IP (format: 192.0.2.10)"


def validate_cidr(value):
    """Walidacja CIDR dla client-side feedback."""
    if not value or not isinstance(value, str):
        return None, ""
    try:
        ipaddress.IPv4Network(value.strip(), strict=False)
        return "valid", "✅ Zakres CIDR jest poprawny"
    except ValueError:
        return "invalid", f"❌ '{value}' nie jest poprawnym CIDR (format: 192.0.2.0/24)"


def validate_port(value):
    """Walidacja Port dla client-side feedback."""
    if value is None or value == '':
        return None, ""
    try:
        port = int(value)
        if 1 <= port <= 65535:
            return "valid", "✅ Port jest poprawny"
        else:
            return "invalid", f"❌ Port {port} poza zakresem 1-65535"
    except (ValueError, TypeError):
        return "invalid", f"❌ Port musi być liczbą"


def validate_number(value, minimum=None, maximum=None):
    """Walidacja liczby dla client-side feedback."""
    if value is None or value == '':
        return None, ""
    try:
        num = float(value)
        if minimum is not None and num < minimum:
            return "invalid", f"❌ Liczba musi być >= {minimum}"
        if maximum is not None and num > maximum:
            return "invalid", f"❌ Liczba musi być <= {maximum}"
        return "valid", ""
    except (ValueError, TypeError):
        return "invalid", f"❌ Musi być liczbą"


def mode_for(config):
    return 'combined' if config.get('basic') and config.get('seeds') else 'local' if config.get('basic') else 'managed' if config.get('seeds') else None


def active_config(config, mode, *, ranges=None, rate=None, parallel=None, timeout=None):
    result=copy.deepcopy(config)
    if mode is not None:
        if mode not in MODES:raise MapperError('UI_MODE_REQUIRED')
        if mode=='local':
            result.update(seeds=[],allowed_ranges=[],recursive=False)
            result.pop('recursive_profile_id',None)
        elif mode=='managed':result['basic']=None
        if mode in {'managed','combined'} and not result.get('seeds'):
            raise MapperError('UI_MANAGED_TARGETS_REQUIRED')
        if mode in {'local','combined'} and not result.get('basic'):
            raise MapperError('BASIC_INTERFACE_AND_CIDR_REQUIRED')
    if ranges is not None and mode!='local':
        try:result['allowed_ranges']=[str(ipaddress.IPv4Network(n)) for n in ranges.replace(',','\n').split()]
        except (ValueError,AttributeError):raise MapperError('INVALID_PREFIX') from None
    for key,value in [('rate',rate),('ping_parallel',parallel),('basic_timeout',timeout)]:
        if value is not None:result.setdefault('limits',{})[key]=value
    return validate_config(result,result['project_id'])


def profile_value(kind,user,community,auth,priv,protocol,password,known):
    if kind=='snmp2':value={'type':kind,'community_env':(community or '').strip()}
    elif kind=='snmp3':value={'type':kind,'user_env':(user or '').strip(),'auth_key_env':(auth or '').strip(),'priv_key_env':(priv or '').strip(),'auth_protocol':protocol or 'sha256'}
    elif kind=='ssh':
        value={'type':kind,'user_env':(user or '').strip(),'known_hosts':(known or '').strip(),'device_type':'cisco_ios'}
        if password:value['password_env']=password.strip()
    else:raise MapperError('INVALID_PROFILE')
    return validate_profile(value)


def seed_value(ip,profile,port,context,status,profiles):
    try:address=str(ipaddress.IPv4Address((ip or '').strip()))
    except ValueError:raise MapperError('INVALID_SEED') from None
    if not profile or profile not in profiles:raise MapperError('UI_PROFILE_REQUIRED')
    if type(port) is not int or not 1<=port<=65535:raise MapperError('INVALID_PORT')
    if status not in {'default','known','unknown'}:raise MapperError('INVALID_CONTEXT')
    return {'ip':address,'port':port,'profile_id':profile,'context':context or '', 'context_status':status}


def loads(value,typ):
    try:result=json.loads(value)
    except (TypeError,ValueError):raise MapperError('INVALID_CONFIG') from None
    if not isinstance(result,typ):raise MapperError('INVALID_CONFIG')
    return result


def device_rows(raw):
    rows=loads(raw,list)
    if not all(isinstance(r,dict) for r in rows):raise MapperError('INVALID_CONFIG')
    return rows


def profile_rows(raw):
    rows=loads(raw,dict)
    if not all(isinstance(r,dict) for r in rows.values()):raise MapperError('INVALID_PROFILE')
    return rows


EDITOR_IDS = ['device-edit','device-ip','device-profile','device-port','device-context','device-context-status',
              'profile-edit','profile-id','profile-type','profile-user-env','profile-community-env','profile-auth-env',
              'profile-priv-env','profile-auth-protocol','profile-password-env','profile-known-hosts']


def editors_dirty(mode,selected,ip,profile,port,context,status,chosen,name,kind,user,community,auth,priv,protocol,password,known,seeds,profiles):
    if mode not in {'managed','combined'}:return False
    try:
        devices=device_rows(seeds);p=profile_rows(profiles)
        row=devices[int(selected)] if selected is not None and 0<=int(selected)<len(devices) else None
        if row is not None or ip or profile or context:
            value=seed_value(ip,profile,port,context,status,p)
            original=seed_value(row['ip'],row['profile_id'],row.get('port',161),row.get('context',''),row.get('context_status','default'),p) if row else None
            if value!=original:return True
        if name or any((user,community,auth,priv,password,known)):
            value=profile_value(kind,user,community,auth,priv,protocol,password,known)
            old=p.get(chosen) or p.get(name)
            if not old:return True
            original=profile_value(old['type'],old.get('user_env'),old.get('community_env'),old.get('auth_key_env'),old.get('priv_key_env'),old.get('auth_protocol'),old.get('password_env'),old.get('known_hosts'))
            if name!=(chosen or name) or value!=original:return True
        return False
    except (MapperError,ValueError,TypeError,IndexError,KeyError):return True


def register(app):
    from dash import html, Input,Output,State,ctx,no_update
    
    # Real-time validation callbacks (Kod 10.1) — P0.2 range validation + P0.4 success feedback
    # Uwaga: walidacja IP/portu starego edytora inline (device-ip, device-port) została
    # usunięta razem z edytorem — zastąpiona modalem urządzenia (modal-device-ip itp.),
    # który ma własną walidację.

    @app.callback(
        Output('cidr-status', 'children'),
        Output('cidr', 'className'),
        Output('cidr-label', 'className'),
        Input('cidr', 'value'),
        prevent_initial_call=False
    )
    def validate_cidr_input_cb(value):
        status, msg = validate_cidr(value)
        input_class = 'dash-input-element'
        label_class = 'field-label'
        
        if status == 'invalid':
            input_class += ' input-error'
            label_class += ' label-required'  # Keep required styling
        elif status == 'valid':
            input_class += ' input-valid'
            label_class += ' label-valid'  # Add green styling for label
        
        return msg, input_class, label_class
    
    # Existing callbacks below
    @app.callback(Output('management-ranges','value'),Output('rate','value'),Output('ping-parallel','value'),Output('basic-timeout','value'),Input('ranges','value'),Input('limits','value'))
    def numeric_form(ranges,limits):
        try:
            r=loads(ranges,list);l=loads(limits,dict)
            if not all(isinstance(n,str) for n in r):raise MapperError('INVALID_CONFIG')
        except MapperError:return [no_update]*4
        return '\n'.join(r),l.get('rate',5),l.get('ping_parallel',4),l.get('basic_timeout',240)

    # Uwaga: sekcja 'local-section'/'managed-section' jest sterowana w panel.py
    # (show_local_section) — nie duplikować tu Output('local-section','style').
    #
    # Historyczny edytor inline urządzeń/profili (device-edit, profile-edit, device-ip, ...)
    # został zastąpiony modalami "Nowe urządzenie"/"Nowy profil" (modal-device-*, modal-profile-*
    # w layout.py). Poniższe id nie istnieją już w layoucie — rejestrowanie dla nich callbacków
    # powodowało błąd Dash "nonexistent object" blokujący całą reaktywność panelu.
    # Zachowane są wyłącznie czyste funkcje (device_rows, profile_rows, editors_dirty, EDITOR_IDS)
    # używane przez panel.py; EDITOR_IDS nie jest już przekazywane jako State do Dash.
