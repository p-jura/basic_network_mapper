#!/usr/bin/env python3
"""Simple test: Select local mode → Fill CIDR → Check validation."""
import time
from playwright.sync_api import sync_playwright

def test_simple_validation():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        
        print("=" * 70)
        print("SIMPLE VALIDATION TEST")
        print("=" * 70)
        
        print("\n[1] Loading page...")
        page.goto('http://127.0.0.1:8050')
        page.wait_for_load_state('networkidle')
        time.sleep(4)
        print("✅ Page loaded")
        
        print("\n[2] Selecting Local mode...")
        page.click('#source-mode')
        time.sleep(1)
        page.click('text=Sieć tego komputera')
        time.sleep(2)
        print("✅ Local mode selected")
        
        print("\n[3] TESTING VALID CIDR: 192.0.2.0/24")
        cidr_input = page.query_selector('#cidr')
        if not cidr_input:
            print("❌ CIDR input not found")
            browser.close()
            return
        
        page.fill('#cidr', '192.0.2.0/24')
        time.sleep(3)  # Wait longer for callback
        
        # Read status
        cidr_status = page.query_selector('#cidr-status')
        status_text = cidr_status.text_content() if cidr_status else ''
        
        # Read label class
        cidr_label = page.query_selector('#cidr-label')
        label_class = cidr_label.get_attribute('class') if cidr_label else ''
        
        # Read input class
        cidr_elem = page.query_selector('#cidr')
        input_class = cidr_elem.get_attribute('class') if cidr_elem else ''
        
        print(f"   Status: '{status_text}'")
        print(f"   Label class: '{label_class}'")
        print(f"   Input class: '{input_class}'")
        
        if 'label-valid' in label_class and 'input-valid' in input_class and '✅' in status_text:
            print("✅ VALIDATION WORKS!")
        else:
            print("⚠️  VALIDATION NOT WORKING")
        
        print("\n[4] TESTING INVALID CIDR: 999.999.999.999")
        page.fill('#cidr', '999.999.999.999')
        time.sleep(3)
        
        status_text_inv = cidr_status.text_content() if cidr_status else ''
        label_class_inv = cidr_label.get_attribute('class') if cidr_label else ''
        input_class_inv = cidr_elem.get_attribute('class') if cidr_elem else ''
        
        print(f"   Status: '{status_text_inv}'")
        print(f"   Label class: '{label_class_inv}'")
        print(f"   Input class: '{input_class_inv}'")
        
        if 'input-error' in input_class_inv and '❌' in status_text_inv:
            print("✅ ERROR VALIDATION WORKS!")
        else:
            print("⚠️  ERROR VALIDATION NOT WORKING")
        
        # Screenshot
        page.screenshot(path='/tmp/mapper_validation_test.png')
        print("\n📸 Screenshot: /tmp/mapper_validation_test.png")
        
        browser.close()
        print("\n" + "=" * 70)

if __name__ == '__main__':
    test_simple_validation()
