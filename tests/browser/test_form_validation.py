"""Run with `python -m unittest discover -s tests/browser -v` (Playwright + Chromium)."""
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from unittest import TestCase
from unittest.mock import patch

from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import WSGIRequestHandler, make_server

from mapper.app import create_app
from mapper.cli import project_create


class Quiet(WSGIRequestHandler):
    def log_request(self, *args, **kwargs):
        pass


class FormValidationTests(TestCase):
    @classmethod
    def setUpClass(cls):
        root = Path(cls.enterClassContext(TemporaryDirectory()))
        project_create(root, 'Projekt testowy')
        cls.enterClassContext(patch('mapper.discovery.system.interfaces', return_value=[
            {'interface': 'fixture0', 'ip': '192.0.2.1', 'netmask': '255.255.255.0', 'is_up': True},
        ]))
        app = create_app(root)
        cls.addClassCleanup(app.mapper_controller.close)
        server = make_server('127.0.0.1', 0, app.server, threaded=True, request_handler=Quiet)
        thread = Thread(target=server.serve_forever)
        thread.start()
        cls.addClassCleanup(server.server_close)
        cls.addClassCleanup(thread.join, 5)
        cls.addClassCleanup(server.shutdown)
        cls.url = f'http://127.0.0.1:{server.server_port}/'
        browser = cls.enterClassContext(sync_playwright()).chromium.launch()
        cls.addClassCleanup(browser.close)
        cls.browser = browser

    def setUp(self):
        page = self.browser.new_page()
        page.set_default_timeout(3000)
        self.addCleanup(page.close)
        page.route('**/*', lambda route: route.continue_() if route.request.url.startswith(self.url) else route.abort())
        self.page = page
        self.page_errors = []
        page.on('pageerror', lambda error: self.page_errors.append(str(error)))
        self.assertEqual(page.goto(self.url).status, 200)
        self.select('project', 'Projekt testowy')
        expect(page.locator('#save')).to_be_disabled()

    def tearDown(self):
        self.assertEqual(self.page_errors, [])

    def select(self, field, option):
        dropdown = self.page.locator(f'#{field}')
        dropdown.locator('input').click()
        self.page.get_by_text(option, exact=False).last.click()

    def field(self, field, value):
        self.page.locator(f'#{field}').fill(value)
        self.page.locator(f'#{field}').blur()
        return self.page.locator(f'#{field}-status')

    def assert_feedback(self, field, state):
        control = self.page.locator(f'#{field}')
        status = self.page.locator(f'#{field}-status')
        color = 'rgb(113, 216, 181)' if state == 'valid' else 'rgb(229, 237, 243)'
        if state == 'empty':
            expect(status).to_have_text('', timeout=1500)
        else:
            expect(status).to_contain_text('✅' if state == 'valid' else '❌', timeout=1500)
            expect(status).to_have_css('color', color if state == 'valid' else 'rgb(255, 143, 156)', timeout=1500)
        expect(control).to_have_css('color', color, timeout=1500)

    def test_green_text_and_success_message_for_valid_cidr(self):
        self.select('source-mode', 'Sieć tego komputera')
        self.field('cidr', '192.0.2.0/24')
        self.assert_feedback('cidr', 'valid')

    def test_non_numeric_and_fractional_ports_show_an_error(self):
        self.select('source-mode', 'Routery i switche')
        for value in ('161.5', 'abc', '0', '65536'):
            with self.subTest(value=value):
                status = self.field('device-port', value)
                expect(status).to_contain_text('liczbę całkowitą od 1 do 65535', timeout=1500)

    def test_noncanonical_cidr_is_not_marked_valid(self):
        self.select('source-mode', 'Sieć tego komputera')
        status = self.field('cidr', '192.0.2.5/24')
        expect(status).to_contain_text('192.0.2.0/24', timeout=1500)
        expect(status).to_contain_text('❌', timeout=1500)

    def test_feedback_for_all_27_combinations(self):
        self.select('source-mode', 'Sieć komputera oraz urządzenia')
        fields = {
            'cidr': ('', '192.0.2.0/24', '192.0.2.0/33'),
            'device-ip': ('', '192.0.2.10', '192.0.2.999'),
            'device-port': ('', '161', '65536'),
        }
        states = ('empty', 'valid', 'invalid')
        for indices in product(range(len(states)), repeat=len(fields)):
            with self.subTest(states=tuple(states[i] for i in indices)):
                for (field, values), index in zip(fields.items(), indices):
                    self.field(field, values[index])
                for field, index in zip(fields, indices):
                    self.assert_feedback(field, states[index])

    def test_check_names_only_missing_local_fields(self):
        self.select('source-mode', 'Sieć tego komputera')
        message = self.page.locator('#message strong')
        check = self.page.locator('#prepare')
        check.click(timeout=2000)
        expect(message).to_have_text('Wybierz połączenie sieciowe i wpisz zakres IPv4.', timeout=1500)
        self.field('cidr', '192.0.2.0/24')
        check.click(timeout=2000)
        expect(message).to_have_text('Wybierz połączenie sieciowe.', timeout=1500)
        self.page.locator('#interfaces').click()
        self.select('interface', 'Połączenie sieciowe · fixture0 · 192.0.2.1 / 255.255.255.0')
        self.field('cidr', '')
        check.click(timeout=2000)
        expect(message).to_have_text('Wpisz zakres IPv4.', timeout=1500)

    def test_prepare_keeps_project_and_mode_guards(self):
        expect(self.page.locator('#prepare')).to_be_disabled(timeout=1500)
        self.select('source-mode', 'Sieć tego komputera')
        self.field('cidr', '192.0.2.0/33')
        expect(self.page.locator('#prepare')).to_be_disabled(timeout=1500)
        self.select('source-mode', 'Routery i switche')
        expect(self.page.locator('#prepare')).to_be_enabled(timeout=1500)
        self.select('source-mode', 'Sieć komputera oraz urządzenia')
        expect(self.page.locator('#prepare')).to_be_disabled(timeout=1500)
