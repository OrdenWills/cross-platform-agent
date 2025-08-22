"""
Core abstract base classes for the cross-platform agent system.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from pydantic import BaseModel
from enum import Enum
import asyncio


class ActionType(Enum):
    """Supported action types"""
    SEND_EMAIL = "send_email"
    UPLOAD_DOCUMENT = "upload_document"
    SCHEDULE_MEETING = "schedule_meeting"
    SUBMIT_TICKET = "submit_ticket"
    POST_MESSAGE = "post_message"


class EmailInstruction(BaseModel):
    """Parsed email instruction data"""
    recipient: str
    subject: str
    body: str
    cc: Optional[List[str]] = None
    bcc: Optional[List[str]] = None
    attachments: Optional[List[str]] = None


class ActionStep(BaseModel):
    """Individual UI action step"""
    action: str  # click, fill, wait, navigate, etc.
    selector: str
    value: Optional[str] = None
    description: str
    timeout: int = 5000


class ExecutionResult(BaseModel):
    """Result of an action execution"""
    success: bool
    message: str
    error_details: Optional[str] = None
    screenshot_path: Optional[str] = None


class InstructionInterpreter(ABC):
    """Abstract base class for interpreting natural language instructions"""
    
    @abstractmethod
    async def parse_instruction(self, instruction: str, action_type: ActionType) -> Dict[str, Any]:
        """Parse natural language instruction into structured data"""
        pass


class UIProvider(ABC):
    """Abstract base class for UI-specific providers"""
    
    def __init__(self, provider_name: str):
        self.provider_name = provider_name
        self.is_authenticated = False
    
    @abstractmethod
    async def authenticate(self, credentials: Dict[str, str]) -> bool:
        """Authenticate with the service"""
        pass
    
    @abstractmethod
    async def generate_action_steps(self, instruction_data: Dict[str, Any]) -> List[ActionStep]:
        """Generate UI-specific action steps from parsed instruction"""
        pass
    
    @abstractmethod
    async def get_dom_selectors(self) -> Dict[str, str]:
        """Get provider-specific DOM selectors"""
        pass


class BrowserAutomator(ABC):
    """Abstract base class for browser automation"""
    
    @abstractmethod
    async def launch_browser(self, headless: bool = True) -> None:
        """Launch browser instance"""
        pass
    
    @abstractmethod
    async def navigate_to(self, url: str) -> None:
        """Navigate to URL"""
        pass
    
    @abstractmethod
    async def execute_step(self, step: ActionStep) -> ExecutionResult:
        """Execute a single UI action step"""
        pass
    
    @abstractmethod
    async def take_screenshot(self, path: str) -> str:
        """Take screenshot for debugging"""
        pass
    
    @abstractmethod
    async def close_browser(self) -> None:
        """Clean up browser resources"""
        pass


class UIAgent(ABC):
    """Main agent interface for cross-platform automation"""
    
    def __init__(self, interpreter: InstructionInterpreter, automator: BrowserAutomator):
        self.interpreter = interpreter
        self.automator = automator
        self.providers: Dict[str, UIProvider] = {}
        self.current_provider: Optional[UIProvider] = None
        self.cookie_file: Optional[str] = None
    
    def add_provider(self, provider: UIProvider):
        """Add a UI provider to the agent"""
        self.providers[provider.provider_name] = provider
    
    @abstractmethod
    async def execute_action(self, instruction: str, provider_name: str, credentials: Dict[str, str] = None) -> ExecutionResult:
        """Execute a natural language instruction on the specified provider"""
        pass
