"""Small local UI components, including keyboard-accessible contextual help."""
HELP = {
 'interface': 'Wybierz połączenie laptopa używane do badania sieci. Nazwa en0 sama nie rozstrzyga, czy to Wi-Fi czy Ethernet.',
 'cidr':'Adres sieci z maską, np. 192.0.2.0/24. W trybie lokalnym zakres musi należeć do sieci wybranego połączenia.',
 'devices':'Adresy zarządzania routerów i switchy, z których odczytamy dane. Nie jest to lista wszystkich hostów do pingowania.',
 'profiles':'Wybierz przygotowany dostęp tylko do odczytu. Formularz przechowuje nazwy zmiennych ENV, nigdy wartości haseł.',
 'profile-editor':'Utwórz lub edytuj profil dostępu tylko do odczytu. Wpisuj nazwy zmiennych ENV, nie wartości haseł.',
 'ranges':'Ogranicza urządzenia, do których wolno wysłać zapytania zarządzania. Nie uruchamia pingowania wszystkich hostów w tych podsieciach.',
 'recursive':'Odczytuje kolejne urządzenia wskazane przez LLDP, tylko w dozwolonym zakresie. Wymaga pasującego profilu dostępu.',
 'rate':'Maksymalna liczba nowych celów ICMP na sekundę. Większa wartość zwiększa obciążenie sieci.',
 'parallel':'Maksymalna liczba jednocześnie badanych celów ICMP. Nie określa liczby prób dla jednego adresu.',
 'timeout':'Budżet czasu podstawowego skanu w sekundach. Po jego upływie wynik może być częściowy.',
 'prepare':'Sprawdza konfigurację i pokazuje plan bez sondowania hostów ani odczytów SNMP/SSH. Podgląd jest ważny 120 sekund.',
 'start':'Uruchamia dokładnie sprawdzony plan. Najpierw wybierz projekt, zapisz edycję urządzeń/profili i przygotuj aktualny podgląd.',
 'repeat':'Kolejny start następuje po zakończeniu zadania i wybranym interwale. Wyłączenie powtarzania nie przerywa bieżącego zadania.',
 'vlan':'Filtruje VLAN ustalony z danych infrastruktury. Nie zmienia VLAN-u laptopa; sam adres IPv4 nie potwierdza numeru VLAN.',
 'image':'Obraz obejmuje widoczny kadr i aktualne filtry. Eksport JSON/CSV zawiera pełny wybrany wynik.',
 'context':'SNMP contextName musi odpowiadać agentowi. Potwierdzony wspólny kontekst/VRF wymaga dowodów; nie wybieraj go tylko dla scalenia grafu.',
 'port':'Port usługi, zwykle 161 dla SNMP i 22 dla SSH. To inny numer niż fizyczne gniazdo switcha.',
 'env':'Wpisz nazwę zmiennej, np. MAPPER_SNMP_USER. Jej wartość musi istnieć w środowisku procesu przed uruchomieniem aplikacji.',
}


def info(key, label):
    from dash import html
    return html.Span([
        html.Button('i', type='button', className='help-trigger', **{'aria-label':'Informacja: '+label, 'aria-describedby':'help-'+key}),
        html.Span(HELP.get(key, HELP['env']), id='help-'+key, role='tooltip', className='help-tip')], className='help')


def label(text, key=None, required=False, optional=False):
    from dash import html
    suffix = " [WYMAGANE]" if required else (" [OPT]" if optional else "")
    className = "field-label"
    if required:
        className += " label-required"
    title_text = "Pola [WYMAGANE] muszą być wypełnione przed wysłaniem." if required else None
    # Create element ID for targeting by callbacks (e.g., 'cidr-label') — only if key provided
    kwargs = {"className": className}
    if key:
        kwargs["id"] = f"{key}-label"
    return html.Div([html.Span(text + suffix, title=title_text), info(key, text) if key else None], **kwargs)


def help_inline(explanation, example=None):
    """Inline help text that's always visible for novice users."""
    from dash import html
    parts = [html.Span(explanation, className='help-inline')]
    if example:
        parts.append(html.Span(f" Przykład: {example}", className='help-example'))
    return html.P(parts, className='help-text-inline')


def button(text, ident, **kwargs):
    from dash import html
    return html.Button(text, id=ident, n_clicks=0, type='button', **kwargs)
