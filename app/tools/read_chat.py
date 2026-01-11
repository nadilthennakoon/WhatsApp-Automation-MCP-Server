"""
Read WhatsApp chat messages for a specific contact
"""

import logging
import traceback
from typing import Dict, Any, List
from app.playwright.browser import _browser_manager
from app.playwright.whatsapp import read_chat as whatsapp_read_chat

logger = logging.getLogger(__name__)


async def read_chat(contact: str, limit: int = 50) -> Dict[str, Any]:
    """
    Read chat messages from a WhatsApp contact.

    Args:
        contact: Contact name to read messages from
        limit: Maximum number of messages to retrieve (default: 50)

    Returns:
        dict: {
            'success': bool,
            'contact': str,
            'messages': List[dict],  # List of message objects
            'message_count': int,
            'message': str
        }

    Message object format:
        {
            'sender': str,  # 'me' or contact name
            'text': str,
            'time': str,  # Time string (e.g., "10:30 AM")
            'date': str,  # Date if available
            'is_outgoing': bool  # True if sent by user
        }
    """

    if not contact or not contact.strip():
        return {
            "success": False,
            "contact": contact,
            "messages": [],
            "message_count": 0,
            "message": "Contact name cannot be empty",
            "error": "INVALID_CONTACT",
        }

    page = await _browser_manager.get_page()
    return await whatsapp_read_chat(page, contact, limit)
