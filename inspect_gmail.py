#!/usr/bin/env python3
"""
Script to inspect Gmail compose dialog and find the correct selectors.
"""
import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.core.browser import PlaywrightAutomator

async def inspect_gmail_compose():
    """Inspect Gmail compose dialog to find correct selectors"""
    print("🔍 Inspecting Gmail Compose Dialog")
    print("=" * 40)
    
    automator = PlaywrightAutomator()
    
    try:
        # Step 1: Launch browser
        print("1. Launching browser...")
        await automator.launch_browser(headless=False)  # Visible browser
        
        # Step 2: Load cookies
        print("2. Loading Gmail cookies...")
        await automator.load_cookies("mail.google.com.cookies.json")
        
        # Step 3: Navigate to Gmail
        print("3. Navigating to Gmail...")
        await automator.page.goto("https://mail.google.com", wait_until="domcontentloaded", timeout=45000)
        
        # Step 4: Wait for page load
        await asyncio.sleep(3)
        
        # Step 5: Click compose button
        print("4. Clicking compose button...")
        await automator.page.click("div[gh='cm']")
        
        # Step 6: Wait for compose dialog
        await asyncio.sleep(3)
        
        # Step 7: Take screenshot
        print("5. Taking screenshot of compose dialog...")
        await automator.take_screenshot("gmail_compose_dialog.png")
        
        # Step 8: Find all input and textarea elements
        print("6. Finding all possible input fields...")
        
        # Get all input elements
        inputs = await automator.page.query_selector_all("input")
        textareas = await automator.page.query_selector_all("textarea")
        
        print(f"Found {len(inputs)} input elements and {len(textareas)} textarea elements")
        
        # Inspect each input
        print("\n📧 INPUT ELEMENTS:")
        for i, input_elem in enumerate(inputs):
            try:
                tag_name = await input_elem.evaluate("el => el.tagName")
                input_type = await input_elem.evaluate("el => el.type")
                name = await input_elem.evaluate("el => el.name")
                placeholder = await input_elem.evaluate("el => el.placeholder")
                aria_label = await input_elem.evaluate("el => el.getAttribute('aria-label')")
                css_selector = await input_elem.evaluate("""
                    el => {
                        let selector = el.tagName.toLowerCase();
                        if (el.id) selector += '#' + el.id;
                        if (el.className) selector += '.' + el.className.split(' ').join('.');
                        if (el.name) selector += '[name="' + el.name + '"]';
                        return selector;
                    }
                """)
                
                print(f"  {i+1}. Type: {input_type}, Name: {name}, Placeholder: {placeholder}")
                print(f"      Aria-label: {aria_label}")
                print(f"      Selector: {css_selector}")
                print()
            except:
                print(f"  {i+1}. Could not inspect input element")
        
        # Inspect each textarea
        print("\n📝 TEXTAREA ELEMENTS:")
        for i, textarea in enumerate(textareas):
            try:
                name = await textarea.evaluate("el => el.name")
                placeholder = await textarea.evaluate("el => el.placeholder")
                aria_label = await textarea.evaluate("el => el.getAttribute('aria-label')")
                css_selector = await textarea.evaluate("""
                    el => {
                        let selector = el.tagName.toLowerCase();
                        if (el.id) selector += '#' + el.id;
                        if (el.className) selector += '.' + el.className.split(' ').join('.');
                        if (el.name) selector += '[name="' + el.name + '"]';
                        return selector;
                    }
                """)
                
                print(f"  {i+1}. Name: {name}, Placeholder: {placeholder}")
                print(f"      Aria-label: {aria_label}")
                print(f"      Selector: {css_selector}")
                print()
            except:
                print(f"  {i+1}. Could not inspect textarea element")
        
        # Step 9: Try to find elements by common patterns
        print("🎯 TESTING COMMON SELECTORS:")
        
        common_selectors = [
            "[aria-label*='To']",
            "[placeholder*='Recipients']",
            "[data-hovercard-id*='to']",
            ".vR input",
            ".aoD input",
            ".wO input",
            "[name='to']",
            "[jsaction*='rcuq6b']",
            "[role='combobox']",
            ".vR .vO",
            "input[aria-autocomplete='list']"
        ]
        
        for selector in common_selectors:
            try:
                element = await automator.page.query_selector(selector)
                if element:
                    is_visible = await element.is_visible()
                    print(f"✅ FOUND: {selector} (visible: {is_visible})")
                else:
                    print(f"❌ Not found: {selector}")
            except Exception as e:
                print(f"❌ Error testing {selector}: {e}")
        
        print("\n⏸️  Pausing for 30 seconds so you can inspect the compose dialog manually...")
        print("   Look at the browser window and note the recipient field structure")
        await asyncio.sleep(30)
        
    except Exception as e:
        print(f"❌ Inspection failed: {e}")
    finally:
        print("7. Cleaning up...")
        await automator.close_browser()

async def main():
    await inspect_gmail_compose()
    print("\n✅ Inspection complete!")
    print("Check the screenshots and console output to find the correct selectors.")

if __name__ == "__main__":
    asyncio.run(main())
