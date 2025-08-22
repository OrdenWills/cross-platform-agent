#!/usr/bin/env python3
"""
Basic test script for the cross-platform agent without external dependencies.
"""
import sys
import asyncio
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Test imports
def test_imports():
    """Test that all modules can be imported"""
    print("🔍 Testing module imports...")
    
    try:
        from src.core.base import UIAgent, ActionType, ExecutionResult
        print("✅ Core base classes imported successfully")
    except Exception as e:
        print(f"❌ Failed to import base classes: {e}")
        return False
    
    try:
        from src.providers.gmail import GmailProvider
        from src.providers.outlook import OutlookProvider
        print("✅ Provider classes imported successfully")
    except Exception as e:
        print(f"❌ Failed to import provider classes: {e}")
        return False
    
    return True

def test_provider_initialization():
    """Test provider initialization"""
    print("\n🏗️  Testing provider initialization...")
    
    try:
        from src.providers.gmail import GmailProvider
        from src.providers.outlook import OutlookProvider
        
        gmail = GmailProvider()
        outlook = OutlookProvider()
        
        print(f"✅ Gmail provider initialized: {gmail.provider_name}")
        print(f"✅ Outlook provider initialized: {outlook.provider_name}")
        
        # Test selectors
        gmail_selectors = gmail._get_selectors()
        outlook_selectors = outlook._get_selectors()
        
        print(f"✅ Gmail has {len(gmail_selectors)} selectors")
        print(f"✅ Outlook has {len(outlook_selectors)} selectors")
        
        return True
    except Exception as e:
        print(f"❌ Provider initialization failed: {e}")
        return False

def test_action_step_generation():
    """Test action step generation"""
    print("\n📋 Testing action step generation...")
    
    try:
        from src.providers.gmail import GmailProvider
        from src.providers.outlook import OutlookProvider
        
        # Mock email data
        email_data = {
            "recipient": "test@example.com",
            "subject": "Test Subject",
            "body": "This is a test email body."
        }
        
        gmail = GmailProvider()
        outlook = OutlookProvider()
        
        # Generate steps (synchronous version for testing)
        async def test_steps():
            gmail_steps = await gmail.generate_action_steps(email_data)
            outlook_steps = await outlook.generate_action_steps(email_data)
            
            print(f"✅ Gmail generated {len(gmail_steps)} steps")
            print(f"✅ Outlook generated {len(outlook_steps)} steps")
            
            # Print first few steps
            print("\nGmail steps:")
            for i, step in enumerate(gmail_steps[:3]):
                print(f"  {i+1}. {step.description}")
            
            print("\nOutlook steps:")
            for i, step in enumerate(outlook_steps[:3]):
                print(f"  {i+1}. {step.description}")
        
        asyncio.run(test_steps())
        return True
        
    except Exception as e:
        print(f"❌ Action step generation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_fallback_selectors():
    """Test fallback selector functionality"""
    print("\n🔄 Testing fallback selectors...")
    
    try:
        from src.providers.gmail import GmailProvider
        from src.providers.outlook import OutlookProvider
        
        gmail = GmailProvider()
        outlook = OutlookProvider()
        
        # Test fallback selectors
        gmail_compose_fallbacks = gmail.get_fallback_selectors("compose")
        outlook_compose_fallbacks = outlook.get_fallback_selectors("compose")
        
        print(f"✅ Gmail compose has {len(gmail_compose_fallbacks)} fallback selectors")
        print(f"✅ Outlook compose has {len(outlook_compose_fallbacks)} fallback selectors")
        
        return True
        
    except Exception as e:
        print(f"❌ Fallback selector test failed: {e}")
        return False

def test_provider_differences():
    """Test provider difference documentation"""
    print("\n🔍 Testing provider differences...")
    
    try:
        from src.providers.outlook import OutlookProvider
        
        outlook = OutlookProvider()
        differences = outlook.get_ui_differences()
        
        print(f"✅ Outlook UI differences documented: {len(differences)} categories")
        print(f"   Special behaviors: {len(differences['special_behaviors'])}")
        
        return True
        
    except Exception as e:
        print(f"❌ Provider differences test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Cross-Platform Agent Basic Tests")
    print("=" * 40)
    
    tests = [
        test_imports,
        test_provider_initialization,
        test_action_step_generation,
        test_fallback_selectors,
        test_provider_differences
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test {test.__name__} crashed: {e}")
    
    print(f"\n📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The basic functionality is working correctly.")
        return 0
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
