#!/usr/bin/env python3
"""Complete flow test: Create project → Fill config → Check validation → Save.
Waits for each action to complete before proceeding.
"""
import time
import json
from playwright.sync_api import sync_playwright

def test_complete_flow():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        
        print("=" * 70)
        print("COMPLETE FLOW TEST: Real-world configuration scenario")
        print("=" * 70)
        
        # 1. LOAD PAGE
        print("\n[1] Loading application...")
        page.goto('http://127.0.0.1:8050')
        page.wait_for_load_state('networkidle')
        time.sleep(4)
        print("✅ Page loaded")
        
        # 2. CREATE PROJECT
        print("\n[2] Creating new project...")
        page.click('text=Nowy projekt')
        time.sleep(2)
        
        # Find project name input and enter name
        new_name_input = page.query_selector('#new-name')
        if new_name_input:
            page.fill('#new-name', 'TestProject')
            page.click('button:has-text("Utwórz")')
            time.sleep(3)
            print("✅ Project created")
        
        # 3. SELECT LOCAL MODE
        print("\n[3] Selecting Local network mode...")
        page.click('#source-mode')
        time.sleep(1)
        try:
            page.click('text=Sieć tego komputera')
            time.sleep(2)
            print("✅ Local mode selected")
        except:
            print("❌ Failed to select local mode")
        
        # 4. CHECK LOCAL SECTION VISIBILITY
        print("\n[4] Checking local configuration section...")
        local_section = page.query_selector('#local-section')
        if local_section:
            is_visible = page.evaluate("el => window.getComputedStyle(el).display !== 'none'", local_section)
            if is_visible:
                print("✅ Local section is visible")
            else:
                print("❌ Local section is hidden")
        
        # 5. FILL CIDR FIELD
        print("\n[5] Testing CIDR validation...")
        cidr_input = page.query_selector('#cidr')
        if cidr_input:
            page.fill('#cidr', '192.0.2.0/24')
            # Wait longer for callback
            time.sleep(2)
            
            # Check status
            cidr_status = page.query_selector('#cidr-status')
            if cidr_status:
                status = cidr_status.text_content().strip()
                print(f"   CIDR status text: '{status}'")
            
            # Check label class
            cidr_label = page.query_selector('#cidr-label')
            if cidr_label:
                label_class = cidr_label.get_attribute('class') or ''
                print(f"   CIDR label class: '{label_class}'")
                if 'label-valid' in label_class:
                    print("   ✅ Green label detected!")
                else:
                    print("   ⚠️  Label not green (expected 'label-valid' class)")
            
            # Check input class
            page.evaluate("""
            () => {
                const input = document.querySelector('#cidr');
                console.log('CIDR input class:', input.className);
            }
            """)
        
        # 6. TEST INVALID CIDR
        print("\n[6] Testing invalid CIDR...")
        page.fill('#cidr', '999.999.999.999')
        time.sleep(2)
        
        cidr_status_invalid = page.query_selector('#cidr-status')
        if cidr_status_invalid:
            status_invalid = cidr_status_invalid.text_content().strip()
            print(f"   Invalid status: '{status_invalid}'")
        
        # 7. FILL INTERFACE
        print("\n[7] Filling interface field...")
        # Try using button first
        interfaces_btn = page.query_selector('button:has-text("Pokaż dostępne połączenia")')
        if interfaces_btn:
            page.click(interfaces_btn)
            time.sleep(3)
            
            # Check if any options appeared
            interface_info = page.query_selector('#interface-info')
            if interface_info:
                info_text = interface_info.text_content()
                print(f"   Interface info: '{info_text}'")
        
        # 8. TAKE SCREENSHOT
        print("\n[8] Taking screenshot of form state...")
        page.screenshot(path='/tmp/mapper_complete_flow_state.png')
        print("✅ Screenshot: /tmp/mapper_complete_flow_state.png")
        
        # 9. TRY TO SAVE
        print("\n[9] Attempting to save configuration...")
        save_btn = page.query_selector('#save')
        if save_btn:
            disabled = save_btn.get_attribute('disabled')
            print(f"   Save button disabled: {disabled}")
        
        browser.close()
        print("\n" + "=" * 70)
        print("TEST COMPLETE")
        print("=" * 70)

if __name__ == '__main__':
    test_complete_flow()
