"""Compare the offline panel with the approved HTML in the same Chromium viewport."""
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from unittest import TestCase

from playwright.sync_api import expect, sync_playwright
from werkzeug.serving import make_server

from mapper.app import create_app
from mapper.cli import project_create
from test_form_validation import Quiet


class Phase2LayoutTests(TestCase):
    def setUp(self):
        root = Path(self.enterContext(TemporaryDirectory()))
        project_create(root, 'Biuro_główne')
        app = create_app(root, offline=True)
        self.addCleanup(app.mapper_controller.close)
        server = make_server('127.0.0.1', 0, app.server, threaded=True, request_handler=Quiet)
        thread = Thread(target=server.serve_forever)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(thread.join, 5)
        self.addCleanup(server.shutdown)
        browser = self.enterContext(sync_playwright()).chromium.launch()
        self.addCleanup(browser.close)
        self.browser = browser
        panel = self.panel = browser.new_page()
        panel.goto(f'http://127.0.0.1:{server.server_port}')
        panel.locator('#project').click()
        panel.get_by_text('Biuro_główne', exact=False).last.click()
        expect(panel.locator('#header-project-status')).to_have_text('Projekt wybrany')

    def test_step3_validates_the_entered_ranges_in_each_mode(self):
        panel = self.panel
        field = panel.locator('#management-ranges')
        icon = panel.locator('#step3-num')
        for mode in ('Sieć tego komputera', 'Routery i switche', 'Sieć komputera oraz urządzenia'):
            with self.subTest(mode=mode):
                panel.locator('#open-source-mode-popup').click()
                panel.locator('#source-mode').click()
                panel.get_by_text(mode, exact=True).last.click()
                panel.locator('#source-mode-popup-close').click()
                field.fill('192.168.111.0/24')
                expect(icon).to_have_text('✓')
                expect(icon).to_have_css('border-top-color', 'rgb(74, 217, 145)')
                expect(panel.locator('#prog-3')).to_have_class('progress-segment done')
                field.fill('192.168.111.0/24\n192.168.112.0/33')
                expect(panel.locator('#step3-container')).to_have_class('step warn')
                field.fill('')
                expect(icon).to_have_text('3')
                expect(panel.locator('#step3-status')).to_have_class('step-status pending')

    def test_reference_geometry_and_default_labels(self):
        reference = Path(__file__).resolve().parents[2] / 'DESIGN_UI_PHASE2.html'
        design = self.browser.new_page()
        design.goto(reference.as_uri())
        panel = self.panel
        pairs = [('header', 'header'), ('main', 'main'), ('.settings', '.settings'),
                 ('.workspace', '.workspace'), ('.details', '.details'),
                 ('.filter-bar', '.filter-bar'), ('.graph-placeholder', '.map-frame'),
                 ('.export-bar', '.export-bar'), ('footer', '.shell > footer')]
        for width, height in [(1203, 730), (1366, 768), (2304, 1228)]:
            for page in [panel, design]:
                page.set_viewport_size({'width': width, 'height': height})
            for reference_selector, panel_selector in pairs:
                with self.subTest(width=width, element=panel_selector):
                    target = design.locator(reference_selector).bounding_box()
                    actual = panel.locator(panel_selector).bounding_box()
                    for dimension in target:
                        self.assertAlmostEqual(actual[dimension], target[dimension], delta=1)
            for field in ['snapshot', 'vlan', 'image-format', 'format']:
                with self.subTest(width=width, dropdown=field):
                    value = panel.locator(f'#{field} .dash-dropdown-value')
                    self.assertTrue(value.evaluate('e => e.scrollWidth <= e.clientWidth'))
            scan = panel.locator('#start').bounding_box()
            sidebar = panel.locator('.settings').bounding_box()
            self.assertGreaterEqual(scan['y'], sidebar['y'])
            self.assertLessEqual(scan['y'] + scan['height'], sidebar['y'] + sidebar['height'])
