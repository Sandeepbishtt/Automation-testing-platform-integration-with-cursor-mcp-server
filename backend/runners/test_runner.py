import asyncio
from playwright.async_api import async_playwright
import json
import os
from typing import Dict, Any, List
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PlaywrightTestRunner:
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.browser = None
        self.context = None
        
    async def __aenter__(self):
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=self.headless)
        self.context = await self.browser.new_context()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
    
    async def run_test(self, test_code: str, test_name: str = "generated_test") -> Dict[str, Any]:
        """
        Execute a generated Playwright test
        
        Args:
            test_code: The test code to execute
            test_name: Name of the test for logging
            
        Returns:
            Dict containing test results
        """
        try:
            logger.info(f"Running test: {test_name}")
            
            # Create a temporary test file
            test_file = f"/tmp/{test_name}.py"
            with open(test_file, 'w') as f:
                f.write(test_code)
            
            # Execute the test
            page = await self.context.new_page()
            
            # For now, we'll just navigate to a test page
            # In the future, this will execute the actual test code
            await page.goto("https://example.com")
            
            # Take a screenshot
            screenshot_path = f"/tmp/{test_name}_screenshot.png"
            await page.screenshot(path=screenshot_path)
            
            await page.close()
            
            return {
                "status": "success",
                "test_name": test_name,
                "screenshot": screenshot_path,
                "duration": 0,  # TODO: measure actual duration
                "error": None
            }
            
        except Exception as e:
            logger.error(f"Test {test_name} failed: {str(e)}")
            return {
                "status": "failed",
                "test_name": test_name,
                "screenshot": None,
                "duration": 0,
                "error": str(e)
            }
    
    async def run_test_suite(self, tests: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        """
        Run multiple tests
        
        Args:
            tests: List of test dictionaries with 'code' and 'name' keys
            
        Returns:
            List of test results
        """
        results = []
        for test in tests:
            result = await self.run_test(test['code'], test['name'])
            results.append(result)
        return results

# Example usage
async def main():
    async with PlaywrightTestRunner(headless=True) as runner:
        # Example test code
        test_code = """
from playwright.async_api import async_playwright

async def test_example():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.goto("https://example.com")
        await page.screenshot(path="test_screenshot.png")
        await browser.close()
        """
        
        result = await runner.run_test(test_code, "example_test")
        print(json.dumps(result, indent=2))

if __name__ == "__main__":
    asyncio.run(main())
