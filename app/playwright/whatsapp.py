import asyncio
import traceback
from playwright.async_api import Page, TimeoutError as PlaywrightTimeoutError
from app.exceptions.whatsapp_exception import WhatsAppError
from typing import Callable, List, Awaitable, Union, Dict, Any
from app.config.logging import get_logger

logger = get_logger(__name__)


async def open_chat(page: Page, name: str, timeout: int = 30000) -> bool:
    """
    Open a chat with the specified contact name

    Args:
        page: Playwright page instance
        name: Contact name to search for
        timeout: Maximum time to wait in milliseconds

    Returns:
        bool: True if chat opened successfully

    Raises:
        WhatsAppError: If chat cannot be opened
    """
    if not name or not name.strip():
        raise WhatsAppError("Contact name cannot be empty")

    try:
        # Wait for search box to be available
        search_box = page.locator("div[contenteditable='true'][data-tab='3']")
        await search_box.wait_for(state="visible", timeout=timeout)

        # IMPORTANT: Clear any previous search first
        await search_box.click()
        await search_box.fill("")  # Clear
        await page.wait_for_timeout(500)  # Wait for UI to update

        # Type contact name
        await search_box.fill(name)
        await search_box.press("Enter")

        # Wait for contact to appear and click it
        # Use .first to handle multiple matches (strict mode violation fix)
        contact_selector = f'span[title="{name}"]'
        contact = page.locator(contact_selector).first  # ← FIX: Use .first
        await contact.wait_for(state="visible", timeout=timeout)
        await contact.click()

        # Verify chat is open by checking for message input
        message_input = page.locator("div[contenteditable='true'][data-tab='10']")
        await message_input.wait_for(state="visible", timeout=timeout)

        logger.info(f"Successfully opened chat with {name}")
        return True

    except PlaywrightTimeoutError as e:
        logger.error(f"Timeout while opening chat with {name}: {e}")
        raise WhatsAppError(f"Could not find contact '{name}' within timeout period")
    except Exception as e:
        logger.error(f"Error opening chat with {name}: {e}")
        raise WhatsAppError(f"Failed to open chat: {str(e)}")


async def send_text(page: Page, text: str, timeout: int = 30000) -> bool:
    """
    Send text message in the current chat

    Args:
        page: Playwright page instance
        text: Message text to send
        timeout: Maximum time to wait in milliseconds

    Returns:
        bool: True if message sent successfully

    Raises:
        WhatsAppError: If message cannot be sent
    """
    if not text or not text.strip():
        raise WhatsAppError("Message text cannot be empty")

    try:
        # Wait for message input box
        message_box = page.locator("div[contenteditable='true'][data-tab='10']")
        await message_box.wait_for(state="visible", timeout=timeout)

        # Type and send message
        await message_box.fill(text)
        await message_box.press("Enter")

        # Small delay to ensure message is sent
        await page.wait_for_timeout(1000)

        logger.info(f"Message sent successfully: {text[:50]}...")
        return True

    except PlaywrightTimeoutError as e:
        logger.error(f"Timeout while sending message: {e}")
        raise WhatsAppError("Message input not available or send failed")
    except Exception as e:
        logger.error(f"Error sending message: {e}")
        raise WhatsAppError(f"Failed to send message: {str(e)}")


async def send_message(
    page: Page, contact: str, text: str, timeout: int = 30000
) -> bool:
    """
    Complete workflow to send a message to a contact

    Args:
        page: Playwright page instance
        contact: Contact name
        text: Message text
        timeout: Maximum time to wait in milliseconds

    Returns:
        bool: True if message sent successfully
    """
    try:
        await open_chat(page, contact, timeout)
        await send_text(page, text, timeout)
        logger.info(f"Message sent to {contact}: {text[:50]}...")
        return True
    except Exception as e:
        logger.error(f"Failed to send message to {contact}: {e}")
        raise WhatsAppError(f"Failed to send message: {str(e)}")

    """Create a wrapper for the message callback with error handling"""

    def message_handler(message_data: dict | None):
        try:
            # Validate message data
            if not isinstance(message_data, dict):
                logger.warning(f"Invalid message data received: {message_data}")
                return

            # Log the received message
            logger.info(
                f"New WhatsApp message received: {message_data.get('text', '')[:50]}..."
            )

            # Call the user callback (handle both async and sync)
            if asyncio.iscoroutinefunction(callback):
                # Run async callback in event loop
                asyncio.create_task(callback(message_data))
            else:
                # Call sync callback directly
                callback(message_data)

        except Exception as e:
            logger.error(f"Error in message callback: {e}")

    return message_handler


