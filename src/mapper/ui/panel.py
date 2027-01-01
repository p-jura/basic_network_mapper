"""Dash widgets and callbacks; collection and graph building live in Controller."""
import json
from pathlib import Path

from ..config import validate_config
from ..errors import MapperError
from ..models import safe_json
from .controller import digest
from .data import projects, config_read, save_config, import_upload, read_view, export_private, forbidden
from .graph import project, vlans, details, STYLES
from .forms import seed_value, profile_value, device_rows, profile_rows


def status_text(status):
    states = {'preparing': 'Przygotowanie', 'collecting': 'Odkrywanie', 'building': 'Budowanie mapy', 'cancelling': 'Anulowanie'}
    lines = []
    for job in status['jobs']:
        lines.append(f"{job['label']}: {states.get(job['state'], job['state'])} · {job['elapsed']} s")
        progress = job.get('progress', {})
        b = progress.get('basic')
        if b:
            lines.append(f"Cele {b['total']} · odpowiedź {b['reply']} · brak odpowiedzi {b['no_reply']} · błąd {b['error']} · pominięte {b['skipped']} · oczekujące {b['pending']}")
        if progress.get('devices_scheduled'):
            lines.append(f"Urządzenia {progress.get('devices_done', 0)}/{progress['devices_scheduled']} · tabele {progress.get('tables_done', 0)}")
    repeat = status['repeat']
    if repeat:
        left = repeat['seconds_until_next']
        lines.append('Odświeżanie włączone' + (f' · kolejny start za {left} s' if left is not None else ' · po zakończeniu zadania'))
    return '\n'.join(lines) or 'Brak aktywnego zadania. Odświeżanie wyłączone.'


def preview_text(plan, env):
    lines = []
    b = plan.get('basic')
    if b:
        lines += [f"Połączenie: {b['interface']}", f"Źródło IPv4: {b['source_ip']} / {b['netmask']}",
                  f"Brama według tras: {b.get('gateway') or 'nieustalona'}", f"Zakres: {b['cidr']} · celów: {b['targets']}",
                  f"Tempo: {b['rate']}/s · równocześnie: {b['parallel']} · budżet: {b['timeout']} s"]
    if plan['targets']:
        lines.append('Urządzenia: ' + ', '.join(t['ip']+' · port usługi '+str(t['port'])+' · profil '+t['profile_id'] for t in plan['targets']))
        lines.append('Dozwolone zakresy zarządzania: '+(', '.join(plan['allowed_ranges']) or 'brak'))
        limits = plan['limits']
        lines.append(f"Równoczesne odczyty: {limits['parallel']} (SSH {limits['ssh_parallel']}) · budżet cyklu {limits['cycle_timeout']} s")
    if plan['recursive']:
        lines.append(f"Sąsiedzi LLDP: do {plan['limits']['recursion_devices']} urządzeń / {plan['limits']['recursion_depth']} przejść")
    for name, present in env.items():
        lines.append(f"Wymagana zmienna ENV {name}: {'dostępna' if present else 'BRAK — przygotuj przed uruchomieniem aplikacji'}")
    lines.append('Podgląd nie wysłał sond ani zapytań SNMP/SSH. Start wykona wyłącznie ten plan.')
    return '\n'.join(lines)


