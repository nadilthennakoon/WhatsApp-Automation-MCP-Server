import os
import logging
import traceback
from typing import Optional
from playwright.async_api import async_playwright, BrowserContext, Page

logger = logging.getLogger(__name__)


class BrowserManager:
    """
    Async browser manager for WhatsApp automation using Playwright.
    """

    def __init__(self, storage_path: str = None, headless: bool = True):
        self.storage_path = storage_path or os.getenv(
            "WHATSAPP_STORAGE_PATH", "storage/sessions"
        )
        self.headless = headless
        self._playwright = None
        self._context: Optional[BrowserContext] = None
        self._page: Optional[Page] = None

    async def get_page(self) -> Page:
        """Get or create WhatsApp page with proper error handling"""
        if self._page and not self._page.is_closed():
            if "web.whatsapp.com" not in self._page.url:
                await self._page.goto("https://web.whatsapp.com")
            return self._page

        try:
            self._playwright = await async_playwright().start()
            self._context = await self._playwright.chromium.launch_persistent_context(
                user_data_dir=self.storage_path,
                headless=self.headless,
                args=["--no-sandbox", "--disable-setuid-sandbox"],
            )

            if not self._context.pages:
                self._page = await self._context.new_page()
            else:
                self._page = self._context.pages[0]

            await self._page.goto(
                "https://web.whatsapp.com", wait_until="domcontentloaded"
            )

            # Check if already authenticated
            if not await self._is_authenticated():
                logger.info("WhatsApp authentication required")
                # Non-blocking auth flow for production
                await self._wait_for_authentication()

            return self._page

        except Exception as e:
            logger.error(
                f"Failed to initialize WhatsApp page: {e}\n{traceback.format_exc()}"
            )
            await self.cleanup()
            raise

    async def _is_authenticated(self) -> bool:
        """Check if WhatsApp is already authenticated"""
        try:
            # Look for QR code or login screen
            qr_count = await self._page.locator(
                "canvas[aria-label='Scan this QR code to link a device!']"
            ).count()
            return qr_count == 0
        except:
            return False

    async def _wait_for_authentication(self, timeout: int = 300):
        """Wait for QR code scanning with timeout"""
        try:
            await self._page.wait_for_selector(
                "div[contenteditable='true']", timeout=timeout * 1000
            )
        except Exception as e:
            logger.warning(f"Authentication timeout: {e}")

    async def cleanup(self):
        """Clean up browser resources"""
        if self._context:
            await self._context.close()
        if self._playwright:
            await self._playwright.stop()
        self._page = None
        self._context = None
        self._playwright = None


# Singleton instance for backward compatibility
_browser_manager = BrowserManager()


async def get_page() -> Page:
    """Backward compatible async function"""
    return await _browser_manager.get_page()
