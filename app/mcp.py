"""
WhatsApp MCP Server
Provides WhatsApp automation tools through MCP protocol
"""

import asyncio
import sys
import webbrowser
from pathlib import Path
from fastmcp import FastMCP
from mcp.server.stdio import stdio_server
from typing import Dict, Any

from app.tools.auth import check_auth_status, wait_for_auth
from app.tools.send_message import send_message
from app.utils.qr_code_page import create_qr_code_page
from app.config.logging import get_logger

# Create MCP server instance
mcp = FastMCP("WhatsApp Automation")

logger = get_logger(__name__)


@mcp.tool(
    name="check_whatsapp_auth",
    description="Check WhatsApp authentication status. If not authenticated, opens a browser window with QR code for scanning.",
)
async def check_whatsapp_auth() -> Dict[str, Any]:
    """
    Check WhatsApp authentication status and display QR code in browser if needed.

    If not authenticated, automatically:
    1. Generates an HTML page with the QR code
    2. Opens it in the default browser
    3. User can scan directly from their screen

    Returns:
        dict: {
            'authenticated': bool,
            'qr_url': str (path to HTML file if QR shown),
            'message': str
        }
    """
    try:
        result = await check_auth_status()

        # If QR code is present, create HTML page and open in browser
        if not result.get("authenticated") and result.get("qr_code"):
            try:
                qr_base64 = result["qr_code"]

                # Create beautiful HTML page with embedded QR code
                html_content = create_qr_code_page(qr_base64)

                # Save HTML file
                html_file = Path("storage/pages/whatsapp_qr.html")
                with open(html_file, "w", encoding="utf-8") as f:
                    f.write(html_content)

                # Open in browser
                file_url = html_file.absolute().as_uri()
                webbrowser.open(file_url)

                # Update result
                result["qr_url"] = file_url
                result["message"] = (
                    f"✅ QR code opened in your browser! Please scan it with WhatsApp on your phone."
                )

                # Remove the base64 from response to keep it clean
                del result["qr_code"]

            except Exception as e:
                result["message"] = (
                    f"{result.get('message', '')} ⚠️ Could not open QR in browser: {e}"
                )

        return result

    except Exception as e:
        return {
            "authenticated": False,
            "message": f"Error checking authentication: {str(e)}",
            "error": str(e),
        }


@mcp.tool(
    name="wait_for_whatsapp_auth",
    description="Wait for WhatsApp authentication to complete after QR scan",
)
async def wait_for_whatsapp_auth(timeout: int = 300) -> Dict[str, Any]:
    """
    Poll and wait for WhatsApp authentication to complete.

    Args:
        timeout: Maximum seconds to wait (default: 300)

    Returns:
        dict: {
            'authenticated': bool - Whether authentication succeeded
            'message': str - Result message
            'elapsed_time': float - Seconds taken (if successful)
        }

    Example:
        >>> # First check auth and show QR
        >>> auth_check = await check_whatsapp_auth()
        >>> if not auth_check['authenticated']:
        >>>     # Show QR to user, then wait
        >>>     result = await wait_for_whatsapp_auth(timeout=120)
    """
    try:
        logger.info(f"MCP: Waiting for authentication (timeout: {timeout}s)")
        result = await wait_for_auth(timeout)

        if result.get("authenticated"):
            logger.info("MCP: Authentication completed successfully")
        else:
            logger.warning(f"MCP: Authentication failed - {result.get('message')}")

        return result

    except Exception as e:
        logger.error(f"MCP: Error waiting for authentication: {e}")
        return {"authenticated": False, "message": f"Error: {str(e)}", "error": str(e)}


@mcp.tool(
    name="send_whatsapp_message",
    description="Send a WhatsApp message to a contact",
)
async def send_whatsapp_message(
    contact: str, message: str, timeout: int = 30000
) -> Dict[str, Any]:
    """
    Send a WhatsApp message to a contact.

    Args:
        contact: Contact name to send message to
        message: Message text to send
        timeout: Maximum time to wait for operations in milliseconds (default: 30000)

    Returns:
        dict: Result containing success status, message, and metadata

    Raises:
        ValueError: If contact or message is invalid

    Example:
        >>> result = await send_whatsapp_message("John", "Hello there!")
        >>> print(result)
        {'success': True, 'message': 'Message sent successfully to John', ...}
    """
    try:
        # Input validation
        if not contact or not contact.strip():
            raise ValueError("Contact name cannot be empty")

        if not message or not message.strip():
            raise ValueError("Message text cannot be empty")

        # Log the operation
        logger.info(f"Attempting to send WhatsApp message to {contact}")

        result = await send_message(contact.strip(), message.strip(), timeout)

        # Log the result
        if result["success"]:
            logger.info(f"Successfully sent message to {contact}")
        else:
            logger.error(
                f"Failed to send message to {contact}: {result.get('message', 'Unknown error')}"
            )

        return result

    except ValueError as e:
        logger.error(f"Validation error: {e}")
        return {"success": False, "error": "VALIDATION_ERROR", "message": str(e)}
    except Exception as e:
        logger.error(f"Unexpected error in send_whatsapp_message: {e}")
        return {
            "success": False,
            "error": "UNEXPECTED_ERROR",
            "message": f"Unexpected error: {str(e)}",
        }
