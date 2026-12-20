#!/usr/bin/env python3
"""Test: full configuration flow — from project creation to discovery start."""
import time
import json
from playwright.sync_api import sync_playwright

def test_full_flow():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        
        # Enable console logging
        def handle_console(msg):
            print(f"[CONSOLE] {msg.type}: {msg.text}")
        page.on("console", handle_console)
        
        # Capture errors
        def handle_error(error):
            print(f"[ERROR] {error}")
        page.on("pageerror", handle_error)
        
        print("=" * 60)
        print("FULL FLOW TEST: Project creation → Configuration → Start")
        print("=" * 60)
        
        # 1. Load page
        print("\n1️⃣ Loading page...")
        page.goto('http://127.0.0.1:8050')
        page.wait_for_load_state('networkidle')
        time.sleep(3)
        
        # 2. Check if any projects exist
        print("\n2️⃣ Checking for existing projects...")
        project_select = page.query_selector('#project')
        if project_select:
            value = project_select.get_attribute('value')
            print(f"   Current project value: {value}")
        
        # 3. Try to fill form
        print("\n3️⃣ Checking form visibility...")
        
        # Check source-mode dropdown
        source_mode = page.query_selector('#source-mode')
        print(f"   #source-mode found: {source_mode is not None}")
        
        # Try to select "Local" mode
        if source_mode:
            print("   Clicking source-mode dropdown...")
            page.click('#source-mode')
            time.sleep(1)
            
            # Find and click "Sieć tego komputera" option
            try:
                page.click('text=Sieć tego komputera')
                time.sleep(2)
                print("   ✅ Selected 'Sieć tego komputera'")
            except Exception as e:
                print(f"   ❌ Failed to select option: {e}")
        
        # 4. Check local section visibility
        print("\n4️⃣ Checking local configuration section...")
        local_section = page.query_selector('#local-section')
        if local_section:
            is_visible = page.evaluate("el => window.getComputedStyle(el).display !== 'none'", local_section)
            print(f"   #local-section visible: {is_visible}")
        
        # 5. Try to fill CIDR field
        print("\n5️⃣ Filling CIDR field...")
        cidr_input = page.query_selector('#cidr')
        if cidr_input:
            print("   Entering CIDR: 192.0.2.0/24")
            page.fill('#cidr', '192.0.2.0/24')
            time.sleep(1)
            
            # Check CIDR status
            cidr_status = page.query_selector('#cidr-status')
            if cidr_status:
                status = cidr_status.text_content()
                print(f"   CIDR status: '{status}'")
            
            # Check CIDR label for green class
            cidr_label = page.query_selector('#cidr-label')
            if cidr_label:
                class_name = cidr_label.get_attribute('class')
                print(f"   CIDR label class: {class_name}")
                if 'label-valid' in class_name:
                    print("   ✅ Green label detected")
        else:
            print("   ❌ CIDR input not found")
        
        # 6. Try to fill interface field
        print("\n6️⃣ Filling interface field...")
        interface_input = page.query_selector('#interface')
        if interface_input:
            print("   Entering interface: eth0")
            page.fill('#interface', 'eth0')
            time.sleep(1)
            
            # Check interface label
            interface_label = page.query_selector('#interface-label')
            if interface_label:
                class_name = interface_label.get_attribute('class')
                print(f"   Interface label class: {class_name}")
        else:
            print("   ❌ Interface input not found")
        
        # 7. Take screenshot of form state
        print("\n7️⃣ Taking screenshot...")
        page.screenshot(path='/tmp/mapper_full_flow_form.png')
        print("   Screenshot saved: /tmp/mapper_full_flow_form.png")
        
        # 8. Try to click save/submit button
        print("\n8️⃣ Looking for save/submit button...")
        save_button = page.query_selector('button:has-text("Zapisz")')
        if not save_button:
            save_button = page.query_selector('button:has-text("Uruchom")')
        if not save_button:
            save_button = page.query_selector('button:has-text("Start")')
        
        if save_button:
            print("   Found save button, clicking...")
            page.click(save_button)
            time.sleep(3)
            
            # Check for error messages
            errors = page.query_selector_all('[role="alert"]')
            if errors:
                print(f"   Found {len(errors)} alert messages:")
                for err in errors:
                    print(f"     - {err.text_content()}")
            
            # Take screenshot after click
            page.screenshot(path='/tmp/mapper_full_flow_after_click.png')
            print("   Screenshot saved: /tmp/mapper_full_flow_after_click.png")
        else:
            print("   ❌ Save/submit button not found")
            # List all buttons
            buttons = page.query_selector_all('button')
            print(f"   Found {len(buttons)} buttons:")
            for btn in buttons[:10]:
                print(f"     - {btn.text_content()}")
        
        # 9. Check for console errors
        print("\n9️⃣ Browser console output captured above")
        
        browser.close()
        print("\n" + "=" * 60)
        print("TEST COMPLETE")
        print("=" * 60)

if __name__ == '__main__':
    test_full_flow()
