import asyncio
import sys
import os

# Add the parent directory to the path so we can import the runner
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from runners.test_runner import PlaywrightTestRunner

async def test_runner():
    """Test the Playwright test runner"""
    print("🧪 Testing Playwright Test Runner...")
    
    async with PlaywrightTestRunner(headless=True) as runner:
        # Simple test code
        test_code = """
from playwright.async_api import async_playwright

async def test_basic_navigation():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        # Navigate to a test page
        await page.goto("https://httpbin.org/html")
        
        # Check if page loaded
        title = await page.title()
        assert "Herman" in title, f"Expected 'Herman' in title, got '{title}'"
        
        await browser.close()
        print("Test passed!")
"""
        
        result = await runner.run_test(test_code, "basic_navigation_test")
        
        print("📊 Test Result:")
        print(f"Status: {result['status']}")
        print(f"Test Name: {result['test_name']}")
        if result['error']:
            print(f"Error: {result['error']}")
        else:
            print("✅ Test completed successfully")
            
        return result

if __name__ == "__main__":
    result = asyncio.run(test_runner())
    if result['status'] == 'success':
        print("🎉 Test runner verification passed!")
    else:
        print("❌ Test runner verification failed!")
        sys.exit(1)
