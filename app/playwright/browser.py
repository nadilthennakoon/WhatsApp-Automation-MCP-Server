import os
import logging
import traceback
import asyncio
import base64
from typing import Optional, Dict, Any
from playwright.async_api import async_playwright, BrowserContext, Page
from app.config.logging import get_logger

logger = get_logger(__name__)


class BrowserManager:
    """
    Async browser manager for WhatsApp automation using Playwright.
    Runs in headless mode with QR code extraction for MCP server architecture.
    """

    def __init__(self, storage_path: str = None, headless: bool = True):
        self.storage_path = storage_path or os.getenv(
            "WHATSAPP_STORAGE_PATH", "storage/sessions"
        )
        # Force headless mode for production MCP server
        self.headless = True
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
                args=[
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-dev-shm-usage",
                    "--disable-blink-features=AutomationControlled",  # Hide automation
                    "--disable-web-security",
                    "--disable-features=IsolateOrigins,site-per-process",
                ],
                # Use a real Chrome user agent to avoid detection
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                viewport={"width": 1280, "height": 720},
                ignore_https_errors=True,
            )

            if not self._context.pages:
                self._page = await self._context.new_page()
            else:
                self._page = self._context.pages[0]

            await self._page.goto(
                "https://web.whatsapp.com",
                wait_until="networkidle",  # Wait for network to be idle
                timeout=60000,  # Give it 60 seconds
            )

            # Wait for WhatsApp page to load
            # In headless mode, WhatsApp needs extra time to render
            logger.info("Waiting for WhatsApp to fully load...")
            await asyncio.sleep(10)  # Increased from 8 to 10 seconds

            logger.info("WhatsApp page initialized successfully")
            return self._page

        except Exception as e:
            logger.error(
                f"Failed to initialize WhatsApp page: {e}\n{traceback.format_exc()}"
            )
            await self.cleanup()
            raise

    async def is_authenticated(self) -> bool:
        """Check if WhatsApp is already authenticated"""
        try:
            if not self._page:
                return False

            # Look for QR code canvas - if present, not authenticated
            qr_selector = "canvas[aria-label='Scan this QR code to link a device!']"
            qr_count = await self._page.locator(qr_selector).count()

            if qr_count > 0:
                logger.info("QR code detected - authentication required")
                return False

            # Check for main chat interface
            chat_selector = "div[contenteditable='true'][data-tab='3']"
            chat_count = await self._page.locator(chat_selector).count()

            if chat_count > 0:
                logger.info("Authenticated - chat interface detected")
                return True

            # Additional check for side panel (chat list)
            side_selector = "#side"
            side_count = await self._page.locator(side_selector).count()

            authenticated = side_count > 0
            logger.info(f"Authentication status: {authenticated}")
            return authenticated

        except Exception as e:
            logger.error(f"Error checking authentication: {e}")
            return False

    async def get_qr_code(self) -> Optional[str]:
        """
        Extract QR code by taking a screenshot of the canvas element.

        Returns:
            Base64 encoded PNG image string, or None if no QR code present
        """
        try:
            if not self._page:
                logger.warning("No page available to extract QR code")
                return None

            # Locate QR code canvas element and wait for it to appear
            qr_selector = "canvas[aria-label='Scan this QR code to link a device!']"

            # Wait for canvas to appear (up to 30 seconds)
            # This is crucial for headless mode where rendering can take longer
            logger.info("Waiting for QR code canvas to appear...")
            try:
                await self._page.wait_for_selector(qr_selector, timeout=30000)
                logger.info("QR code canvas found!")
            except Exception as e:
                logger.info(f"QR code canvas not found - possibly authenticated: {e}")
                return None

            qr_locator = self._page.locator(qr_selector).first

            # Take screenshot of QR code canvas
            logger.info("Extracting QR code via canvas screenshot...")
            qr_image_bytes = await qr_locator.screenshot(type="png")
            qr_base64 = base64.b64encode(qr_image_bytes).decode("utf-8")

            logger.info(f"QR code extracted successfully ({len(qr_base64)} chars)")
            return qr_base64

        except Exception as e:
            logger.error(f"Failed to extract QR code: {e}\n{traceback.format_exc()}")
            return None

    async def check_auth_status(self) -> Dict[str, Any]:
        """
        Check authentication status and return QR code if needed.

        Returns:
            dict: {
                'authenticated': bool,
                'qr_code': Optional[str],  # base64 PNG if not authenticated
                'message': str
            }
        """
        try:
            # Ensure page is initialized
            if not self._page:
                await self.get_page()

            authenticated = await self.is_authenticated()

            if authenticated:
                return {
                    "authenticated": True,
                    "qr_code": None,
                    "message": "WhatsApp is authenticated and ready",
                }

            # Not authenticated - get QR code
            qr_code = await self.get_qr_code()

            if qr_code:
                return {
                    "authenticated": False,
                    "qr_code": qr_code,
                    "message": "Scan QR code to authenticate WhatsApp",
                }
            else:
                return {
                    "authenticated": False,
                    "qr_code": None,
                    "message": "Waiting for QR code to appear...",
                }

        except Exception as e:
            logger.error(f"Error checking auth status: {e}\n{traceback.format_exc()}")
            return {
                "authenticated": False,
                "qr_code": None,
                "message": f"Error checking authentication: {str(e)}",
                "error": str(e),
            }

    async def wait_for_authentication(self, timeout: int = 300) -> Dict[str, Any]:
        """
        Poll for authentication completion with timeout.

        Args:
            timeout: Maximum seconds to wait for authentication

        Returns:
            dict: Authentication result with status
        """
        start_time = asyncio.get_event_loop().time()
        poll_interval = 2  # Check every 2 seconds

        logger.info(f"Waiting for authentication (timeout: {timeout}s)...")

        try:
            while (asyncio.get_event_loop().time() - start_time) < timeout:
                if await self.is_authenticated():
                    logger.info("Authentication successful!")
                    return {
                        "authenticated": True,
                        "message": "WhatsApp authenticated successfully",
                        "elapsed_time": round(
                            asyncio.get_event_loop().time() - start_time, 2
                        ),
                    }

                await asyncio.sleep(poll_interval)

            # Timeout reached
            logger.warning(f"Authentication timeout after {timeout}s")
            return {
                "authenticated": False,
                "message": f"Authentication timeout after {timeout} seconds",
                "timeout": True,
            }

        except Exception as e:
            logger.error(
                f"Error during authentication wait: {e}\n{traceback.format_exc()}"
            )
            return {
                "authenticated": False,
                "message": f"Error during authentication: {str(e)}",
                "error": str(e),
            }

    async def watch_qr_refresh(
        self, callback=None, max_duration: int = 300
    ) -> Dict[str, Any]:
        """
        Watch for QR code refreshes and call callback when QR updates.

        WhatsApp rotates QR codes every ~20 seconds. This method monitors
        the internal store and detects when the QR changes.

        Args:
            callback: Optional async function to call with new QR code
            max_duration: Maximum seconds to watch (default: 300)

        Returns:
            dict: Result with authentication status or timeout

        Example:
            async def on_qr_update(qr_code):
                print(f"New QR: {qr_code[:50]}...")

            result = await watch_qr_refresh(callback=on_qr_update)
        """
        start_time = asyncio.get_event_loop().time()
        last_qr = None
        refresh_count = 0

        logger.info(f"Starting QR refresh watcher (max duration: {max_duration}s)")

        try:
            while (asyncio.get_event_loop().time() - start_time) < max_duration:
                # Check if authenticated (stops watching)
                if await self.is_authenticated():
                    logger.info(
                        f"Authenticated during QR watch (after {refresh_count} refreshes)"
                    )
                    return {
                        "authenticated": True,
                        "message": "WhatsApp authenticated successfully",
                        "refresh_count": refresh_count,
                        "elapsed_time": round(
                            asyncio.get_event_loop().time() - start_time, 2
                        ),
                    }

                # Get current QR
                qr_code = await self.get_qr_code()

                # Check if QR changed
                if qr_code and qr_code != last_qr:
                    refresh_count += 1
                    logger.info(f"QR code refreshed (count: {refresh_count})")

                    # Call callback if provided
                    if callback:
                        try:
                            if asyncio.iscoroutinefunction(callback):
                                await callback(qr_code)
                            else:
                                callback(qr_code)
                        except Exception as e:
                            logger.error(f"Error in QR callback: {e}")

                    last_qr = qr_code

                # Wait 3 seconds before checking again
                await asyncio.sleep(3)

            # Timeout reached
            logger.warning(
                f"QR watch timeout after {max_duration}s ({refresh_count} refreshes)"
            )
            return {
                "authenticated": False,
                "message": f"Timeout after {max_duration} seconds",
                "timeout": True,
                "refresh_count": refresh_count,
            }

        except Exception as e:
            logger.error(f"Error during QR watch: {e}\n{traceback.format_exc()}")
            return {
                "authenticated": False,
                "message": f"Error during QR watch: {str(e)}",
                "error": str(e),
                "refresh_count": refresh_count,
            }

    async def cleanup(self):
        """Clean up browser resources"""
        try:
            if self._context:
                await self._context.close()
            if self._playwright:
                await self._playwright.stop()
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
        finally:
            self._page = None
            self._context = None
            self._playwright = None


# Singleton instance for backward compatibility
_browser_manager = BrowserManager()


async def get_page() -> Page:
    """Backward compatible async function"""
    return await _browser_manager.get_page()


async def check_auth_status() -> Dict[str, Any]:
    """Check authentication status and get QR code if needed"""
    return await _browser_manager.check_auth_status()


async def wait_for_authentication(timeout: int = 300) -> Dict[str, Any]:
    """Wait for authentication to complete"""
    return await _browser_manager.wait_for_authentication(timeout)


async def cleanup_browser() -> Dict[str, Any]:
    """
    Close browser and clean up resources.

    Returns:
        dict: {
            'success': bool,
            'message': str
        }
    """
    try:
        await _browser_manager.cleanup()
        logger.info("Browser cleaned up successfully")
        return {
            "success": True,
            "message": "Browser closed and resources cleaned up successfully",
        }
    except Exception as e:
        logger.error(f"Error during browser cleanup: {e}")
        return {
            "success": False,
            "message": f"Error closing browser: {str(e)}",
            "error": str(e),
        }
