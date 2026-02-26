import asyncio
from playwright.async_api import async_playwright, Browser, Page

class BrowserEngine:
    def __init__(self, headless: bool = False):
        self.headless = headless
        self.playwright = None
        self.browser: Browser | None = None
        self.page: Page | None = None

    async def start(self) -> Page:
        """Initializes Playwright, launches Chromium, and opens a new page."""
        print("[System] Starting Browser Engine...")
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=self.headless)
        self.page = await self.browser.new_page()
        return self.page

    async def close(self):
        """Safely closes the browser and stops Playwright."""
        print("[System] Closing Browser Engine...")
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()