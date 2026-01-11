from typing import Dict, Any, Callable, Awaitable, Union
from app.playwright.whatsapp import watch_inbox as start_whatsapp_monitoring
from app.playwright.browser import get_page
from app.config.logging import get_logger

logger = get_logger(__name__)


async def watch_inbox(
    callback: Union[Callable[[dict], Awaitable[None]], Callable[[dict], None]],
    timeout: int = 30000,
) -> Dict[str, Any]:
    """
    Watch WhatsApp inbox for new messages and trigger callback when received.

    Args:
        callback: Function to call when new message is received
        timeout: Maximum time to wait for operations in milliseconds

    Returns:
        dict: Result containing success status and message
    """
    try:
        if not callable(callback):
            return {
                "success": False,
                "error": "INVALID_CALLBACK",
                "message": "Callback must be a callable function",
            }

        # Get WhatsApp page instance
        page = await get_page()

        # Start monitoring
        success = await start_whatsapp_monitoring(page, callback, timeout)

        if success:
            logger.info("WhatsApp inbox monitoring started successfully")
            return {"success": True, "message": "Inbox monitoring started successfully"}
        else:
            return {
                "success": False,
                "error": "MONITORING_FAILED",
                "message": "Failed to start inbox monitoring",
            }

    except Exception as e:
        logger.error(f"Error starting inbox monitoring: {e}")
        return {
            "success": False,
            "error": "UNEXPECTED_ERROR",
            "message": f"Unexpected error: {str(e)}",
        }
