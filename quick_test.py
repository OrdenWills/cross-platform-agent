#!/usr/bin/env python3
"""
Quick test script to verify the cross-platform agent installation and basic functionality.
"""

import sys
import asyncio
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_imports():
    """Test that all core modules can be imported"""
    print("🔍 Testing module imports...")
    
    try:
        # Test core imports
        from src.core.base import UIAgent, ActionType, ExecutionResult, ActionStep
        from src.providers.gmail import GmailProvider
        from src.providers.outlook import OutlookProvider
        from src.core.browser import PlaywrightAutomator
        print("✅ All core modules imported successfully!")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False

def test_provider_initialization():
    """Test provider initialization and selectors"""
    print("\n🏗️  Testing provider initialization...")
    
    try:
        from src.providers.gmail import GmailProvider
        from src.providers.outlook import OutlookProvider
        
        gmail = GmailProvider()
        outlook = OutlookProvider()
        
        print(f"✅ Gmail provider: {gmail.provider_name} with {len(gmail.selectors)} selectors")
        print(f"✅ Outlook provider: {outlook.provider_name} with {len(outlook.selectors)} selectors")
        
        # Test fallback selectors
        gmail_fallbacks = gmail.get_fallback_selectors("compose")
        outlook_fallbacks = outlook.get_fallback_selectors("compose")
        
        print(f"✅ Gmail compose fallbacks: {len(gmail_fallbacks)}")
        print(f"✅ Outlook compose fallbacks: {len(outlook_fallbacks)}")
        
        return True
    except Exception as e:
        print(f"❌ Provider initialization failed: {e}")
        return False

async def test_action_generation():
    """Test action step generation"""
    print("\n📋 Testing action step generation...")
    
    try:
        from src.providers.gmail import GmailProvider
        from src.providers.outlook import OutlookProvider
        
        # Sample email data
        email_data = {
            "recipient": "test@example.com",
            "subject": "Test Email",
            "body": "This is a test email from the automation agent.",
            "cc": [],
            "bcc": [],
            "attachments": []
        }
        
        gmail = GmailProvider()
        outlook = OutlookProvider()
        
        # Generate action steps
        gmail_steps = await gmail.generate_action_steps(email_data)
        outlook_steps = await outlook.generate_action_steps(email_data)
        
        print(f"✅ Gmail: Generated {len(gmail_steps)} action steps")
        for i, step in enumerate(gmail_steps[:3], 1):
            print(f"   {i}. {step.description}")
        if len(gmail_steps) > 3:
            print(f"   ... and {len(gmail_steps) - 3} more steps")
        
        print(f"✅ Outlook: Generated {len(outlook_steps)} action steps")
        for i, step in enumerate(outlook_steps[:3], 1):
            print(f"   {i}. {step.description}")
        if len(outlook_steps) > 3:
            print(f"   ... and {len(outlook_steps) - 3} more steps")
        
        return True
    except Exception as e:
        print(f"❌ Action generation failed: {e}")
        return False

def test_browser_automation():
    """Test browser automation setup"""
    print("\n🌐 Testing browser automation setup...")
    
    try:
        from src.core.browser import PlaywrightAutomator
        
        automator = PlaywrightAutomator("chromium")
        print("✅ Playwright automator initialized successfully")
        
        # Test that we can create action steps
        from src.core.base import ActionStep
        test_step = ActionStep(
            action="navigate",
            selector="https://example.com",
            description="Test navigation step"
        )
        print("✅ Action steps can be created")
        
        return True
    except Exception as e:
        print(f"❌ Browser automation test failed: {e}")
        return False

def test_cli_availability():
    """Test that CLI is available"""
    print("\n🖥️  Testing CLI availability...")
    
    try:
        import subprocess
        result = subprocess.run([
            sys.executable, "agent.py", "--help"
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0 and "Cross-Platform Action Agent" in result.stdout:
            print("✅ CLI is working correctly")
            return True
        else:
            print(f"❌ CLI test failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ CLI test failed: {e}")
        return False

async def main():
    """Run all tests"""
    print("🧪 Cross-Platform Agent - Quick Test Suite")
    print("=" * 50)
    print("This script verifies that the agent is properly installed and configured.\n")
    
    tests = [
        ("Module Imports", test_imports),
        ("Provider Initialization", test_provider_initialization),
        ("Action Generation", test_action_generation),
        ("Browser Automation Setup", test_browser_automation),
        ("CLI Availability", test_cli_availability),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"Running: {test_name}")
        try:
            if asyncio.iscoroutinefunction(test_func):
                result = await test_func()
            else:
                result = test_func()
            
            if result:
                passed += 1
        except Exception as e:
            print(f"❌ Test '{test_name}' crashed: {e}")
    
    print(f"\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Your agent is ready for use.")
        print("\n📝 Next steps:")
        print("   1. Get a Gemini API key from https://aistudio.google.com/")
        print("   2. Add it to your .env file: GEMINI_API_KEY=your_key_here")
        print("   3. Try: python3 agent.py send-email \"test instruction\" -p gmail --dry-run")
        print("   4. See TESTING_GUIDE.md for comprehensive testing instructions")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please check the installation:")
        print("   • Make sure all dependencies are installed: pip3 install -r requirements.txt")
        print("   • Install playwright browsers: python3 -m playwright install chromium")
        print("   • Check that Python can import all modules")
        return 1

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
