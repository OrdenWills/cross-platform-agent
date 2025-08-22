"""
Playwright-based browser automation implementation.
"""
import asyncio
import os
import json
from typing import Optional
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from loguru import logger

from .base import BrowserAutomator, ActionStep, ExecutionResult


class PlaywrightAutomator(BrowserAutomator):
    """Playwright-based browser automation"""
    
    def __init__(self, browser_type: str = "chromium", user_data_dir: Optional[str] = None):
        self.browser_type = browser_type
        self.user_data_dir = user_data_dir
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.cookie_file: Optional[str] = None
        
    async def launch_browser(self, headless: bool = True, cookie_file: Optional[str] = None) -> None:
        """Launch browser instance"""
        try:
            self.cookie_file = cookie_file
            self.playwright = await async_playwright().start()
            
            # Choose browser
            if self.browser_type == "chromium":
                browser_launcher = self.playwright.chromium
            elif self.browser_type == "firefox":
                browser_launcher = self.playwright.firefox
            elif self.browser_type == "webkit":
                browser_launcher = self.playwright.webkit
            else:
                raise ValueError(f"Unsupported browser type: {self.browser_type}")
            
            # Launch browser
            launch_options = {
                "headless": headless,
                "args": [
                    "--no-sandbox",
                    "--disable-blink-features=AutomationControlled",
                    "--disable-web-security",
                ]
            }
            
            # Store cookie file
            self.cookie_file = cookie_file

            # Get user agent string based on browser type
            user_agent = {
                "chromium": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
                "firefox": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/116.0",
                "webkit": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Safari/605.1.15"
            }.get(self.browser_type)
            
            if self.user_data_dir:
                launch_options["user_data_dir"] = self.user_data_dir
            
            self.browser = await browser_launcher.launch(**launch_options)
            
            # Create context with custom user agent
            context_options = {
                "viewport": {"width": 1280, "height": 720},
                "user_agent": user_agent
            }
            self.context = await self.browser.new_context(**context_options)
            
            # Create page
            self.page = await self.context.new_page()
            
            # Load cookies if provided
            if self.cookie_file and os.path.exists(self.cookie_file):
                logger.info(f"Loading cookies from {self.cookie_file}")
                try:
                    with open(self.cookie_file, 'r') as f:
                        cookies = json.load(f)
                    await self.context.add_cookies(cookies)
                    logger.info(f"Loaded {len(cookies)} cookies")
                except Exception as e:
                    logger.warning(f"Failed to load cookies: {e}")
            
            logger.info(f"Browser {self.browser_type} launched successfully")
            
        except Exception as e:
            logger.error(f"Failed to launch browser: {e}")
            raise
    
    async def navigate_to(self, url: str) -> None:
        """Navigate to URL"""
        if not self.page:
            raise RuntimeError("Browser not launched. Call launch_browser() first.")
        
        try:
            logger.info(f"Navigating to: {url}")
            await self.page.goto(url, wait_until="networkidle", timeout=30000)
            logger.info(f"Successfully navigated to: {url}")
        except Exception as e:
            logger.error(f"Failed to navigate to {url}: {e}")
            raise
    
    async def execute_step(self, step: ActionStep) -> ExecutionResult:
        """Execute a single UI action step"""
        if not self.page:
            raise RuntimeError("Browser not launched. Call launch_browser() first.")
        
        try:
            logger.info(f"Executing step: {step.description}")
            
            if step.action == "click":
                await self._click_element(step.selector, step.timeout)
                
            elif step.action == "fill":
                await self._fill_element(step.selector, step.value or "", step.timeout)
                
            elif step.action == "wait":
                if step.selector:
                    await self.page.wait_for_selector(step.selector, timeout=step.timeout)
                else:
                    await self.page.wait_for_timeout(int(step.value) if step.value else 1000)
                    
            elif step.action == "navigate":
                await self.navigate_to(step.value or step.selector)
                
            elif step.action == "press":
                await self.page.keyboard.press(step.value or "Enter")
                
            elif step.action == "load_cookies":
                cookie_success = await self.load_cookies(step.selector)
                if not cookie_success:
                    logger.warning(f"Failed to load cookies from {step.selector}, continuing without authentication")
                
            else:
                raise ValueError(f"Unsupported action: {step.action}")
            
            logger.info(f"Step completed: {step.description}")
            return ExecutionResult(success=True, message=f"Successfully executed: {step.description}")
            
        except Exception as e:
            error_msg = f"Failed to execute step '{step.description}': {str(e)}"
            logger.error(error_msg)
            
            # Take screenshot for debugging
            screenshot_path = None
            try:
                screenshot_path = await self.take_screenshot(f"error_{step.action}_{step.selector.replace(' ', '_')}.png")
            except:
                pass
            
            return ExecutionResult(
                success=False, 
                message=error_msg,
                error_details=str(e),
                screenshot_path=screenshot_path
            )
    
    async def _click_element(self, selector: str, timeout: int):
        """Click an element with multiple fallback strategies"""
        strategies = [
            # Direct CSS selector
            lambda: self.page.click(selector, timeout=timeout),
            # Text-based selection
            lambda: self.page.click(f"text={selector}", timeout=timeout) if not selector.startswith((".", "#", "[")) else None,
            # Role-based selection  
            lambda: self.page.click(f"role=button[name*='{selector}']", timeout=timeout) if "compose" in selector.lower() or "send" in selector.lower() else None,
        ]
        
        for strategy in strategies:
            if strategy is None:
                continue
            try:
                await strategy()
                return
            except Exception as e:
                logger.debug(f"Click strategy failed for {selector}: {e}")
                continue
        
        # Final fallback - try to find element and click
        element = await self.page.query_selector(selector)
        if element:
            await element.click(timeout=timeout)
        else:
            raise Exception(f"Element not found: {selector}")
    
    async def _fill_element(self, selector: str, value: str, timeout: int):
        """Fill an element with multiple fallback strategies"""
        strategies = [
            # Direct CSS selector
            lambda: self.page.fill(selector, value, timeout=timeout),
            # Input type-based selection
            lambda: self.page.fill(f"input[placeholder*='{selector}']", value, timeout=timeout) if not selector.startswith((".", "#", "[")) else None,
            # Label-based selection
            lambda: self.page.fill(f"input[aria-label*='{selector}']", value, timeout=timeout) if not selector.startswith((".", "#", "[")) else None,
        ]
        
        for strategy in strategies:
            if strategy is None:
                continue
            try:
                await strategy()
                return
            except Exception as e:
                logger.debug(f"Fill strategy failed for {selector}: {e}")
                continue
        
        # Final fallback
        element = await self.page.query_selector(selector)
        if element:
            await element.fill(value, timeout=timeout)
        else:
            raise Exception(f"Element not found: {selector}")
    
    async def take_screenshot(self, path: str) -> str:
        """Take screenshot for debugging"""
        if not self.page:
            raise RuntimeError("Browser not launched.")
        
        try:
            # Ensure screenshots directory exists
            os.makedirs("screenshots", exist_ok=True)
            full_path = os.path.join("screenshots", path)
            
            await self.page.screenshot(path=full_path, full_page=True)
            logger.info(f"Screenshot saved to: {full_path}")
            return full_path
        except Exception as e:
            logger.error(f"Failed to take screenshot: {e}")
            raise
    
    async def get_page_content(self) -> str:
        """Get current page HTML content"""
        if not self.page:
            raise RuntimeError("Browser not launched.")
        
        return await self.page.content()
    
    async def get_element_text(self, selector: str) -> str:
        """Get text content of an element"""
        if not self.page:
            raise RuntimeError("Browser not launched.")
        
        element = await self.page.query_selector(selector)
        if element:
            return await element.inner_text()
        return ""
    
    async def wait_for_navigation(self, timeout: int = 30000):
        """Wait for navigation to complete"""
        if not self.page:
            raise RuntimeError("Browser not launched.")
        
        await self.page.wait_for_load_state("networkidle", timeout=timeout)
    
    async def load_cookies(self, cookie_file_path: str) -> bool:
        """Load cookies from a JSON file"""
        if not self.context:
            raise RuntimeError("Browser context not available. Call launch_browser() first.")
        
        try:
            # Load cookies from file
            with open(cookie_file_path, 'r') as f:
                cookies = json.load(f)
            
            # Convert cookie format if needed and add to context
            playwright_cookies = []
            for cookie in cookies:
                playwright_cookie = {
                    'name': cookie['name'],
                    'value': cookie['value'],
                    'domain': cookie['domain'],
                    'path': cookie['path'],
                    'secure': cookie.get('secure', False),
                    'httpOnly': cookie.get('httpOnly', False)
                }
                
                # Handle expires - Playwright expects unix timestamp or None
                if 'expires' in cookie and cookie['expires'] != -1:
                    playwright_cookie['expires'] = cookie['expires']
                
                # Handle sameSite
                if 'sameSite' in cookie:
                    playwright_cookie['sameSite'] = cookie['sameSite']
                
                playwright_cookies.append(playwright_cookie)
            
            # Add cookies to context
            await self.context.add_cookies(playwright_cookies)
            
            logger.info(f"Loaded {len(playwright_cookies)} cookies from {cookie_file_path}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to load cookies: {e}")
            return False
    
    async def close_browser(self) -> None:
        """Clean up browser resources"""
        try:
            if self.page:
                await self.page.close()
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
                
            logger.info("Browser closed successfully")
        except Exception as e:
            logger.error(f"Error closing browser: {e}")
            raise
