import logging
from typing import Dict, Any, List
from fastmcp import FastMCP
from app.tools.send_message import send_message

logger = logging.getLogger(__name__)

mcp = FastMCP(
    "WhatsApp Automation MCP Server",
    version="1.0.0",
)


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

        # Call the synchronous send_message function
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