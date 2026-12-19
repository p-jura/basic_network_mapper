"""Dash widgets and callbacks; collection and graph building live in Controller."""
import json
from pathlib import Path

from ..config import validate_config
from ..errors import MapperError
from ..models import safe_json
from .controller import digest
from .data import projects, config_read, save_config, import_upload, read_view, export_private, forbidden
from .graph import project, vlans, details, STYLES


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
    from dash import Dash, dcc, html, Input, Output, State, ctx, no_update, ClientsideFunction
    import dash_cytoscape as cyto
    cyto.load_extra_layouts()  # Bundled SVG renderer; no CDN.
    app = Dash(__name__, assets_folder=str(assets), serve_locally=True, title='Mapper sieci', update_title=None)
    from .layout import create
    from .forms import register, active_config, mode_for, editors_dirty, EDITOR_IDS
    from .messages import problem, describe, ROLES, WARNINGS
    app.layout = create(control)
    register(app)

    def view(ref, pid):
        if not ref or ref.get('pid') != pid:
            raise MapperError('VIEW_REQUIRED')
        return control.view(ref['key'], pid)

    def form_config(pid, interface, cidr, seeds, profiles, ranges, limits, recursive, recursive_profile, mode, range_text, rate, parallel, timeout, editor_values):
        cfg = config_read(control.root, pid)
        if mode not in {'local','managed','combined'}:
            raise MapperError('UI_MODE_REQUIRED')
        if editors_dirty(mode,*editor_values,seeds,profiles):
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
                return [no_update] * 13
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

    @app.callback(Output('save', 'disabled'), Output('prepare', 'disabled'), Output('start', 'disabled'), Output('start-reason','children'),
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
        return pending or invalid, pending or invalid or control.offline, pending or invalid or control.offline or not approval or bool((approval or {}).get('missing')), reason

    @app.callback(Output('project', 'options'), Output('project', 'value'), Output('view-ref', 'data'),
                  Output('job-ref', 'data'), Output('approval', 'data'), Output('preview', 'children'),
                  Output('message', 'children'), Output('snapshot', 'options'), Output('status', 'children'), Output('snapshot', 'value'),
                  Input('create', 'n_clicks'), Input('demo', 'n_clicks'), Input('refresh-projects', 'n_clicks'),
                  Input('upload', 'contents'), Input('project', 'value'), Input('load', 'n_clicks'),
                  Input('save', 'n_clicks'), Input('prepare', 'n_clicks'), Input('start', 'n_clicks'),
                  Input('cancel', 'n_clicks'), Input('disarm', 'n_clicks'), Input('poll', 'n_intervals'),
                  Input('interface', 'value'), Input('cidr', 'value'), Input('seeds', 'value'),
                  Input('profiles', 'value'), Input('ranges', 'value'), Input('limits', 'value'),
                  Input('recursive', 'value'), Input('recursive-profile', 'value'),
                  Input('source-mode','value'), Input('management-ranges','value'), Input('rate','value'), Input('ping-parallel','value'), Input('basic-timeout','value'), Input('editors-pending','data'),
                  State('form-project', 'data'), State('new-name', 'value'), State('snapshot', 'value'), State('view-ref', 'data'),
                  State('job-ref', 'data'), State('approval', 'data'), State('repeat', 'value'), State('minutes', 'value'),
                  *[State(i,'value') for i in EDITOR_IDS], State('interface-facts','data'),
                  prevent_initial_call=True)
    def actions(_create, _demo, _refresh, upload, pid, _load, _save, _prepare, _start, _cancel, _disarm, _poll,
                interface, cidr, seeds, profiles, ranges, limits, recursive, recursive_profile,
                mode, range_text, rate, parallel, timeout, editing, loaded_project, name, cycle, ref, jobref, approval, repeat, minutes, *extra):
        editor_values, facts = extra[:-1], extra[-1]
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
            if trigger in {'create', 'demo', 'upload'}:
                control.invalidate()
                from ..cli import demo, project_create
                def local(_):
                    if trigger == 'upload':
                        return {'project': import_upload(control.root, upload, name or 'Import offline')}
                    result = demo(control.root) if trigger == 'demo' else project_create(control.root, name or 'Nowa sieć')
                    return {'project': result['project_id']}
                job_id = control.submit('Projekt / import offline', None, local)
            elif trigger == 'refresh-projects':
                output[0] = projects(control.root)
                return output
            elif trigger == 'load':
                job_id = control.load(pid, None if cycle == 'latest' else cycle)
            elif trigger in {'save', 'prepare'}:
                control.invalidate()
                cfg = form_config(pid, interface, cidr, seeds, profiles, ranges, limits, recursive, recursive_profile, mode, range_text, rate, parallel, timeout, editor_values)
                save_config(control.root, pid, cfg)
                output[4] = None
                if trigger == 'save':
                    output[6] = 'Zapisano konfigurację bez sekretów. Nowy start wymaga podglądu.'
                    return output
                job_id = control.prepare(pid)
            elif trigger == 'start':
                # Compare the form again; a forged/late callback cannot reuse an old preview.
                cfg = form_config(pid, interface, cidr, seeds, profiles, ranges, limits, recursive, recursive_profile, mode, range_text, rate, parallel, timeout, editor_values)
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

    @app.callback(Output('map', 'generateImage'), Input('png', 'n_clicks'), Input('svg', 'n_clicks'),
                  State('view-ref', 'data'), State('project', 'value'), prevent_initial_call=True)
    def image(_png, _svg, ref, pid):
        try:
            g = view(ref, pid)['graph']
            return {'type': ctx.triggered_id, 'action': 'download', 'filename': 'mapper-' + g['snapshot_id'][:8], 'options': {'full': False, 'bg': '#122130', 'scale': 2}}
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
    
    # Real-time validation callbacks dla P0 pól (UX fix P0)
    @app.callback(
        Output('device-ip-status', 'children'),
        Output('device-ip', 'className'),
        Input('device-ip', 'value'),
        prevent_initial_call=True
    )
    def validate_device_ip_live(value):
        """Real-time validation dla adresu IPv4 zarządzania."""
        from .forms import validate_ip
        status, msg = validate_ip(value)
        className = 'dash-input-element'
        if status == 'invalid':
            className += ' input-error'
        return msg, className

    @app.callback(
        Output('device-port-status', 'children'),
        Output('device-port', 'className'),
        Input('device-port', 'value'),
        prevent_initial_call=True
    )
    def validate_device_port_live(value):
        """Real-time validation dla portu usługi."""
        from .forms import validate_port
        status, msg = validate_port(value)
        className = 'dash-input-element'
        if status == 'invalid':
            className += ' input-error'
        return msg, className

    @app.callback(
        Output('cidr-status', 'children'),
        Output('cidr', 'className'),
        Input('cidr', 'value'),
        prevent_initial_call=True
    )
    def validate_cidr_live(value):
        """Real-time validation dla zakresu IPv4 (CIDR)."""
        from .forms import validate_cidr
        status, msg = validate_cidr(value)
        className = 'dash-input-element'
        if status == 'invalid':
            className += ' input-error'
        return msg, className
    
    return app
