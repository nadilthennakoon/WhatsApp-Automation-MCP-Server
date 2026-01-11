import logging
import asyncio
from playwright.async_api import Page, TimeoutError as PlaywrightTimeoutError
from app.exceptions.whatsapp_exception import WhatsAppError
from typing import Callable, List, Awaitable, Union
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

        # Clear search and type contact name
        await search_box.clear()
        await search_box.fill(name)
        await search_box.press("Enter")

        # Wait for contact to appear and click it
        contact_selector = f'span[title="{name}"]'
        contact = page.locator(contact_selector)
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

        # Wait for message to appear in chat (confirmation)
        message_sent = page.locator(f"span:has-text('{text}')").first
        await message_sent.wait_for(state="visible", timeout=5000)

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
        raise


async def watch_inbox(
    page: Page,
    callback: Union[Callable[[dict], Awaitable[None]], Callable[[dict], None]],
    timeout: int = 30000,
) -> bool:
    """
    Watch WhatsApp inbox for new messages and trigger callback when received.

    Args:
        page: Playwright page instance
        callback: Async or sync function to call when new message is received
        timeout: Maximum time to wait for setup in milliseconds

    Returns:
        bool: True if inbox watching started successfully

    Raises:
        WhatsAppError: If inbox watching cannot be started
    """
    if not callable(callback):
        raise WhatsAppError("Callback must be a callable function")

    try:
        # Wait for WhatsApp to be fully loaded
        await page.wait_for_selector(
            "div[contenteditable='true'][data-tab='10']", timeout=timeout
        )

        # Expose callback function to page context
        await page.expose_function(
            "onNewWhatsappMessage", _create_message_handler(callback)
        )

        # Inject improved message watching script
        monitoring_script = """
        (() => {
            // Track processed messages to avoid duplicates
            const processedMessages = new Set();
            let messageCounter = 0;
            
            // Function to check if element is a new message
            function isNewMessage(element) {
                try {
                    // Check for message content elements
                    if (!element || !element.innerText) return false;
                    
                    const text = element.innerText.trim();
                    if (text.length < 2) return false;
                    
                    // Check if it's in a message container
                    const messageContainer = element.closest('[data-id]') || 
                                          element.closest('.message-in') || 
                                          element.closest('.message-out');
                    
                    if (!messageContainer) return false;
                    
                    // Generate unique message ID
                    const messageId = messageContainer.getAttribute('data-id') || 
                                    `${text.substring(0, 20)}_${Date.now()}`;
                    
                    // Check if already processed
                    if (processedMessages.has(messageId)) return false;
                    
                    // Mark as processed
                    processedMessages.add(messageId);
                    
                    // Clean up old message IDs (keep last 100)
                    if (processedMessages.size > 100) {
                        const oldIds = Array.from(processedMessages).slice(0, 50);
                        oldIds.forEach(id => processedMessages.delete(id));
                    }
                    
                    return {
                        id: messageId,
                        text: text,
                        timestamp: Date.now(),
                        element: element
                    };
                } catch (error) {
                    console.error('Error checking message:', error);
                    return false;
                }
            }
            
            // Enhanced mutation observer
            const observer = new MutationObserver((mutations) => {
                mutations.forEach((mutation) => {
                    mutation.addedNodes.forEach((node) => {
                        // Check the added node and its children
                        const elementsToCheck = [node];
                        if (node.children) {
                            elementsToCheck.push(...node.children);
                        }
                        
                        elementsToCheck.forEach(element => {
                            const messageInfo = isNewMessage(element);
                            if (messageInfo) {
                                // Extract additional message metadata
                                const messageData = {
                                    id: messageInfo.id,
                                    text: messageInfo.text,
                                    timestamp: messageInfo.timestamp,
                                    sender: extractSender(element),
                                    isOutgoing: isOutgoingMessage(element),
                                    chatName: extractChatName()
                                };
                                
                                // Call the exposed callback
                                window.onNewWhatsappMessage(messageData);
                            }
                        });
                    });
                });
            });
            
            // Helper functions
            function extractSender(messageElement) {
                try {
                    const senderElement = messageElement.closest('.message-in')?.querySelector('.copyable-text');
                    return senderElement?.innerText?.trim() || 'Unknown';
                } catch {
                    return 'Unknown';
                }
            }
            
            function isOutgoingMessage(messageElement) {
                return messageElement.closest('.message-out') !== null;
            }
            
            function extractChatName() {
                try {
                    const chatHeader = document.querySelector('header span[title]');
                    return chatHeader?.title?.trim() || 'Unknown Chat';
                } catch {
                    return 'Unknown Chat';
                }
            }
            
            // Start observing the main content area
            const targetNode = document.querySelector('#main') || document.body;
            observer.observe(targetNode, {
                childList: true,
                subtree: true,
                attributes: false,
                characterData: true
            });
            
            // Log that monitoring has started
            console.log('WhatsApp message monitoring started');
            
            // Return cleanup function
            return () => {
                observer.disconnect();
                console.log('WhatsApp message monitoring stopped');
            };
        })()
        """

        # Add the monitoring script
        await page.add_script_tag(content=monitoring_script)

        # Wait a moment for script to initialize
        await page.wait_for_timeout(1000)

        logger.info("WhatsApp inbox monitoring started successfully")
        return True

    except Exception as e:
        logger.error(f"Failed to start inbox monitoring: {e}")
        raise WhatsAppError(f"Failed to start inbox monitoring: {str(e)}")


def _create_message_handler(
    callback: Union[Callable[[dict], Awaitable[None]], Callable[[dict], None]],
) -> Callable:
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


def list_available_contacts(page: Page) -> List[str]:
    pass


def read_chat(page: Page, chat_name: str) -> List[str]:
    pass
