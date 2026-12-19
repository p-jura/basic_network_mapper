#!/usr/bin/env python3
"""Playwright test: verify P0 real-time validation callbacks."""
import time
from playwright.sync_api import sync_playwright

def test_cidr_validation_callback():
    """Test CIDR field real-time validation callback."""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        
        # Navigate to app
        page.goto('http://127.0.0.1:8050')
        page.wait_for_load_state('networkidle')
        time.sleep(2)  # React init buffer
        
        # Activate Local mode via source-mode dropdown (Dash dropdown, not HTML select)
        print("Activating Local mode...")
        page.click('#source-mode')  # Click to open dropdown
        time.sleep(1)
        page.click('[data-value="local"]')  # Click Local mode option
        time.sleep(2)  # Wait for local-section to show
        
        # Find CIDR input
        cidr_input = page.query_selector('#cidr')
        if not cidr_input:
            raise AssertionError("CIDR input element #cidr not found in layout")
        
        # Test 1: Invalid CIDR (999.999.999.999)
        print("TEST 1: Type invalid CIDR '999.999.999.999'...")
        page.fill('#cidr', '999.999.999.999')
        time.sleep(2)  # debounce timeout
        
        # Check className for input-error
        cidr_elem = page.query_selector('#cidr')
        class_attr = cidr_elem.get_attribute('class') or ''
        status_elem = page.query_selector('#cidr-status')
        status_text = status_elem.text_content() if status_elem else ''
        
        print(f"  className: {class_attr}")
        print(f"  status text: {status_text}")
        
        if 'input-error' not in class_attr:
            raise AssertionError(f"FAIL: Expected 'input-error' in className, got: {class_attr}")
        if '❌' not in status_text and 'nie jest' not in status_text.lower():
            raise AssertionError(f"FAIL: Expected error message in status, got: {status_text}")
        print("  ✅ PASS: Invalid CIDR shows error class and message")
        
        # Test 2: Valid CIDR (192.0.2.0/24)
        print("\nTEST 2: Type valid CIDR '192.0.2.0/24'...")
        page.fill('#cidr', '192.0.2.0/24')
        time.sleep(2)
        
        cidr_elem = page.query_selector('#cidr')
        class_attr = cidr_elem.get_attribute('class') or ''
        status_elem = page.query_selector('#cidr-status')
        status_text = status_elem.text_content() if status_elem else ''
        
        print(f"  className: {class_attr}")
        print(f"  status text: {status_text}")
        
        if 'input-valid' not in class_attr:
            raise AssertionError(f"FAIL: Expected 'input-valid' in className, got: {class_attr}")
        if '✅' not in status_text and 'poprawny' not in status_text.lower():
            raise AssertionError(f"FAIL: Expected success message in status, got: {status_text}")
        print("  ✅ PASS: Valid CIDR shows success class and message")
        
        browser.close()
        print("\n✅ ALL TESTS PASSED")

def test_device_ip_validation_callback():
    """Test device-ip field real-time validation callback."""
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        
        page.goto('http://127.0.0.1:8050')
        page.wait_for_load_state('networkidle')
        time.sleep(2)
        
        # Activate Managed mode
        print("Activating Managed mode...")
        page.click('#source-mode')
        time.sleep(1)
        page.click('[data-value="managed"]')
        time.sleep(2)
        
        # Test: Invalid IP
        print("TEST: Type invalid IP '192.0.2.300'...")
        page.fill('#device-ip', '192.0.2.300')
        time.sleep(1.5)
        
        ip_elem = page.query_selector('#device-ip')
        class_attr = ip_elem.get_attribute('class') or ''
        status_elem = page.query_selector('#device-ip-status')
        status_text = status_elem.text_content() if status_elem else ''
        
        print(f"  className: {class_attr}")
        print(f"  status text: {status_text}")
        
        if 'input-error' not in class_attr:
            raise AssertionError(f"FAIL: Expected 'input-error' in className, got: {class_attr}")
        print("  ✅ PASS: Invalid IP shows error")
        
        browser.close()

if __name__ == '__main__':
    test_cidr_validation_callback()
    test_device_ip_validation_callback()
