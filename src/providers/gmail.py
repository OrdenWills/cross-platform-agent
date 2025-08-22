"""
Gmail provider implementation for email automation.
"""
from typing import Dict, Any, List
from loguru import logger

from ..core.base import UIProvider, ActionStep


class GmailProvider(UIProvider):
    """Gmail-specific UI provider"""
    
    def __init__(self, cookie_file: str = None):
        super().__init__("gmail")
        self.base_url = "https://mail.google.com"
        self.selectors = self._get_selectors()
        self.cookie_file = cookie_file
    
    def _get_selectors(self) -> Dict[str, str]:
        """Gmail-specific DOM selectors"""
        return {
            "compose_button": "div[gh='cm']",  # Compose button
            "compose_button_alt": "[data-tooltip='Compose']",
            "compose_button_text": "text=Compose",
            "to_field": "[aria-label='To recipients']",
            "to_field_alt": "input[role='combobox'][aria-autocomplete='list']",
            "to_field_aria": ".aoD input",
            "subject_field": "input[name='subjectbox']",
            "subject_field_alt": "input[placeholder*='Subject']",
            "subject_field_aria": "input[aria-label*='Subject']",
            "body_field": "div[aria-label='Message Body']",
            "body_field_alt": "div[role='textbox']",
            "body_field_contenteditable": "[contenteditable='true'][aria-label*='Message']",
            "send_button": "div.T-I.J-J5-Ji.aoO.v7.T-I-atl.L3[role='button']",
            "send_button_alt": "div[role='button'][data-tooltip*='Send'][aria-label*='Send']",
            "send_button_text": ".dC div[jslog*='32601']",
            "loading_indicator": ".asa",
            "inbox_link": "a[title='Inbox']",
        }
    
    async def authenticate(self, credentials: Dict[str, str]) -> bool:
        """Mock authentication for Gmail"""
        logger.info("Mock Gmail authentication - assuming user is already logged in")
        # In a real implementation, this would handle OAuth or session management
        self.is_authenticated = True
        return True
    
    async def generate_action_steps(self, instruction_data: Dict[str, Any]) -> List[ActionStep]:
        """Generate Gmail-specific action steps"""
        steps = []
        
        # Step 1: Load cookies if available
        steps.append(ActionStep(
            action="load_cookies",
            selector="mail.google.com.cookies.json",
            description="Load Gmail authentication cookies",
            timeout=5000
        ))
        
        # Step 2: Navigate to Gmail
        steps.append(ActionStep(
            action="navigate",
            selector=self.base_url,
            description="Navigate to Gmail",
            timeout=10000
        ))
        
        # Step 2: Wait for page to load
        steps.append(ActionStep(
            action="wait",
            selector="",
            value="3000",
            description="Wait for Gmail to load",
            timeout=3000
        ))
        
        # Step 3: Click compose button with multiple fallbacks
        steps.append(ActionStep(
            action="click",
            selector=self.selectors["compose_button"],
            description="Click compose button",
            timeout=10000
        ))
        
        # Step 4: Wait for compose dialog
        steps.append(ActionStep(
            action="wait",
            selector="",
            value="2000",
            description="Wait for compose dialog to open",
            timeout=2000
        ))
        
        # Step 5: Fill recipient
        steps.append(ActionStep(
            action="fill",
            selector=self.selectors["to_field"],
            value=instruction_data.get("recipient", ""),
            description=f"Fill recipient: {instruction_data.get('recipient', '')}",
            timeout=5000
        ))
        
        # Step 6: Fill subject
        if instruction_data.get("subject"):
            steps.append(ActionStep(
                action="fill",
                selector=self.selectors["subject_field"],
                value=instruction_data.get("subject", ""),
                description=f"Fill subject: {instruction_data.get('subject', '')}",
                timeout=5000
            ))
        
        # Step 7: Fill body
        if instruction_data.get("body"):
            steps.append(ActionStep(
                action="fill",
                selector=self.selectors["body_field"],
                value=instruction_data.get("body", ""),
                description=f"Fill message body",
                timeout=5000
            ))
        
        # Step 8: Send email with click
        steps.append(ActionStep(
            action="click",
            selector=self.selectors["send_button"],
            description="Click send button",
            timeout=5000
        ))
        
        # Step 9: Add keyboard press on body to trigger send
        steps.append(ActionStep(
            action="press",
            selector=self.selectors["body_field"],  # Need a selector for the press action
            value="Control+Enter",
            description="Send with keyboard shortcut",
            timeout=1000
        ))
        
        # Step 10: Wait for sent confirmation
        steps.append(ActionStep(
            action="wait",
            selector="[role='alert']",
            description="Wait for sent confirmation",
            timeout=5000
        ))

        # Step 11: Additional wait to ensure email is fully sent
        steps.append(ActionStep(
            action="wait",
            selector="",
            value="5000",
            description="Final wait to ensure email is sent",
            timeout=5000
        ))
        
        logger.info(f"Generated {len(steps)} Gmail action steps")
        return steps
    
    async def get_dom_selectors(self) -> Dict[str, str]:
        """Get Gmail DOM selectors"""
        return self.selectors
    
    def get_fallback_selectors(self, element_type: str) -> List[str]:
        """Get fallback selectors for different Gmail UI versions"""
        fallback_map = {
            "compose": [
                self.selectors["compose_button"],
                self.selectors["compose_button_alt"], 
                self.selectors["compose_button_text"],
                "button[aria-label*='Compose']",
                "[data-tooltip*='Compose']",
                "[role='button']:has-text('Compose')"
            ],
            "to_field": [
                self.selectors["to_field"],
                self.selectors["to_field_alt"],
                self.selectors["to_field_aria"],
                "input[placeholder*='recipients']",
                "textarea[aria-label*='recipients']"
            ],
            "subject": [
                self.selectors["subject_field"],
                self.selectors["subject_field_alt"],
                self.selectors["subject_field_aria"],
                "input[placeholder='Subject']"
            ],
            "body": [
                self.selectors["body_field"],
                self.selectors["body_field_alt"],
                self.selectors["body_field_contenteditable"],
                "div[contenteditable='true']",
                "[aria-label*='message body']"
            ],
            "send": [
                self.selectors["send_button"],
                self.selectors["send_button_alt"],
                self.selectors["send_button_text"],
                "button[aria-label*='Send']",
                "[data-tooltip*='Send']"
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
            "element not interactable"
        ]
        
        return any(indicator in error_message.lower() for indicator in retry_indicators)
