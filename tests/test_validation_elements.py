#!/usr/bin/env python3
"""Quick validation: check that validation elements exist in layout."""
import time
from playwright.sync_api import sync_playwright

def test_validation_elements_exist():
    """Verify that validation status elements are in the layout."""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        
        page.goto('http://127.0.0.1:8050')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        # Check 1: cidr-status element exists
        cidr_status = page.query_selector('#cidr-status')
        if cidr_status:
            print("✅ cidr-status element exists")
        else:
            print("❌ cidr-status element NOT found")
            return False
        
        # Check 2: device-ip-status element exists
        ip_status = page.query_selector('#device-ip-status')
        if ip_status:
            print("✅ device-ip-status element exists")
        else:
            print("❌ device-ip-status element NOT found")
            return False
        
        # Check 3: device-port-status element exists
        port_status = page.query_selector('#device-port-status')
        if port_status:
            print("✅ device-port-status element exists")
        else:
            print("❌ device-port-status element NOT found")
            return False
        
        # Check 4: source-mode dropdown exists
        source_mode = page.query_selector('#source-mode')
        if source_mode:
            print("✅ source-mode dropdown exists")
        else:
            print("❌ source-mode dropdown NOT found")
            return False
        
        # Check 5: Take screenshot
        page.screenshot(path='/tmp/mapper_ui_test.png')
        print("✅ Screenshot saved: /tmp/mapper_ui_test.png")
        
        browser.close()
        print("\n✅ All validation elements are present in layout")
        return True

if __name__ == '__main__':
    success = test_validation_elements_exist()
    exit(0 if success else 1)