def create_panel(control, assets):
    from dash import Dash, dcc, html, Input, Output, State, ctx, no_update, ClientsideFunction, ALL
    from dash.exceptions import PreventUpdate
    import dash_cytoscape as cyto
    cyto.load_extra_layouts()  # Bundled SVG renderer; no CDN.
    app = Dash(__name__, assets_folder=str(assets), serve_locally=True, title='Mapper sieci', update_title=None)
    from .layout import create
    from .forms import register, active_config, mode_for
    from .messages import problem, describe, ROLES, WARNINGS
    app.layout = create(control)
    register(app)

    def view(ref, pid):
        if not ref or ref.get('pid') != pid:
            raise MapperError('VIEW_REQUIRED')
        return control.view(ref['key'], pid)

    def form_config(pid, interface, cidr, seeds, profiles, ranges, limits, recursive, recursive_profile, mode, range_text, rate, parallel, timeout, device_modal_open, profile_modal_open):
        cfg = config_read(control.root, pid)
        if mode not in {'local','managed','combined'}:
            raise MapperError('UI_MODE_REQUIRED')
        # Nie ufaj samemu stanowi klienta (store 'editors-pending'): odtwórz go tutaj
        # z rzeczywistego stanu modali, żeby zapisu/startu nie dało się wymusić podczas
        # trwającej edycji urządzenia lub profilu, nawet jeśli klient zgłosi "czysto".
        if device_modal_open or profile_modal_open:
            raise MapperError('UI_EDITOR_PENDING')
        if mode != 'managed' and bool(interface) != bool(cidr and cidr.strip()):
            raise MapperError('BASIC_INTERFACE_AND_CIDR_REQUIRED')
        try:
            cfg.update(basic={'interface': interface, 'cidr': cidr} if interface and cidr else None,
                       seeds=json.loads(seeds or '[]'), profiles=json.loads(profiles or '{}'),
                       allowed_ranges=json.loads(ranges or '[]'), limits=json.loads(limits or '{}'),
                       recursive='yes' in (recursive or []))
        except (ValueError, TypeError):
            raise MapperError('INVALID_CONFIG') from None
        if cfg['recursive']:
            cfg['recursive_profile_id'] = recursive_profile
        else:
            cfg.pop('recursive_profile_id', None)
        cfg = active_config(cfg, mode, ranges=range_text, rate=rate, parallel=parallel, timeout=timeout)
        control._scope(cfg)
        return cfg

    @app.callback(Output('interface', 'value'), Output('cidr', 'value'), Output('seeds', 'value'),
                  Output('profiles', 'value'), Output('ranges', 'value'), Output('limits', 'value'),
                  Output('recursive', 'value'), Output('recursive-profile', 'value'),
                  Output('interface', 'options'), Output('interface-facts', 'data'),
                  Output('interface-info', 'children'), Output('form-project', 'data'), Output('source-mode','value'),
                  Input('project', 'value'), Input('interfaces', 'n_clicks'), State('interface', 'value'))
    def config_form(pid, _, selected):
        if ctx.triggered_id == 'interfaces':
            if control.offline:
                return [no_update] * 8 + [[], [], 'Tryb offline — interfejsy nie są dostępne. Wpisz nazwę ręcznie.', no_update, no_update]
            from ..discovery.system import interfaces as local_interfaces
            try:
                rows = [i for i in local_interfaces() if i['is_up']]
                options = [{'label': f"Połączenie sieciowe · {i['interface']} · {i['ip']} / {i['netmask']}", 'value': i['interface']} for i in rows]
                if selected and selected not in {i['value'] for i in options}:
                    options.append({'label': selected + ' · zapisany, obecnie niedostępny', 'value': selected})
                return [no_update] * 8 + [options, rows, 'Adres źródłowy i trasę potwierdzimy w podglądzie.', no_update, no_update]
            except Exception:
                return [no_update] * 10 + ['Nie udało się odczytać połączeń. Spróbuj ponownie.', no_update, no_update]
        empty = [None, '', '[]', '{}', '[]', '{}', [], '', [], [], '', None, None]
        if not pid:
            return empty
        try:
            cfg = config_read(control.root, pid)
            basic = cfg.get('basic') or {}
            selected = basic.get('interface')
            options = [{'label': selected + ' · zapisany; sprawdź podgląd', 'value': selected}] if selected else []
            dumps = lambda value: json.dumps(value, ensure_ascii=False, indent=2)
            return [selected, basic.get('cidr', ''), dumps(cfg.get('seeds', [])), dumps(cfg.get('profiles', {})), dumps(cfg.get('allowed_ranges', [])), dumps(cfg.get('limits', {})), ['yes'] if cfg.get('recursive') else [], cfg.get('recursive_profile_id'), options, [], 'Konfiguracja wczytana. Odczytaj aktualne połączenia przed lokalnym skanem.', pid, mode_for(cfg)]
        except (MapperError, OSError):
            return empty

    @app.callback(Output('managed-section', 'style'),
                  Output('managed-section-hint', 'style'),
                  Input('source-mode', 'value'))
    def show_managed_section(mode):
        """Pokaż sekcję urządzeń tylko jeśli source-mode = 'managed' lub 'combined' (FIX #2);
        gdy sekcja jest ukryta, pokaż zamiast niej wyjaśnienie, dlaczego jest pusta."""
        if mode in {'managed', 'combined'}:
            return {'display': 'block'}, {'display': 'none'}
        return {'display': 'none'}, {'display': 'block'}

    @app.callback(Output('interface', 'value'), Output('cidr', 'value'), Output('interface-info', 'children'),
                  Input('source-mode', 'value'),
                  State('interface', 'value'),
                  State('cidr', 'value'),
                  prevent_initial_call=False)
    def auto_detect_interface_cidr(mode, current_interface, current_cidr):
        """Auto-detect interface + CIDR na podstawie domyślnej trasy (FIX #3)"""
        # Trigger only for 'local' mode and jeśli interface/CIDR jest pusty
        if mode != 'local' or (current_interface and current_cidr):
            return no_update, no_update, no_update
        
        if control.offline:
            return no_update, no_update, 'Tryb offline — wpisz interfejs i CIDR ręcznie.'
        
        try:
            from ..discovery.auto_detect import get_default_interface_and_cidr
            interface, cidr = get_default_interface_and_cidr()
            
            if not interface or not cidr:
                return no_update, no_update, '⚠️ Nie udało się automatycznie odkryć interfejsu. Wpisz nazwę ręcznie.'
            
            # Return auto-detected values
            return interface, cidr, f'✅ Automatycznie: {interface} · {cidr}'
        
        except Exception as e:
            print(f"Auto-detect error: {e}")
            return no_update, no_update, f'❌ Błąd auto-detektu: {str(e)}'

    @app.callback(Output('save-success', 'children'),
                  Input('save', 'n_clicks'),
                  State('project', 'value'),
                  prevent_initial_call=True)
    def show_save_success(n_clicks, pid):
        """Pokaż komunikat sukcesu po zapisaniu konfiguracji (FIX #1)"""
        if not pid:
            return html.Div('❌ Brak projektu', className='error-message')
        return html.Div([
            html.Span('✅ ', style={'fontSize': '14px', 'marginRight': '6px'}),
            html.Span('Konfiguracja zapisana!')
        ], className='success-message')

    @app.callback(Output('save', 'disabled'), Output('prepare', 'disabled'), Output('start', 'disabled'), Output('start-reason','children'),
                  Output('save', 'title'), Output('prepare', 'title'), Output('start', 'title'),
                  Input('project', 'value'), Input('form-project', 'data'), Input('approval', 'data'), Input('source-mode','value'), Input('editors-pending','data'))
    def ready(pid, loaded, approval, mode, editing):
        pending = not pid or loaded != pid
        invalid = mode not in {'local','managed','combined'} or bool(editing)
        reason = ('Wybierz projekt i poczekaj na wczytanie ustawień.' if pending else
                  'Wybierz sposób odkrywania.' if mode not in {'local','managed','combined'} else
                  'Zapisz lub porzuć edycję urządzenia/profilu.' if editing else
                  'Tryb offline blokuje odczyty urządzeń.' if control.offline else
                  'Przygotuj brakujące ENV i uruchom aplikację z właściwym środowiskiem.' if (approval or {}).get('missing') else
                  'Najpierw sprawdź konfigurację. Podgląd pozwala na jeden start.' if not approval else
                  'Możesz rozpocząć dokładnie pokazany plan.')
        
        # Tooltips dla nieaktywnych przycisków (Faza 1)
        save_tooltip = ''
        prepare_tooltip = ''
        start_tooltip = ''
        
        if pending:
            save_tooltip = 'Wybierz projekt i poczekaj na wczytanie ustawień'
            prepare_tooltip = 'Wybierz projekt i poczekaj na wczytanie ustawień'
            start_tooltip = 'Wybierz projekt i poczekaj na wczytanie ustawień'
        elif editing:
            save_tooltip = 'Zapisz lub porzuć edycję urządzenia/profilu'
            prepare_tooltip = 'Zapisz lub porzuć edycję urządzenia/profilu'
            start_tooltip = 'Zapisz lub porzuć edycję urządzenia/profilu'
        elif mode not in {'local','managed','combined'}:
            save_tooltip = 'Wybierz sposób odkrywania: Sieć, Urządzenia lub Kombinacja'
            prepare_tooltip = 'Wybierz sposób odkrywania: Sieć, Urządzenia lub Kombinacja'
            start_tooltip = 'Wybierz sposób odkrywania: Sieć, Urządzenia lub Kombinacja'
        elif control.offline:
            save_tooltip = 'Tryb offline — tylko podgląd zapisanych rezultatów'
            prepare_tooltip = 'Tryb offline — użyj "Pokaż zapisany wynik" aby otworzyć istniejące skany'
            start_tooltip = 'Tryb offline — tylko podgląd zapisanych rezultatów'
        elif (approval or {}).get('missing'):
            start_tooltip = 'Przygotuj brakujące zmienne ENV przed uruchomieniem aplikacji'
        elif not approval:
            start_tooltip = 'Sprawdź konfigurację — bez skanowania (przycisk poniżej) aby wygenerować podgląd'
        
        return (pending or invalid, pending or invalid or control.offline, 
                pending or invalid or control.offline or not approval or bool((approval or {}).get('missing')), 
                reason, save_tooltip, prepare_tooltip, start_tooltip)

    @app.callback(Output('message', 'style'),
                  Input('cidr-status', 'children'), Input('management-ranges-status', 'children'))
    def highlight_message_on_error(cidr_err, ranges_err):
        """Podświetl komunikat główny gdy pojawią się błędy walidacji"""
        has_error = any(str(e).startswith('❌') if e else False for e in [cidr_err, ranges_err])
        return {'borderColor':'#ce967c', 'borderWidth':'2px', 'padding':'12px', 'background':'#3d1e1e'} if has_error else {}

    @app.callback(Output('project', 'options'), Output('project', 'value'), Output('view-ref', 'data'),
                  Output('job-ref', 'data'), Output('approval', 'data'), Output('preview', 'children'),
                  Output('message', 'children'), Output('snapshot', 'options'), Output('status', 'children'), Output('snapshot', 'value'),
                  Input('create', 'n_clicks'), Input('demo-link', 'n_clicks'), Input('refresh-projects', 'n_clicks'),
                  Input('upload', 'contents'), Input('project', 'value'), Input('load', 'n_clicks'),
                  Input('save', 'n_clicks'), Input('prepare', 'n_clicks'), Input('start', 'n_clicks'),
                  Input('cancel', 'n_clicks'), Input('disarm', 'n_clicks'), Input('poll', 'n_intervals'),
                  Input('interface', 'value'), Input('cidr', 'value'), Input('seeds', 'value'),
                  Input('profiles', 'value'), Input('ranges', 'value'), Input('limits', 'value'),
                  Input('recursive', 'value'), Input('recursive-profile', 'value'),
                  Input('source-mode','value'), Input('management-ranges','value'), Input('rate','value'), Input('ping-parallel','value'), Input('basic-timeout','value'), Input('editors-pending','data'),
                  State('form-project', 'data'), State('new-name', 'value'), State('snapshot', 'value'), State('view-ref', 'data'),
                  State('job-ref', 'data'), State('approval', 'data'), State('repeat', 'value'), State('minutes', 'value'),
                  State('interface-facts','data'), State('device-modal','is_open'), State('profile-modal','is_open'),
                  prevent_initial_call=True)
    def actions(_create, _demo, _refresh, upload, pid, _load, _save, _prepare, _start, _cancel, _disarm, _poll,
                interface, cidr, seeds, profiles, ranges, limits, recursive, recursive_profile,
                mode, range_text, rate, parallel, timeout, editing, loaded_project, name, cycle, ref, jobref, approval, repeat, minutes, facts,
                device_modal_open, profile_modal_open):
        output = [no_update] * 10
        trigger = ctx.triggered_id
        try:
            if trigger in {'save', 'prepare', 'start'} and (not pid or loaded_project != pid):
                raise MapperError('PROJECT_FORM_NOT_READY')
            output[8] = status_text(control.status())
            if trigger == 'poll':
                job = control.job((jobref or {}).get('id'))
                auto = control.job(control.status().get('last_collection'))
                if auto and ref and ref.get('pid') == pid and auto['project_id'] == pid and auto['serial'] > job.get('serial', -1) and cycle == 'latest' and auto['state'] in {'finished', 'failed', 'cancelled'}:
                    job = auto
                    jobref = {'id': auto['id'], 'handled': False}
                if job and job['state'] in {'finished', 'failed', 'cancelled'} and not (jobref or {}).get('handled'):
                    output[3] = {**jobref, 'handled': True}
                    if job.get('project_id') and job['project_id'] != pid:
                        return output
                    if job.get('error'):
                        output[6] = problem(job['error'],facts=facts,interface=interface,cidr=cidr)
                        return output
                    result = job.get('result') or {}
                    if result.get('project'):
                        output[0], output[1] = projects(control.root), result['project']
                        output[6] = 'Projekt gotowy. Wczytaj mapę, jeśli zawiera snapshot.'
                    if result.get('approval'):
                        output[4] = {'token': result['approval'], 'config': result['config']} if 'config' in result else {'token': result['approval']}
                        output[4]['missing'] = not all(result['credentials'].values())
                        output[5] = preview_text(result['plan'], result['credentials'])
                        output[6] = 'Sprawdź zakres. Podgląd jest ważny przez 120 s i służy do jednego startu.'
                    if result.get('view'):
                        new_view = control.view(result['view'], pid)
                        # A historical view stays pinned when a newer collection finishes.
                        if job['label'] != 'Odkrywanie i topologia' or cycle == 'latest':
                            output[2] = {'key': result['view'], 'pid': pid}
                        output[7] = [{'label': 'Najnowszy wynik', 'value': 'latest'}] + [
                            {'label': s['started_at'] + ' · ' + {'complete':'wykonano plan','partial':'częściowy'}.get(s['coverage_status'],'status nieustalony'), 'value': s['cycle_id']} for s in new_view['snapshots']]
                        output[6] = 'Zakończono zaplanowane odczyty — ' + {'complete': 'plan wykonany; kompletność wykrycia hostów nie jest gwarantowana', 'partial': 'wynik częściowy; sprawdź ograniczenia'}.get(result.get('coverage_status'), 'otwarto zapisany wynik')
                return output
            if trigger in {'interface', 'cidr', 'seeds', 'profiles', 'ranges', 'limits', 'recursive', 'recursive-profile', 'source-mode', 'management-ranges', 'rate', 'ping-parallel', 'basic-timeout', 'editors-pending'}:
                control.invalidate()
                output[4], output[5] = None, 'Szkic zmieniony. Sprawdź konfigurację; przy zapisie aktywne są wyłącznie źródła wybranego trybu.'
                return output
            if trigger == 'project':
                control.invalidate()
                output[2], output[3], output[4] = None, None, None
                output[7] = [{'label': 'Najnowszy wynik', 'value': 'latest'}]
                output[9] = 'latest'
                output[5] = 'Wybierz zakres lub otwórz zapisany snapshot.'
                return output
            if trigger in {'create', 'demo-link', 'upload'}:
                control.invalidate()
                from ..cli import demo, project_create
                def local(_):
                    if trigger == 'upload':
                        return {'project': import_upload(control.root, upload, name or 'Import offline')}
                    result = demo(control.root) if trigger == 'demo-link' else project_create(control.root, name or 'Nowa sieć')
                    return {'project': result['project_id']}
                job_id = control.submit('Projekt / import offline', None, local)
            elif trigger == 'refresh-projects':
                output[0] = projects(control.root)
                return output
            elif trigger == 'load':
                job_id = control.load(pid, None if cycle == 'latest' else cycle)
            elif trigger in {'save', 'prepare'}:
                control.invalidate()
                cfg = form_config(pid, interface, cidr, seeds, profiles, ranges, limits, recursive, recursive_profile, mode, range_text, rate, parallel, timeout, device_modal_open, profile_modal_open)
                save_config(control.root, pid, cfg)
                output[4] = None
                if trigger == 'save':
                    output[6] = 'Zapisano konfigurację bez sekretów. Nowy start wymaga podglądu.'
                    return output
                job_id = control.prepare(pid)
            elif trigger == 'start':
                # Compare the form again; a forged/late callback cannot reuse an old preview.
                cfg = form_config(pid, interface, cidr, seeds, profiles, ranges, limits, recursive, recursive_profile, mode, range_text, rate, parallel, timeout, device_modal_open, profile_modal_open)
                if digest(cfg) != digest(config_read(control.root, pid)):
                    control.invalidate()
                    raise MapperError('CONFIG_CHANGED_PREVIEW_REQUIRED')
                job_id = control.start(pid, (approval or {}).get('token'), repeat_minutes=minutes if 'yes' in (repeat or []) else None)
                output[4] = None
            elif trigger == 'cancel':
                control.cancel(); output[6] = 'Anulowanie: czekam na zakończenie ograniczonych operacji.'
                return output
            elif trigger == 'disarm':
                control.disarm(); output[6] = 'Przyszłe starty wyłączone. Aktywny cykl ma osobne anulowanie.'
                return output
            else:
                return output
            output[3] = {'id': job_id, 'handled': False}
            output[6] = 'Zadanie uruchomione.'
        except (MapperError, OSError, ValueError, TypeError) as exc:
            output[6] = problem(exc.code if isinstance(exc, MapperError) else 'LOCAL_OPERATION_FAILED',facts=facts,interface=interface,cidr=cidr)
        return output

    @app.callback(Output('map', 'elements'), Output('visible-count', 'children'), Output('snapshot-meta', 'children'),
                  Output('vlan', 'options'), Output('history', 'children'),
                  Input('view-ref', 'data'), Input('search', 'value'), Input('vlan', 'value'), Input('expand', 'value'), State('project', 'value'))
    def graph(ref, query, vlan, expand, pid):
        defaults = [{'label': 'Wszystkie VLAN-y', 'value': 'all'}, {'label': 'VLAN nieustalony', 'value': 'unknown'}]
        try:
            data = view(ref, pid); g = data['graph']
            elements, counts = project(g, query, vlan, 'yes' in (expand or []))
            stamp = next((s['started_at'] for s in data['snapshots'] if s['snapshot_id'] == g['snapshot_id']), '')
            origin = {'live':'odczyt sieci','synthetic':'przykład syntetyczny','imported':'importowany wynik'}.get(g['origin'],'zapisany wynik')
            meta = f"{stamp} · {g['snapshot_id'][:8]} · {origin}"
            count = f"Widoczne urządzenia: {counts['nodes']}/{counts['all_nodes']} · relacje: {counts['edges']}/{counts['all_edges']}"
            if not counts['nodes']:
                count += ' · Brak wyników — wyczyść wyszukiwanie lub wybierz wszystkie VLAN-y.'
            warning_items = [html.Li(WARNINGS.get(w['code'],'Ograniczenie danych — sprawdź szczegóły diagnostyczne.')) for w in g['warnings']]
            source_items = [html.Li([html.Strong(r['source'].upper()+' · '+r['table_name']+': '),html.Span(describe(r.get('reason'))[0] if r.get('reason') else 'Odczyt niepełny lub nieobsługiwany.')]) for r in data.get('collector_statuses',[]) if r['status'] not in {'ok','cache'}]
            history_view = html.Div([html.Ul(source_items) if source_items else None,html.Ul(warning_items) if warning_items else html.P('Brak dodatkowych ostrzeżeń.'), html.P(f"Zdarzenia historii: {len(data['history'])}"),html.Details([html.Summary('Szczegóły dowodów i historii'),html.Pre(json.dumps({'zdarzenia':data['history'],'ostrzeżenia':g['warnings']},ensure_ascii=False,indent=2))])])
            return elements, count, meta, defaults + [{'label': f'VLAN {v}', 'value': str(v)} for v in vlans(g)], history_view
        except (MapperError, ValueError):
            return [], 'Wczytaj mapę.', '', defaults, ''

    app.clientside_callback(ClientsideFunction(namespace='mapper',function_name='arrange'),
                           Output('map','layout'),Input('layout','n_clicks'),Input('map','elements'))

    @app.callback(Output('details', 'children'), Input('map', 'tapNodeData'), Input('map', 'tapEdgeData'),
                  Input('view-ref', 'data'), State('project', 'value'))
    def show_details(node, edge, ref, pid):
        try:
            selected = edge if ctx.triggered_id == 'map' and ctx.triggered[0]['prop_id'].endswith('tapEdgeData') else node
            data = details(view(ref, pid)['graph'], (selected or {}).get('id'))
            evidence = data.pop('Dowody i ograniczenia', None)
            rows = []
            for label, value in data.items():
                if label == 'Przypisania switch / port / VLAN' and isinstance(value, list):
                    confidence = {'high':'wysoka', 'medium':'średnia', 'low':'niska', 'unknown':'nieustalona'}
                    value = html.Ul([html.Li([html.Span(f"{a['Switch']} · {a['Port']} · VLAN {a['VLAN']}"),
                        html.Br(), html.Small(a['Typ'] + ' · pewność ' + confidence.get(a['Pewność'], a['Pewność']) +
                        (' · uplink' if 'UPLINK' in a['Uzasadnienie'] else ''))]) for a in sorted(value, key=lambda a: a['Typ'] != 'przypisanie')])
                elif label == 'Rola według dowodów':
                    value = ROLES.get(value,'Rola nieustalona')
                elif isinstance(value, bool):
                    value = 'Tak' if value else 'Nie — sprawdź świeżość dowodów'
                elif isinstance(value, list) and not any(isinstance(v, dict) for v in value):
                    value = ', '.join(str(v) for v in value) or 'nieustalone'
                elif isinstance(value, (dict, list)):
                    value = json.dumps(value, ensure_ascii=False)
                else:
                    value = str(value) if value is not None else 'nieustalone'
                rows += [html.Dt(label), html.Dd(value)]
            return html.Div([html.Dl(rows), html.Details([html.Summary('Surowe dowody i ograniczenia'), html.Pre(json.dumps(evidence, ensure_ascii=False, indent=2))])] if evidence else [html.Dl(rows)])
        except MapperError:
            return 'Wczytaj mapę i kliknij urządzenie lub połączenie.'

    @app.callback(Output('map', 'generateImage'), Input('export-image', 'n_clicks'),
                  State('image-format', 'value'), State('view-ref', 'data'), State('project', 'value'), prevent_initial_call=True)
    def image(_clicks, fmt, ref, pid):
        try:
            g = view(ref, pid)['graph']
            return {'type': fmt, 'action': 'download', 'filename': 'mapper-' + g['snapshot_id'][:8], 'options': {'full': False, 'bg': '#122130', 'scale': 2}}
        except MapperError:
            return no_update

    # Synchronous browser default avoids a delayed HTTP callback overwriting typed CIDR.
    # The controller still validates source, prefix and route on prepare and start.
    app.clientside_callback(ClientsideFunction(namespace='mapper',function_name='interfaceDefault'),
                  Output('cidr', 'value', allow_duplicate=True),
                  Output('interface-info', 'children', allow_duplicate=True),
                  Input('interface', 'value'), State('interface-facts', 'data'), State('cidr', 'value'), prevent_initial_call=True)

    @app.callback(Output('search', 'value'), Output('vlan', 'value'), Output('expand', 'value'),
                  Input('clear-filters', 'n_clicks'), prevent_initial_call=True)
    def clear_filters(_):
        return '', 'all', []

    @app.callback(Output('download', 'data'), Output('export-status', 'children'),
                  Input('export', 'n_clicks'), Input('download-data', 'n_clicks'), State('format', 'value'),
                  State('view-ref', 'data'), State('project', 'value'), prevent_initial_call=True)
    def exports(_private, _download, kind, ref, pid):
        try:
            g = view(ref, pid)['graph']
            path = export_private(control.root, pid, g, kind)
            if ctx.triggered_id == 'download-data':
                return dcc.send_file(str(path)), 'Zapisano prywatny oryginał; pobrana kopia ma uprawnienia przeglądarki.'
            return no_update, 'Prywatny eksport: ' + str(path)
        except (MapperError, OSError) as exc:
            return no_update, problem(exc.code if isinstance(exc, MapperError) else 'EXPORT_FAILED')
    
    # P0.3: Button disable on validation error
    @app.callback(
        Output('prepare', 'disabled', allow_duplicate=True),
        Input('source-mode', 'value'),
        Input('cidr-status', 'children'),
        prevent_initial_call='initial_duplicate'
    )
    def disable_prepare_on_error(mode, cidr_err):
        """Disable prepare button when validation errors present (P0.3)."""
        if mode == 'local':
            cidr_has_error = cidr_err and str(cidr_err).startswith('❌')
            return cidr_has_error
        return False
    

    # FIX #9: Project menu dropdown toggle
    @app.callback(Output('project-menu-dropdown', 'style'),
                  Input('project-menu-toggle', 'n_clicks'),
                  prevent_initial_call=True)
    def toggle_project_menu(n_clicks):
        """Toggle project menu dropdown visibility."""
        if n_clicks is None:
            return {'display': 'none'}
        return {'display': 'block'} if n_clicks % 2 == 1 else {'display': 'none'}
    
    # FIX #9: Demo button redirect
    @app.callback(Output('project', 'value'),
                  Input('demo-link', 'n_clicks'),
                  prevent_initial_call=True)
    def handle_demo_click(n_clicks):
        """Trigger demo project selection."""
        from dash import callback_context
        if callback_context.triggered:
            # Tutaj będzie logika do wyboru "Demo" projektu
            return 'demo'
        return None


    # FIX #16: Show local-section buttons (config modals trigger) + managed-section visibility
    @app.callback(Output('local-section', 'style'),
                  Input('source-mode', 'value'))
    def show_local_section(mode):
        """Buttony do modalów konfiguracji zawsze widoczne — możliwość przełączenia między modami."""
        return {'display': 'block'}

    # FIX #16: Modal controls for network config
    @app.callback(Output('network-config-modal', 'is_open'),
                  Input('open-network-config', 'n_clicks'),
                  Input('network-config-close', 'n_clicks'),
                  State('network-config-modal', 'is_open'),
                  prevent_initial_call=True)
    def toggle_network_config_modal(open_clicks, close_clicks, is_open):
        """Toggle network config modal."""
        from dash import callback_context
        if callback_context.triggered:
            return not is_open
        return is_open
    
    # FIX #16: Modal controls for limits config
    @app.callback(Output('limits-modal', 'is_open'),
                  Input('open-limits-config', 'n_clicks'),
                  Input('limits-close', 'n_clicks'),
                  State('limits-modal', 'is_open'),
                  prevent_initial_call=True)
    def toggle_limits_modal(open_clicks, close_clicks, is_open):
        """Toggle limits config modal."""
        from dash import callback_context
        if callback_context.triggered:
            return not is_open
        return is_open

    # Rail menu: otwieranie/zamykanie 3 popupów (Tryb odkrywania / Urządzenia i dostęp / Zaawansowane)
    @app.callback(Output('source-mode-popup', 'style'),
                  Output('devices-popup', 'style'),
                  Output('advanced-popup', 'style'),
                  Input('open-source-mode-popup', 'n_clicks'),
                  Input('open-devices-popup', 'n_clicks'),
                  Input('open-advanced-popup', 'n_clicks'),
                  Input('source-mode-popup-close', 'n_clicks'),
                  Input('devices-popup-close', 'n_clicks'),
                  Input('advanced-popup-close', 'n_clicks'),
                  prevent_initial_call=True)
    def toggle_rail_popups(*_clicks):
        """Pokazuje wybrany popup, zamyka pozostałe; zamknięcie chowa wszystkie."""
        hidden = {'display': 'none'}
        shown = {'display': 'block'}
        mapping = {
            'open-source-mode-popup': (shown, hidden, hidden),
            'open-devices-popup': (hidden, shown, hidden),
            'open-advanced-popup': (hidden, hidden, shown),
            'source-mode-popup-close': (hidden, hidden, hidden),
            'devices-popup-close': (hidden, hidden, hidden),
            'advanced-popup-close': (hidden, hidden, hidden),
        }
        return mapping.get(ctx.triggered_id, (hidden, hidden, hidden))

    # FIX #4: Device and Profile Modal Callbacks

    @app.callback(Output('editors-pending', 'data'),
                  Input('device-modal', 'is_open'), Input('profile-modal', 'is_open'))
    def track_editors_pending(device_open, profile_open):
        """Blokuj zapis/start, dopóki edytor urządzenia lub profilu jest otwarty
        (zapobiega utracie niezapisanej edycji przy "Sprawdź konfigurację"/"Start")."""
        return bool(device_open or profile_open)

    # Device Modal: Show on "+ Nowe urządzenie" — zawsze otwiera pusty formularz
    @app.callback(Output('device-modal', 'is_open', allow_duplicate=True),
                  Output('modal-device-ip', 'value', allow_duplicate=True),
                  Output('modal-device-profile', 'value', allow_duplicate=True),
                  Output('modal-device-port', 'value', allow_duplicate=True),
                  Output('modal-device-context', 'value', allow_duplicate=True),
                  Output('modal-device-context-status', 'value', allow_duplicate=True),
                  Output('editing-device-index', 'data', allow_duplicate=True),
                  Output('modal-device-save', 'children', allow_duplicate=True),
                  Input('new-device-button', 'n_clicks'),
                  prevent_initial_call=True)
    def open_new_device_modal(_):
        """Otwórz pusty formularz dodawania urządzenia (FIX #4)."""
        return True, '', None, 161, '', 'default', None, 'Dodaj urządzenie'

    # Device Modal: Hide on cancel
    @app.callback(Output('device-modal', 'is_open'),
                  Input('modal-device-cancel', 'n_clicks'),
                  prevent_initial_call=True)
    def close_device_modal(_):
        """Close device modal on cancel (FIX #4)."""
        return False

    # Device list: Edit existing row — prefill formularz i przełącz w tryb edycji
    @app.callback(Output('device-modal', 'is_open', allow_duplicate=True),
                  Output('modal-device-ip', 'value', allow_duplicate=True),
                  Output('modal-device-profile', 'value', allow_duplicate=True),
                  Output('modal-device-port', 'value', allow_duplicate=True),
                  Output('modal-device-context', 'value', allow_duplicate=True),
                  Output('modal-device-context-status', 'value', allow_duplicate=True),
                  Output('editing-device-index', 'data', allow_duplicate=True),
                  Output('modal-device-save', 'children', allow_duplicate=True),
                  Input({'type': 'device-edit', 'index': ALL}, 'n_clicks'),
                  State('seeds', 'value'),
                  prevent_initial_call=True)
    def edit_device(n_clicks_list, seeds_json):
        """Wczytaj istniejące urządzenie do edycji po kliknięciu 'Edytuj'."""
        if not ctx.triggered_id or not any(n_clicks_list):
            raise PreventUpdate
        index = ctx.triggered_id['index']
        try:
            rows = device_rows(seeds_json)
            row = rows[index]
        except (MapperError, IndexError, TypeError):
            raise PreventUpdate
        return (True, row.get('ip', ''), row.get('profile_id'), row.get('port', 161),
                row.get('context', ''), row.get('context_status', 'default'), index, 'Zapisz zmiany')

    # Device list: ask for delete confirmation
    @app.callback(Output('confirm-delete-device', 'displayed'),
                  Output('pending-delete-device-index', 'data'),
                  Input({'type': 'device-delete', 'index': ALL}, 'n_clicks'),
                  prevent_initial_call=True)
    def ask_delete_device(n_clicks_list):
        if not ctx.triggered_id or not any(n_clicks_list):
            raise PreventUpdate
        return True, ctx.triggered_id['index']

    # Device list: perform delete after confirmation
    @app.callback(Output('seeds', 'value', allow_duplicate=True),
                  Input('confirm-delete-device', 'submit_n_clicks'),
                  State('pending-delete-device-index', 'data'),
                  State('seeds', 'value'),
                  prevent_initial_call=True)
    def do_delete_device(_, index, seeds_json):
        try:
            rows = device_rows(seeds_json)
            if index is None or not 0 <= index < len(rows):
                raise PreventUpdate
            del rows[index]
            return json.dumps(rows, ensure_ascii=False, indent=2)
        except MapperError:
            raise PreventUpdate

    # Device/Profile list: render Edytuj/Usuń rows from current JSON źródła
    @app.callback(Output('device-list', 'children'),
                  Output('profile-list', 'children'),
                  Input('seeds', 'value'),
                  Input('profiles', 'value'))
    def render_entity_lists(seeds_json, profiles_json):
        from dash import html
        try:
            rows = device_rows(seeds_json)
        except MapperError:
            rows = []
        try:
            profiles_map = profile_rows(profiles_json)
        except MapperError:
            profiles_map = {}
        device_items = [html.Li([
            html.Span(f"{row.get('ip', '?')} · port {row.get('port', '?')} · profil {row.get('profile_id', '?')}"),
            html.Div([
                html.Button('Edytuj', id={'type': 'device-edit', 'index': i}, className='row-btn', n_clicks=0, type='button'),
                html.Button('Usuń', id={'type': 'device-delete', 'index': i}, className='row-btn row-btn-danger', n_clicks=0, type='button'),
            ], className='row-actions')
        ], className='row-item') for i, row in enumerate(rows)] or [html.Li('Brak urządzeń.', className='row-empty')]
        profile_items = [html.Li([
            html.Span(f"{name} · {entry.get('type', '?')}"),
            html.Div([
                html.Button('Edytuj', id={'type': 'profile-edit', 'name': name}, className='row-btn', n_clicks=0, type='button'),
                html.Button('Usuń', id={'type': 'profile-delete', 'name': name}, className='row-btn row-btn-danger', n_clicks=0, type='button'),
            ], className='row-actions')
        ], className='row-item') for name, entry in profiles_map.items()] or [html.Li('Brak profili.', className='row-empty')]
        return device_items, profile_items

    # Device Modal: Save device (dodaj lub zapisz zmiany w edytowanym wierszu)
    @app.callback(Output('device-modal', 'is_open'),
                  Output('modal-device-status', 'children'),
                  Output('seeds', 'value'),
                  Output('editing-device-index', 'data', allow_duplicate=True),
                  Output('modal-device-save', 'children', allow_duplicate=True),
                  Input('modal-device-save', 'n_clicks'),
                  State('modal-device-ip', 'value'),
                  State('modal-device-profile', 'value'),
                  State('modal-device-port', 'value'),
                  State('modal-device-context', 'value'),
                  State('modal-device-context-status', 'value'),
                  State('seeds', 'value'),
                  State('profiles', 'value'),
                  State('editing-device-index', 'data'),
                  prevent_initial_call=True)
    def save_device(n_clicks, ip, profile, port, context, context_status, seeds_json, profiles_json, editing_index):
        """Zapisz urządzenie do seeds (dodanie lub edycja) — FIX #4, klucze zgodne z config.py."""
        from dash import html
        try:
            port_value = int(port) if port not in (None, '') else 161
        except (TypeError, ValueError):
            port_value = -1
        try:
            rows = device_rows(seeds_json)
            profiles_map = profile_rows(profiles_json)
            row = seed_value(ip, profile, port_value, context, context_status or 'default', profiles_map)
            if editing_index is not None and 0 <= editing_index < len(rows):
                rows[editing_index] = row
            else:
                rows.append(row)
            status_msg = html.Div(f'✅ Urządzenie {row["ip"]} zapisane', className='success-message')
            return False, status_msg, json.dumps(rows, ensure_ascii=False, indent=2), None, 'Dodaj urządzenie'
        except MapperError as exc:
            return True, problem(exc.code), seeds_json, no_update, no_update

    # Profile Modal: Show on "+ Nowy profil" — zawsze otwiera pusty formularz
    @app.callback(Output('profile-modal', 'is_open', allow_duplicate=True),
                  Output('modal-profile-id', 'value', allow_duplicate=True),
                  Output('modal-profile-type', 'value', allow_duplicate=True),
                  Output('modal-profile-user-env', 'value', allow_duplicate=True),
                  Output('modal-profile-auth-env', 'value', allow_duplicate=True),
                  Output('modal-profile-priv-env', 'value', allow_duplicate=True),
                  Output('modal-profile-auth-protocol', 'value', allow_duplicate=True),
                  Output('modal-profile-community-env', 'value', allow_duplicate=True),
                  Output('modal-profile-password-env', 'value', allow_duplicate=True),
                  Output('modal-profile-known-hosts', 'value', allow_duplicate=True),
                  Output('editing-profile-name', 'data', allow_duplicate=True),
                  Output('modal-profile-save', 'children', allow_duplicate=True),
                  Input('new-profile-button', 'n_clicks'),
                  prevent_initial_call=True)
    def open_new_profile_modal(_):
        """Otwórz pusty formularz dodawania profilu (FIX #4)."""
        return True, '', 'snmp3', '', '', '', 'sha256', '', '', '', None, 'Zapisz profil'

    # Profile Modal: Hide on cancel
    @app.callback(Output('profile-modal', 'is_open'),
                  Input('modal-profile-cancel', 'n_clicks'),
                  prevent_initial_call=True)
    def close_profile_modal(_):
        """Close profile modal on cancel (FIX #4)."""
        return False

    # Profile Modal: Show/hide conditional fields based on protocol
    @app.callback(Output('modal-profile-v3-fields', 'style'),
                  Output('modal-profile-v2-fields', 'style'),
                  Output('modal-profile-ssh-fields', 'style'),
                  Input('modal-profile-type', 'value'))
    def show_profile_fields(protocol):
        """Show/hide profile fields based on selected protocol (FIX #4)."""
        v3 = {'display': 'block'} if protocol == 'snmp3' else {'display': 'none'}
        v2 = {'display': 'block'} if protocol == 'snmp2' else {'display': 'none'}
        ssh = {'display': 'block'} if protocol == 'ssh' else {'display': 'none'}
        return v3, v2, ssh

    # Profile list: Edit existing profile — prefill formularz i przełącz w tryb edycji
    @app.callback(Output('profile-modal', 'is_open', allow_duplicate=True),
                  Output('modal-profile-id', 'value', allow_duplicate=True),
                  Output('modal-profile-type', 'value', allow_duplicate=True),
                  Output('modal-profile-user-env', 'value', allow_duplicate=True),
                  Output('modal-profile-auth-env', 'value', allow_duplicate=True),
                  Output('modal-profile-priv-env', 'value', allow_duplicate=True),
                  Output('modal-profile-auth-protocol', 'value', allow_duplicate=True),
                  Output('modal-profile-community-env', 'value', allow_duplicate=True),
                  Output('modal-profile-password-env', 'value', allow_duplicate=True),
                  Output('modal-profile-known-hosts', 'value', allow_duplicate=True),
                  Output('editing-profile-name', 'data', allow_duplicate=True),
                  Output('modal-profile-save', 'children', allow_duplicate=True),
                  Input({'type': 'profile-edit', 'name': ALL}, 'n_clicks'),
                  State('profiles', 'value'),
                  prevent_initial_call=True)
    def edit_profile(n_clicks_list, profiles_json):
        """Wczytaj istniejący profil do edycji po kliknięciu 'Edytuj'."""
        if not ctx.triggered_id or not any(n_clicks_list):
            raise PreventUpdate
        name = ctx.triggered_id['name']
        try:
            profiles_map = profile_rows(profiles_json)
            entry = profiles_map[name]
        except (MapperError, KeyError):
            raise PreventUpdate
        return (True, name, entry.get('type'), entry.get('user_env', ''), entry.get('auth_key_env', ''),
                entry.get('priv_key_env', ''), entry.get('auth_protocol', 'sha256'),
                entry.get('community_env', ''), entry.get('password_env', ''), entry.get('known_hosts', ''),
                name, 'Zapisz zmiany')

    # Profile list: ask for delete confirmation
    @app.callback(Output('confirm-delete-profile', 'displayed'),
                  Output('pending-delete-profile-name', 'data'),
                  Input({'type': 'profile-delete', 'name': ALL}, 'n_clicks'),
                  prevent_initial_call=True)
    def ask_delete_profile(n_clicks_list):
        if not ctx.triggered_id or not any(n_clicks_list):
            raise PreventUpdate
        return True, ctx.triggered_id['name']

    # Profile list: perform delete after confirmation
    @app.callback(Output('profiles', 'value', allow_duplicate=True),
                  Input('confirm-delete-profile', 'submit_n_clicks'),
                  State('pending-delete-profile-name', 'data'),
                  State('profiles', 'value'),
                  prevent_initial_call=True)
    def do_delete_profile(_, name, profiles_json):
        try:
            profiles_map = profile_rows(profiles_json)
            if name is None or name not in profiles_map:
                raise PreventUpdate
            del profiles_map[name]
            return json.dumps(profiles_map, ensure_ascii=False, indent=2)
        except MapperError:
            raise PreventUpdate

    # Profile Modal: Save profile (dodaj lub zapisz zmiany; obsługuje zmianę nazwy)
    @app.callback(Output('profile-modal', 'is_open'),
                  Output('modal-profile-status', 'children'),
                  Output('profiles', 'value'),
                  Output('editing-profile-name', 'data', allow_duplicate=True),
                  Output('modal-profile-save', 'children', allow_duplicate=True),
                  Input('modal-profile-save', 'n_clicks'),
                  State('modal-profile-id', 'value'),
                  State('modal-profile-type', 'value'),
                  State('modal-profile-user-env', 'value'),
                  State('modal-profile-auth-env', 'value'),
                  State('modal-profile-priv-env', 'value'),
                  State('modal-profile-auth-protocol', 'value'),
                  State('modal-profile-community-env', 'value'),
                  State('modal-profile-password-env', 'value'),
                  State('modal-profile-known-hosts', 'value'),
                  State('profiles', 'value'),
                  State('editing-profile-name', 'data'),
                  prevent_initial_call=True)
    def save_profile(n_clicks, name, protocol, user, auth, priv, auth_proto, community, password, known_hosts, profiles_json, editing_name):
        """Zapisz profil dostępu — klucze zgodne z config.PROFILE_FIELDS (FIX #4)."""
        from dash import html
        name = (name or '').strip()
        if not name:
            return True, html.Div('❌ Uzupełnij nazwę profilu', className='error-message'), profiles_json, no_update, no_update
        try:
            profiles_map = profile_rows(profiles_json)
            entry = profile_value(protocol, user, community, auth, priv, auth_proto, password, known_hosts)
            if editing_name and editing_name != name:
                profiles_map.pop(editing_name, None)
            profiles_map[name] = entry
            status_msg = html.Div(f'✅ Profil "{name}" zapisany', className='success-message')
            return False, status_msg, json.dumps(profiles_map, ensure_ascii=False, indent=2), None, 'Zapisz profil'
        except MapperError as exc:
            return True, problem(exc.code), profiles_json, no_update, no_update

        # FIX #8: Header info feedback (compact, responsive to state)
    @app.callback(Output('header-info', 'children'),
                  Input('form-project', 'data'),
                  State('project', 'value'),
                  State('source-mode', 'value'))
    def update_header_info(form_data, project, mode):
        """Show current project + mode in compact header."""
        if not project:
            return ""
        try:
            cfg = config_read(control.root, project)
            name = str(cfg.get('name') or project)
        except (MapperError, OSError):
            name = project
        mode_label = {'local': 'Sieć lokalna', 'managed': 'Urządzenia', 'combined': 'Wszystko'}.get(mode, 'tryb nie wybrany')
        return f"Projekt: {name} · {mode_label}"

    # FIX #1-2: Show spinner during scanning (Phase 1)
    # Cancel/disarm widoczne tylko gdy relevantne: cancel gdy jest aktywne zadanie,
    # disarm gdy ustawione jest powtarzanie (zasada: nie chowac sciezki awaryjnej gdy jest potrzebna).
    @app.callback(Output('spinner-container', 'style'),
                  Output('spinner-progress', 'children'),
                  Output('status', 'style'),
                  Output('cancel', 'style'),
                  Output('disarm', 'style'),
                  Input('job-ref', 'data'),
                  Input('poll', 'n_intervals'),
                  prevent_initial_call=True)
    def show_spinner_during_collection(job_ref, _):
        """Display spinner + cancel during scanning; disarm only when repeat is armed."""
        hide, show = {'display': 'none'}, {'display': 'inline-block'}
        try:
            st = control.status()
            running = bool(st.get('jobs'))
            cancel_style = show if running else hide
            disarm_style = show if st.get('repeat') else hide
            if running:
                return {'display': 'block'}, 'Skanowanie w toku...', hide, cancel_style, disarm_style
            return hide, '', {'display': 'block'}, cancel_style, disarm_style
        except Exception:
            return hide, '', {'display': 'block'}, hide, hide

    # ── UI Phase 2: Stepper + progress + empty state callbacks ──

    @app.callback(
        Output('step1-num', 'className'),
        Output('step1-status', 'children'),
        Output('step1-status', 'className'),
        Output('step1-container', 'className'),
        Output('step2-num', 'className'),
        Output('step2-status', 'children'),
        Output('step2-status', 'className'),
        Output('step2-container', 'className'),
        Output('step3-num', 'className'),
        Output('step3-status', 'children'),
        Output('step3-status', 'className'),
        Output('step3-container', 'className'),
        Output('step4-num', 'className'),
        Output('step4-container', 'className'),
        Output('step-devices', 'className'),
        Output('prog-1', 'className'),
        Output('prog-2', 'className'),
        Output('prog-3', 'className'),
        Output('prog-4', 'className'),
        Output('start-reason', 'children', allow_duplicate=True),
        Input('source-mode', 'value'),
        Input('interface', 'value'),
        Input('cidr', 'value'),
        Input('management-ranges', 'value'),
        Input('preview', 'children'),
        Input('form-project', 'data'),
        prevent_initial_call=True
    )
    def update_stepper(mode, interface, cidr, ranges_text, preview, form_project):
        """Update stepper step classes, progress segments and disabled-reason."""
        s1_done = mode in {'local', 'managed', 'combined'}
        s2_done = bool(interface and cidr and cidr.strip()) if mode in {'local', 'combined'} else (mode == 'managed')
        devices_enabled = mode in {'managed', 'combined'}
        s3_done = bool(ranges_text and ranges_text.strip())
        placeholder = 'Wybierz projekt i sposób odkrywania'
        s4_done = bool(preview and isinstance(preview, str) and placeholder not in preview and 'Szkic zmieniony' not in preview)

        def step_cls(done, active=False):
            return 'step done' if done else ('step active' if active else 'step')

        def prog_cls(done, active=False):
            return 'progress-segment done' if done else ('progress-segment active' if active else 'progress-segment')

        s1_active = not s1_done
        s2_active = s1_done and not s2_done
        s3_active = s1_done and s2_done and not s3_done
        s4_active = s1_done and s2_done and s3_done and not s4_done

        s1_text = ('✓ Tryb wybrany', 'step-status ok') if s1_done else ('Wybierz tryb odkrywania', 'step-status pending')
        s2_text = ('✓ Sieć skonfigurowana', 'step-status ok') if s2_done else ('Interfejs, zakres IPv4, limity', 'step-status pending')
        s3_text = ('✓ Zakresy ustawione', 'step-status ok') if s3_done else ('Zakresy IPv4 w notacji CIDR', 'step-status pending')

        if not form_project:
            reason = 'Wybierz projekt'
        elif not s1_done:
            reason = 'Wybierz tryb odkrywania w kroku 1'
        elif not s2_done:
            reason = 'Interfejs, zakres IPv4, limity — krok 2'
        elif not s3_done:
            reason = 'Zakresy IPv4 w notacji CIDR — krok 3'
        elif not s4_done:
            reason = 'Sprawdź konfigurację w kroku 4'
        else:
            reason = ''

        return (
            'step-num', s1_text[0], s1_text[1], step_cls(s1_done, s1_active),
            'step-num', s2_text[0], s2_text[1], step_cls(s2_done, s2_active),
            'step-num', s3_text[0], s3_text[1], step_cls(s3_done, s3_active),
            'step-num', step_cls(s4_done, s4_active),
            'step' if devices_enabled else 'step disabled-step',
            prog_cls(s1_done, s1_active),
            prog_cls(s2_done, s2_active),
            prog_cls(s3_done, s3_active),
            prog_cls(s4_done, s4_active),
            reason,
        )

    @app.callback(
        Output('map-empty-state', 'style'),
        Input('map', 'elements')
    )
    def toggle_map_empty_state(elements):
        """Show empty state when map has no elements."""
        if not elements:
            return {'display': 'flex'}
        return {'display': 'none'}

    return app
