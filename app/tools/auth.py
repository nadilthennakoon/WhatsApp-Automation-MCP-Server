from typing import Dict, Any
from app.playwright.browser import check_auth_status as check_browser_auth_status
from app.playwright.browser import wait_for_authentication as wait_browser_auth
from app.config.logging import get_logger

logger = get_logger(__name__)


async def check_auth_status() -> Dict[str, Any]:
    """
    Check WhatsApp authentication status and get QR code if needed.

    This function checks if WhatsApp Web is authenticated. If not authenticated,
    it returns a base64-encoded QR code that can be displayed to the user.

    Returns:
        dict: Authentication status result containing:
            - authenticated (bool): Whether WhatsApp is authenticated
            - qr_code (str|None): Base64 PNG image of QR code if authentication needed
            - message (str): Status message

    Example:
        >>> result = await check_auth_status()
        >>> if not result['authenticated'] and result['qr_code']:
        >>>     print(f"Scan this QR: data:image/png;base64,{result['qr_code']}")
    """
    try:
        logger.info("Checking WhatsApp authentication status...")
        result = await check_browser_auth_status()

        if result.get("authenticated"):
            logger.info("WhatsApp is authenticated")
        elif result.get("qr_code"):
            qr_len = len(result["qr_code"])
            logger.info(f"QR code available for scanning ({qr_len} chars)")

        return result

    except Exception as e:
        logger.error(f"Error checking authentication status: {e}")
        return {
            "authenticated": False,
            "qr_code": None,
            "message": f"Error checking authentication: {str(e)}",
            "error": str(e),
        }


async def wait_for_auth(timeout: int = 300) -> Dict[str, Any]:
    """
    Wait for WhatsApp authentication to complete.

    This function polls the authentication status until the user scans the QR code
    and authentication is complete, or until the timeout is reached.

    Args:
        timeout: Maximum seconds to wait for authentication (default: 300)

    Returns:
        dict: Authentication result containing:
            - authenticated (bool): Whether authentication succeeded
            - message (str): Result message
            - elapsed_time (float): Time taken to authenticate (if successful)
            - timeout (bool): Whether operation timed out

    Example:
        >>> result = await wait_for_auth(timeout=120)
        >>> if result['authenticated']:
        >>>     print(f"Authenticated in {result['elapsed_time']}s")
    """
    try:
        logger.info(f"Waiting for authentication (timeout: {timeout}s)...")
        result = await wait_browser_auth(timeout)

        if result.get("authenticated"):
            elapsed = result.get("elapsed_time", 0)
            logger.info(f"Authentication successful after {elapsed}s")
        else:
            logger.warning(f"Authentication failed: {result.get('message')}")

        return result

    except Exception as e:
        logger.error(f"Error waiting for authentication: {e}")
        return {
            "authenticated": False,
            "message": f"Error during authentication wait: {str(e)}",
            "error": str(e),
        }
