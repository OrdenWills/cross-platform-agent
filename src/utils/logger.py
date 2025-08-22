"""
Enhanced logging configuration and error recovery utilities for the agent.
"""
import os
import sys
from datetime import datetime
from typing import Dict, Any, Optional
from loguru import logger
from pathlib import Path


class AgentLogger:
    """Enhanced logger with structured logging for the automation agent"""
    
    def __init__(self, log_dir: str = "logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        self._setup_logging()
    
    def _setup_logging(self):
        """Configure loguru with multiple sinks"""
        # Remove default logger
        logger.remove()
        
        # Console output with colors
        logger.add(
            sys.stderr,
            level="INFO",
            format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            colorize=True
        )
        
        # File output for all logs
        logger.add(
            self.log_dir / "agent_{time:YYYY-MM-DD}.log",
            level="DEBUG",
            format="{time} | {level: <8} | {name}:{function}:{line} - {message}",
            rotation="1 day",
            retention="7 days",
            compression="zip"
        )
        
        # Separate error log
        logger.add(
            self.log_dir / "errors_{time:YYYY-MM-DD}.log",
            level="ERROR",
            format="{time} | {level: <8} | {name}:{function}:{line} - {message}",
            rotation="1 day",
            retention="14 days"
        )
        
        # Execution tracking log (structured JSON)
        logger.add(
            self.log_dir / "execution_{time:YYYY-MM-DD}.jsonl",
            level="INFO",
            format="{message}",
            filter=lambda record: record["extra"].get("structured") is True,
            rotation="1 day",
            retention="30 days"
        )
    
    def log_step_execution(
        self,
        step_data: Dict[str, Any],
        result: Dict[str, Any],
        provider: str,
        instruction: str
    ):
        """Log structured step execution data"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "step_execution",
            "provider": provider,
            "instruction": instruction,
            "step": step_data,
            "result": result
        }
        
        logger.bind(structured=True).info(log_entry)
    
    def log_agent_action(
        self,
        action: str,
        provider: str,
        instruction: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Log high-level agent actions"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "agent_action",
            "action": action,
            "provider": provider,
            "instruction": instruction,
            "metadata": metadata or {}
        }
        
        logger.bind(structured=True).info(log_entry)
    
    def log_error_recovery(
        self,
        error: str,
        recovery_action: str,
        success: bool,
        context: Dict[str, Any]
    ):
        """Log error recovery attempts"""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "event_type": "error_recovery",
            "error": error,
            "recovery_action": recovery_action,
            "success": success,
            "context": context
        }
        
        logger.bind(structured=True).warning(log_entry)


class ErrorRecovery:
    """Error recovery strategies for browser automation"""
    
    def __init__(self, max_retries: int = 3):
        self.max_retries = max_retries
        self.recovery_strategies = {
            "element_not_found": self._handle_element_not_found,
            "timeout": self._handle_timeout,
            "network_error": self._handle_network_error,
            "navigation_failed": self._handle_navigation_failed,
            "click_intercepted": self._handle_click_intercepted
        }
    
    async def attempt_recovery(
        self,
        error_type: str,
        error_context: Dict[str, Any],
        automator,
        provider
    ) -> Dict[str, Any]:
        """Attempt to recover from an error"""
        
        if error_type not in self.recovery_strategies:
            return {
                "success": False,
                "message": f"No recovery strategy for error type: {error_type}"
            }
        
        strategy = self.recovery_strategies[error_type]
        return await strategy(error_context, automator, provider)
    
    async def _handle_element_not_found(
        self,
        context: Dict[str, Any],
        automator,
        provider
    ) -> Dict[str, Any]:
        """Handle element not found errors with fallback selectors"""
        
        original_selector = context.get("selector", "")
        step_type = context.get("step_type", "unknown")
        
        # Try fallback selectors if provider supports them
        if hasattr(provider, 'get_fallback_selectors'):
            fallback_selectors = provider.get_fallback_selectors(step_type)
            
            for selector in fallback_selectors:
                try:
                    # Test if element exists
                    if hasattr(automator, 'page') and automator.page:
                        element = await automator.page.query_selector(selector)
                        if element:
                            return {
                                "success": True,
                                "message": f"Found element with fallback selector: {selector}",
                                "fallback_selector": selector
                            }
                except Exception as e:
                    logger.debug(f"Fallback selector {selector} failed: {e}")
                    continue
        
        # Try waiting longer
        try:
            if hasattr(automator, 'page') and automator.page:
                await automator.page.wait_for_selector(original_selector, timeout=10000)
                return {
                    "success": True,
                    "message": "Element found after extended wait",
                    "recovery_action": "extended_wait"
                }
        except:
            pass
        
        return {
            "success": False,
            "message": "All element finding strategies failed"
        }
    
    async def _handle_timeout(
        self,
        context: Dict[str, Any],
        automator,
        provider
    ) -> Dict[str, Any]:
        """Handle timeout errors by waiting longer or refreshing"""
        
        action = context.get("action", "")
        
        # For navigation timeouts, try refreshing
        if action == "navigate":
            try:
                if hasattr(automator, 'page') and automator.page:
                    await automator.page.reload(wait_until="networkidle", timeout=30000)
                    return {
                        "success": True,
                        "message": "Page refreshed successfully",
                        "recovery_action": "page_refresh"
                    }
            except Exception as e:
                logger.warning(f"Page refresh failed: {e}")
        
        # For other timeouts, try waiting longer
        try:
            if hasattr(automator, 'page') and automator.page:
                await automator.page.wait_for_load_state("networkidle", timeout=20000)
                return {
                    "success": True,
                    "message": "Page loaded after extended wait",
                    "recovery_action": "extended_wait"
                }
        except:
            pass
        
        return {
            "success": False,
            "message": "Timeout recovery failed"
        }
    
    async def _handle_network_error(
        self,
        context: Dict[str, Any],
        automator,
        provider
    ) -> Dict[str, Any]:
        """Handle network errors by retrying navigation"""
        
        url = context.get("url", provider.base_url if provider else "")
        
        if not url:
            return {
                "success": False,
                "message": "No URL available for network error recovery"
            }
        
        try:
            if hasattr(automator, 'page') and automator.page:
                await automator.page.goto(url, wait_until="networkidle", timeout=45000)
                return {
                    "success": True,
                    "message": "Successfully recovered from network error",
                    "recovery_action": "navigation_retry"
                }
        except Exception as e:
            logger.warning(f"Network error recovery failed: {e}")
        
        return {
            "success": False,
            "message": "Network error recovery failed"
        }
    
    async def _handle_navigation_failed(
        self,
        context: Dict[str, Any],
        automator,
        provider
    ) -> Dict[str, Any]:
        """Handle navigation failures"""
        return await self._handle_network_error(context, automator, provider)
    
    async def _handle_click_intercepted(
        self,
        context: Dict[str, Any],
        automator,
        provider
    ) -> Dict[str, Any]:
        """Handle click intercepted errors"""
        
        selector = context.get("selector", "")
        
        if not selector or not hasattr(automator, 'page') or not automator.page:
            return {"success": False, "message": "Invalid context for click recovery"}
        
        try:
            # Try scrolling element into view first
            await automator.page.locator(selector).scroll_into_view_if_needed()
            await automator.page.wait_for_timeout(1000)
            
            # Try force click
            await automator.page.click(selector, force=True)
            
            return {
                "success": True,
                "message": "Click succeeded after scroll and force click",
                "recovery_action": "scroll_and_force_click"
            }
            
        except Exception as e:
            logger.warning(f"Click intercept recovery failed: {e}")
            
            # Try using JavaScript click as last resort
            try:
                await automator.page.evaluate(f"""
                    document.querySelector('{selector}').click()
                """)
                
                return {
                    "success": True,
                    "message": "Click succeeded with JavaScript",
                    "recovery_action": "javascript_click"
                }
            except:
                pass
        
        return {
            "success": False,
            "message": "All click recovery strategies failed"
        }
    
    def classify_error(self, error_message: str) -> str:
        """Classify error type from error message"""
        error_message = error_message.lower()
        
        if "element not found" in error_message or "no element" in error_message:
            return "element_not_found"
        elif "timeout" in error_message or "timed out" in error_message:
            return "timeout"
        elif "network" in error_message or "connection" in error_message:
            return "network_error"
        elif "navigation" in error_message or "navigate" in error_message:
            return "navigation_failed"
        elif "click intercepted" in error_message or "intercepted" in error_message:
            return "click_intercepted"
        else:
            return "unknown_error"


# Global instances
agent_logger = AgentLogger()
error_recovery = ErrorRecovery()
