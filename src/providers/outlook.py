"""
Outlook Web provider implementation for email automation.
"""
from typing import Dict, Any, List
from loguru import logger

from ..core.base import UIProvider, ActionStep


class OutlookProvider(UIProvider):
    """Outlook Web-specific UI provider"""
    
    def __init__(self, cookie_file: str = None):
        super().__init__("outlook")
        self.base_url = "https://outlook.live.com"
        self.selectors = self._get_selectors()
        self.cookie_file = cookie_file
    
    def _get_selectors(self) -> Dict[str, str]:
        """Outlook Web-specific DOM selectors"""
        return {
            "compose_button": "button[aria-label*='New message']",
            "compose_button_alt": "[data-testid='new-mail-button']",
            "compose_button_text": "text=New message",
            "compose_button_icon": "button[title*='New message']",
            "to_field": "input[aria-label*='To']",
            "to_field_alt": "input[placeholder*='Search for people']",
            "to_field_data": "[data-testid='to-field']",
            "subject_field": "input[aria-label*='Subject']",
            "subject_field_alt": "[data-testid='subject-field']",
            "subject_field_placeholder": "input[placeholder='Add a subject']",
            "body_field": "div[aria-label*='Message body']",
            "body_field_alt": "[data-testid='editor-body-content']",
            "body_field_contenteditable": "div[contenteditable='true'][role='textbox']",
            "send_button": "button[aria-label*='Send']",
            "send_button_alt": "[data-testid='send-button']",
            "send_button_text": "text=Send",
            "loading_indicator": "[aria-label*='Loading']",
            "inbox_link": "a[aria-label*='Inbox']",
            "compose_pane": "[role='dialog'][aria-label*='compose']"
        }
    
    async def authenticate(self, credentials: Dict[str, str]) -> bool:
        """Authenticate using saved cookies"""
        try:
            cookie_file = "outlook.live.com.cookies.json"
            logger.info(f"Loading cookies from {cookie_file}")
            await self.browser.load_cookies(cookie_file)
            
            # Visit Outlook to verify cookies work
            await self.browser.goto(self.base_url)
            
            # Check if we're logged in by looking for compose button
            compose_button = await self.browser.wait_for_selector(self.selectors["compose_button"], timeout=5000)
            if compose_button:
                logger.info("Successfully authenticated with cookies")
                self.is_authenticated = True
                return True
                
            logger.error("Cookie authentication failed - compose button not found")
            return False
            
        except Exception as e:
            logger.error(f"Cookie authentication failed: {str(e)}")
            return False
    
    async def generate_action_steps(self, instruction_data: Dict[str, Any]) -> List[ActionStep]:
        """Generate Outlook-specific action steps for composing and sending email"""
        steps = []

        # 1. Click compose button
        steps.append(ActionStep(
            action="click", 
            selector=self.selectors["compose_button"],
            description="Click new message button",
            fallback_selectors=[
                self.selectors["compose_button_alt"],
                self.selectors["compose_button_text"],
                self.selectors["compose_button_icon"]
            ]
        ))

        # 2. Wait for compose form
        steps.append(ActionStep(
            action="wait_for",
            selector=self.selectors["compose_pane"],
            description="Wait for compose form to open"
        ))

        # 3. Fill recipient
        steps.append(ActionStep(
            action="fill",
            selector=self.selectors["to_field"],
            value=instruction_data.get("to", ""),
            description="Fill recipient email",
            fallback_selectors=[
                self.selectors["to_field_alt"],
                self.selectors["to_field_data"]
            ]
        ))

        # 4. Fill subject
        steps.append(ActionStep(
            action="fill",
            selector=self.selectors["subject_field"],
            value=instruction_data.get("subject", ""),
            description="Fill email subject",
            fallback_selectors=[
                self.selectors["subject_field_alt"],
                self.selectors["subject_field_placeholder"]
            ]
        ))

        # 5. Fill body
        steps.append(ActionStep(
            action="fill",
            selector=self.selectors["body_field"],
            value=instruction_data.get("body", ""),
            description="Fill email body",
            fallback_selectors=[
                self.selectors["body_field_alt"],
                self.selectors["body_field_contenteditable"]
            ]
        ))

        # 6. Click send
        steps.append(ActionStep(
            action="click",
            selector=self.selectors["send_button"],
            description="Click send button",
            fallback_selectors=[
                self.selectors["send_button_alt"],
                self.selectors["send_button_text"]
            ]
        ))

        # 7. Wait for send completion (loading indicator disappears)
        steps.append(ActionStep(
            action="wait_for_hidden",
            selector=self.selectors["loading_indicator"],
            description="Wait for email to be sent"
        ))

        return steps
        # Step 11: Wait for send confirmation
        steps.append(ActionStep(
            action="wait",
            selector="",
            value="3000",
            description="Wait for email to send",
            timeout=3000
        ))
        
        logger.info(f"Generated {len(steps)} Outlook action steps")
        return steps
    
    async def get_dom_selectors(self) -> Dict[str, str]:
        """Get Outlook DOM selectors"""
        return self.selectors
    
    def get_fallback_selectors(self, element_type: str) -> List[str]:
        """Get fallback selectors for different Outlook UI versions"""
        fallback_map = {
            "compose": [
                self.selectors["compose_button"],
                self.selectors["compose_button_alt"],
                self.selectors["compose_button_text"],
                self.selectors["compose_button_icon"],
                "button[title*='New']",
                "[aria-label*='Compose']",
                "button:has-text('New')"
            ],
            "to_field": [
                self.selectors["to_field"],
                self.selectors["to_field_alt"],
                self.selectors["to_field_data"],
                "input[placeholder*='To']",
                "input[type='text'][aria-label*='recipient']",
                "[role='combobox'][aria-label*='To']"
            ],
            "subject": [
                self.selectors["subject_field"],
                self.selectors["subject_field_alt"],
                self.selectors["subject_field_placeholder"],
                "input[placeholder*='subject']",
                "input[aria-describedby*='subject']"
            ],
            "body": [
                self.selectors["body_field"],
                self.selectors["body_field_alt"],
                self.selectors["body_field_contenteditable"],
                "[role='textbox'][aria-label*='body']",
                "[contenteditable='true'][aria-label*='message']",
                "div[data-testid*='editor']"
            ],
            "send": [
                self.selectors["send_button"],
                self.selectors["send_button_alt"],
                self.selectors["send_button_text"],
                "button[title*='Send']",
                "[aria-label*='Send message']",
                "button:has-text('Send')"
            ]
        }
        
        return fallback_map.get(element_type, [])
    
    def should_retry_on_error(self, error_message: str) -> bool:
        """Determine if we should retry on specific errors"""
        retry_indicators = [
            "element not found",
            "timeout",
            "navigation failed",
            "element not visible",
            "element not interactable",
            "network error",
            "loading"
        ]
        
        return any(indicator in error_message.lower() for indicator in retry_indicators)
    
    def get_ui_differences(self) -> Dict[str, Any]:
        """Document key differences from Gmail for adaptive handling"""
        return {
            "recipient_confirmation": "requires_tab_press",
            "compose_location": "overlay_dialog",
            "body_interaction": "click_before_fill",
            "load_time": "slower_than_gmail",
            "auth_method": "microsoft_account",
            "special_behaviors": [
                "recipient field needs Tab press to confirm",
                "body field requires click before typing",
                "compose opens in modal/dialog",
                "longer loading times typical"
            ]
        }
