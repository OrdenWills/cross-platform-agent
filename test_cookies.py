#!/usr/bin/env python3
"""
Test script to load Gmail and Outlook cookies and verify authentication works.
"""
import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.core.browser import PlaywrightAutomator

async def test_outlook_cookies():
    """Test Outlook cookie loading and authentication"""
    print("\n🧪 Testing Outlook Cookie Authentication")
    print("=" * 50)
    
    automator = PlaywrightAutomator()
    
    try:
        # Step 1: Launch browser
        print("1. Launching browser...")
        await automator.launch_browser(headless=False)  # Visible browser for debugging
        
        # Step 2: Load cookies
        print("2. Loading Outlook cookies...")
        cookie_success = await automator.load_cookies("outlook.live.com.cookies.json")
        
        if cookie_success:
            print("✅ Cookies loaded successfully")
        else:
            print("❌ Failed to load cookies")
            return False
        
        # Step 3: Navigate to Outlook
        print("3. Navigating to Outlook...")
        try:
            await automator.page.goto("https://outlook.live.com/mail", wait_until="domcontentloaded", timeout=45000)
            print("✅ Successfully navigated to Outlook")
        except Exception as e:
            print(f"❌ Navigation failed: {e}")
            return False
            
        # Step 4: Wait and check for authenticated state
        print("4. Checking for authenticated state...")
        try:
            # Wait for compose button
            compose_button = await automator.page.wait_for_selector("button[aria-label*='New message']", timeout=10000)
            if compose_button:
                print("✅ Found compose button - authenticated successfully")
            else:
                print("❌ Compose button not found - authentication may have failed")
                return False
        except Exception as e:
            print(f"❌ Authentication check failed: {e}")
            return False
            
        # Step 5: Take screenshot
        print("5. Taking screenshot...")
        await automator.take_screenshot("outlook_with_cookies_test")
        print("📸 Screenshot saved: screenshots/outlook_with_cookies_test.png")
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False
        
    finally:
        print("6. Cleaning up...")
        await automator.close_browser()

async def test_gmail_cookies():
    """Test Gmail cookie loading and authentication"""
    print("\n🧪 Testing Gmail Cookie Authentication")
    print("=" * 50)
    
    automator = PlaywrightAutomator()
    
    try:
        # Step 1: Launch browser
        print("1. Launching browser...")
        await automator.launch_browser(headless=False)  # Visible browser for debugging
        
        # Step 2: Load cookies
        print("2. Loading Gmail cookies...")
        cookie_success = await automator.load_cookies("mail.google.com.cookies.json")
        
        if cookie_success:
            print("✅ Cookies loaded successfully")
        else:
            print("❌ Failed to load cookies")
            return False
        
        # Step 3: Navigate to Gmail
        print("3. Navigating to Gmail...")
        try:
            await automator.page.goto("https://mail.google.com", wait_until="domcontentloaded", timeout=45000)
            print("✅ Successfully navigated to Gmail")
        except Exception as e:
            print(f"⚠️  Navigation timeout, trying alternative method: {e}")
            try:
                await automator.page.goto("https://accounts.google.com", wait_until="domcontentloaded", timeout=30000)
                await asyncio.sleep(2)
                await automator.page.goto("https://mail.google.com", wait_until="domcontentloaded", timeout=30000)
                print("✅ Successfully navigated via accounts.google.com")
            except Exception as e2:
                print(f"❌ Both navigation attempts failed: {e2}")
                raise
        
        # Step 4: Wait a bit for page to fully load
        print("4. Waiting for page to load...")
        await asyncio.sleep(5)
        
        # Step 5: Take screenshot
        print("5. Taking screenshot...")
        screenshot_path = await automator.take_screenshot("gmail_with_cookies_test.png")
        print(f"📸 Screenshot saved: {screenshot_path}")
        
        # Step 6: Check if we can find Gmail interface elements
        print("6. Checking for Gmail interface...")
        
        # Try to find compose button or other Gmail elements
        compose_selectors = [
            "div[gh='cm']",
            "[data-tooltip='Compose']", 
            "text=Compose",
            "[role='button'][aria-label*='Compose']"
        ]
        
        found_compose = False
        for selector in compose_selectors:
            try:
                element = await automator.page.query_selector(selector)
                if element:
                    print(f"✅ Found compose button with selector: {selector}")
                    found_compose = True
                    break
            except:
                continue
        
        if not found_compose:
            print("❌ Could not find compose button - may not be logged in")
            
            # Try to find login elements instead
            login_selectors = [
                "input[type='email']",
                "[data-identifier='identifierNext']",
                "text=Sign in"
            ]
            
            for selector in login_selectors:
                try:
                    element = await automator.page.query_selector(selector)
                    if element:
                        print(f"🔍 Found login element: {selector} - cookies may be expired")
                        break
                except:
                    continue
        
        # Step 7: Get page title for verification
        title = await automator.page.title()
        print(f"📄 Page title: {title}")
        
        if "Gmail" in title and found_compose:
            print("🎉 SUCCESS: Authenticated Gmail session detected!")
            return True
        else:
            print("⚠️  Authentication may not be working properly")
            return False
            
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False
    finally:
        print("7. Cleaning up...")
        await automator.close_browser()

async def main():
    gmail_success = await test_gmail_cookies()
    outlook_success = await test_outlook_cookies()
    
    print("\n=== Test Results ===")
    if gmail_success:
        print("✅ Gmail cookie authentication passed!")
    else:
        print("❌ Gmail cookie authentication failed!")
        
    if outlook_success:
        print("✅ Outlook cookie authentication passed!")
    else:
        print("❌ Outlook cookie authentication failed!")
    
    if gmail_success and outlook_success:
        print("\n🎉 All cookie tests passed! You can proceed with email automation.")
    else:
        print("\n⚠️  Some tests failed. Please check your cookie files.")
    
    return 0 if (gmail_success and outlook_success) else 1

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
