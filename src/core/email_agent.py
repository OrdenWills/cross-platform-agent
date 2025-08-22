"""
Unified email agent that orchestrates cross-platform email automation.
"""
import asyncio
from typing import Dict, Any, Optional, List
from loguru import logger

from .base import UIAgent, ActionType, ExecutionResult
from .interpreter import GeminiInstructionInterpreter
from .browser import PlaywrightAutomator
from ..providers.gmail import GmailProvider
from ..providers.outlook import OutlookProvider


class EmailAgent(UIAgent):
    """Main email automation agent that works across multiple providers"""
    
    def __init__(self, gemini_api_key: str = None, headless: bool = True, cookie_file: str = None):
        # Initialize core components
        interpreter = GeminiInstructionInterpreter(gemini_api_key)
        automator = PlaywrightAutomator()
        
        super().__init__(interpreter, automator)
        
        # Store cookie file
        self.cookie_file = cookie_file
        
        # Add supported email providers
        self.add_provider(GmailProvider())
        self.add_provider(OutlookProvider())
        
        self.retry_count = 3
        self.current_step_index = 0
        self.execution_log: List[Dict[str, Any]] = []
        
    async def execute_action(
        self, 
        instruction: str, 
        provider_name: str, 
        credentials: Dict[str, str] = None
    ) -> ExecutionResult:
        """Execute a natural language email instruction on the specified provider"""
        
        logger.info(f"Starting email automation: '{instruction}' on {provider_name}")
        
        try:
            # Step 1: Get the provider
            if provider_name not in self.providers:
                return ExecutionResult(
                    success=False,
                    message=f"Unsupported provider: {provider_name}. Available: {list(self.providers.keys())}"
                )
            
            provider = self.providers[provider_name]
            self.current_provider = provider
            
            # Step 2: Parse the natural language instruction
            logger.info("Parsing instruction with LLM...")
            parsed_data = await self.interpreter.parse_instruction(instruction, ActionType.SEND_EMAIL)
            logger.info(f"Parsed email data: {parsed_data}")
            
            # Step 3: Authenticate with provider (mock for now)
            logger.info(f"Authenticating with {provider_name}...")
            auth_success = await provider.authenticate(credentials or {})
            if not auth_success:
                return ExecutionResult(
                    success=False,
                    message=f"Authentication failed for {provider_name}"
                )
            
            # Step 4: Generate provider-specific action steps
            logger.info(f"Generating action steps for {provider_name}...")
            action_steps = await provider.generate_action_steps(parsed_data)
            
            # Step 5: Launch browser
            logger.info("Launching browser...")
            await self.automator.launch_browser(headless=True, cookie_file=self.cookie_file)
            
            # Step 6: Execute the action steps
            logger.info(f"Executing {len(action_steps)} action steps...")
            execution_result = await self._execute_steps_with_recovery(action_steps, provider)
            
            # Step 7: Take final screenshot
            if execution_result.success:
                try:
                    screenshot_path = await self.automator.take_screenshot("final_success.png")
                    execution_result.screenshot_path = screenshot_path
                except:
                    pass
            
            return execution_result
            
        except Exception as e:
            logger.error(f"Email automation failed: {str(e)}")
            return ExecutionResult(
                success=False,
                message=f"Email automation failed: {str(e)}",
                error_details=str(e)
            )
        finally:
            # Always clean up browser resources
            try:
                await self.automator.close_browser()
            except:
                pass
    
    async def _execute_steps_with_recovery(
        self, 
        steps: List, 
        provider
    ) -> ExecutionResult:
        """Execute steps with error recovery and fallback strategies"""
        
        self.current_step_index = 0
        successful_steps = 0
        
        for i, step in enumerate(steps):
            self.current_step_index = i
            logger.info(f"Step {i+1}/{len(steps)}: {step.description}")
            
            # Try executing the step with retries
            step_result = await self._execute_step_with_retries(step, provider)
            
            # Log the step execution
            self._log_step_execution(step, step_result)
            
            if step_result.success:
                successful_steps += 1
                logger.info(f"✓ Step completed: {step.description}")
            else:
                logger.error(f"✗ Step failed: {step.description} - {step_result.message}")
                
                # Check if this is a critical failure
                if self._is_critical_step(step):
                    return ExecutionResult(
                        success=False,
                        message=f"Critical step failed: {step.description}",
                        error_details=step_result.error_details,
                        screenshot_path=step_result.screenshot_path
                    )
                
                # For non-critical steps, continue with a warning
                logger.warning(f"Non-critical step failed, continuing: {step.description}")
        
        # Determine overall success
        success_rate = successful_steps / len(steps)
        success = success_rate >= 0.8  # Consider successful if 80%+ steps worked
        
        message = f"Email automation completed. {successful_steps}/{len(steps)} steps successful."
        if success:
            message = f"✓ {message}"
        else:
            message = f"⚠ {message}"
        
        return ExecutionResult(
            success=success,
            message=message
        )
    
    async def _execute_step_with_retries(self, step, provider) -> ExecutionResult:
        """Execute a single step with retry logic and fallback selectors"""
        
        last_error = None
        
        for attempt in range(self.retry_count):
            try:
                # Try the primary selector first
                result = await self.automator.execute_step(step)
                
                if result.success:
                    return result
                
                # If primary failed, try fallback selectors
                if hasattr(provider, 'get_fallback_selectors'):
                    fallback_selectors = provider.get_fallback_selectors(
                        self._get_element_type_from_step(step)
                    )
                    
                    for fallback_selector in fallback_selectors[1:]:  # Skip first (primary)
                        logger.info(f"Trying fallback selector: {fallback_selector}")
                        fallback_step = step.copy()
                        fallback_step.selector = fallback_selector
                        
                        fallback_result = await self.automator.execute_step(fallback_step)
                        if fallback_result.success:
                            logger.info(f"Fallback selector worked: {fallback_selector}")
                            return fallback_result
                
                last_error = result
                
            except Exception as e:
                logger.warning(f"Step attempt {attempt + 1} failed: {str(e)}")
                last_error = ExecutionResult(
                    success=False,
                    message=str(e),
                    error_details=str(e)
                )
            
            # Wait before retry
            if attempt < self.retry_count - 1:
                await asyncio.sleep(2)
        
        return last_error or ExecutionResult(
            success=False, 
            message="All retry attempts failed"
        )
    
    def _get_element_type_from_step(self, step) -> str:
        """Infer element type from step for fallback selector lookup"""
        description = step.description.lower()
        selector = step.selector.lower()
        
        if "compose" in description or "compose" in selector:
            return "compose"
        elif "recipient" in description or "to" in selector:
            return "to_field"
        elif "subject" in description or "subject" in selector:
            return "subject"
        elif "body" in description or "message" in description:
            return "body"
        elif "send" in description or "send" in selector:
            return "send"
        else:
            return "unknown"
    
    def _is_critical_step(self, step) -> bool:
        """Determine if a step is critical for email sending"""
        critical_keywords = ["navigate", "recipient", "send"]
        description = step.description.lower()
        return any(keyword in description for keyword in critical_keywords)
    
    def _log_step_execution(self, step, result: ExecutionResult):
        """Log step execution for debugging and analysis"""
        log_entry = {
            "step_index": self.current_step_index,
            "action": step.action,
            "selector": step.selector,
            "description": step.description,
            "success": result.success,
            "message": result.message,
            "error_details": result.error_details,
            "timestamp": asyncio.get_event_loop().time()
        }
        
        self.execution_log.append(log_entry)
    
    def get_execution_summary(self) -> Dict[str, Any]:
        """Get summary of the last execution"""
        if not self.execution_log:
            return {"status": "no_executions"}
        
        total_steps = len(self.execution_log)
        successful_steps = sum(1 for log in self.execution_log if log["success"])
        failed_steps = total_steps - successful_steps
        
        return {
            "total_steps": total_steps,
            "successful_steps": successful_steps,
            "failed_steps": failed_steps,
            "success_rate": successful_steps / total_steps if total_steps > 0 else 0,
            "provider": self.current_provider.provider_name if self.current_provider else "unknown",
            "execution_log": self.execution_log
        }
    
    def get_supported_providers(self) -> List[str]:
        """Get list of supported email providers"""
        return list(self.providers.keys())
    
    async def test_provider_connectivity(self, provider_name: str) -> Dict[str, Any]:
        """Test if we can connect to a provider"""
        if provider_name not in self.providers:
            return {"success": False, "message": "Provider not supported"}
        
        provider = self.providers[provider_name]
        
        try:
            await self.automator.launch_browser(headless=True)
            await self.automator.navigate_to(provider.base_url)
            await asyncio.sleep(3)  # Wait for page load
            
            # Take a screenshot to verify
            screenshot_path = await self.automator.take_screenshot(f"{provider_name}_connectivity_test.png")
            
            return {
                "success": True,
                "message": f"Successfully connected to {provider_name}",
                "screenshot_path": screenshot_path
            }
            
        except Exception as e:
            return {
                "success": False,
                "message": f"Failed to connect to {provider_name}: {str(e)}"
            }
        finally:
            try:
                await self.automator.close_browser()
            except:
                pass