async def read_chat(page: Page, contact: str, limit: int = 50) -> Dict[str, Any]:
    """
    Read chat messages from a WhatsApp contact.

    Args:
        page: Playwright page instance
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
    try:
        logger.info(f"Reading chat with {contact}")

        # Search for the contact
        logger.info(f"Searching for contact: {contact}")
        search_box = page.locator('div[contenteditable="true"][data-tab="3"]').first

        # Clear and type contact name
        await search_box.click()
        await search_box.fill("")
        await search_box.type(contact, delay=100)

        # Wait for search results
        await page.wait_for_timeout(2000)

        # Click on the first result (the contact)
        contact_result = page.locator(f'span[title="{contact}"]').first

        try:
            await contact_result.click(timeout=5000)
            logger.info(f"Opened chat with {contact}")
        except Exception as e:
            logger.error(f"Could not find contact {contact}: {e}")
            return {
                "success": False,
                "contact": contact,
                "messages": [],
                "message_count": 0,
                "message": f"Contact '{contact}' not found. Make sure the name is exact.",
                "error": "CONTACT_NOT_FOUND",
            }

        # Wait for chat to load
        await page.wait_for_timeout(2000)

        # Get all message elements
        # WhatsApp messages are in divs with specific classes
        message_selectors = [
            "div.message-in",  # Incoming messages
            "div.message-out",  # Outgoing messages
        ]

        # Try to get messages using different selectors
        messages = []

        # Get all message bubbles
        message_bubbles = await page.locator('div[class*="message"]').all()

        logger.info(f"Found {len(message_bubbles)} message elements")

        # Extract message data
        for bubble in message_bubbles[:limit]:
            try:
                # Determine if outgoing or incoming
                classes = await bubble.get_attribute("class") or ""

                # WhatsApp uses specific classes for message direction
                # Outgoing messages have "message-out" in their class
                # Incoming messages have "message-in" in their class
                is_outgoing = "message-out" in classes

                # Debug: Log the classes to see what we're detecting
                logger.debug(
                    f"Message classes: {classes[:100]}... | is_outgoing: {is_outgoing}"
                )

                # Try multiple selectors for message text
                text = ""

                # Try selector 1: span.selectable-text
                text_element = bubble.locator("span.selectable-text").first
                if await text_element.count() > 0:
                    text = await text_element.inner_text()

                # Try selector 2: div.copyable-text span
                if not text:
                    text_element = bubble.locator("div.copyable-text span").first
                    if await text_element.count() > 0:
                        text = await text_element.inner_text()

                # Try selector 3: Just get all text from the bubble
                if not text:
                    # Get all span elements and concatenate
                    spans = await bubble.locator("span").all()
                    texts = []
                    for span in spans:
                        span_text = await span.inner_text()
                        if span_text and len(span_text.strip()) > 0:
                            texts.append(span_text.strip())
                    if texts:
                        text = " ".join(texts)

                # Get time
                time_element = bubble.locator('div[class*="copyable-text"]').first
                time_attr = (
                    await time_element.get_attribute("data-pre-plain-text")
                    if await time_element.count() > 0
                    else ""
                )

                # Parse time from attribute like "[10:30 AM, 1/11/2026] Contact Name: "
                time_str = ""
                date_str = ""
                if time_attr:
                    import re

                    time_match = re.search(r"\[(.*?)\]", time_attr)
                    if time_match:
                        time_date = time_match.group(1)
                        parts = time_date.split(", ")
                        if len(parts) >= 2:
                            time_str = parts[0]
                            date_str = parts[1] if len(parts) > 1 else ""

                if text:  # Only add if there's actual text
                    messages.append(
                        {
                            "sender": "me" if is_outgoing else contact,
                            "text": text.strip(),
                            "time": time_str,
                            "date": date_str,
                            "is_outgoing": is_outgoing,
                        }
                    )
                else:
                    # Log when we can't extract text
                    logger.debug(
                        f"Could not extract text from message bubble with classes: {classes}"
                    )

            except Exception as e:
                logger.warning(f"Error parsing message: {e}")
                continue

        logger.info(f"Successfully read {len(messages)} messages from {contact}")

        return {
            "success": True,
            "contact": contact,
            "messages": messages,
            "message_count": len(messages),
            "message": f"Successfully read {len(messages)} messages from {contact}",
        }

    except Exception as e:
        logger.error(
            f"Error reading chat with {contact}: {e}\n{traceback.format_exc()}"
        )
        return {
            "success": False,
            "contact": contact,
            "messages": [],
            "message_count": 0,
            "message": f"Failed to read chat: {str(e)}",
            "error": str(e),
        }
