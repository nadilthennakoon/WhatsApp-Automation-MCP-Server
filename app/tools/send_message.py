import logging
from app.playwright.whatsapp import send_message as send_whatsapp_message
from app.playwright.browser import get_page
from app.exceptions.whatsapp_exception import WhatsAppError

logger = logging.getLogger(__name__)

async def send_message(contact: str, text: str, timeout: int = 30000) -> dict:
    """
    Send a WhatsApp message to a contact
    
    Args:
        contact: Contact name to send message to
        text: Message text to send
        timeout: Maximum time to wait for operations in milliseconds
        
    Returns:
        dict: Result containing success status and message
        
    Example:
        >>> result = await send_message("John", "Hello there!")
        >>> print(result)
        {'success': True, 'message': 'Message sent successfully to John'}
    """
    try:
        # Validate inputs
        if not contact or not contact.strip():
            return {
                'success': False,
                'error': 'INVALID_CONTACT',
                'message': 'Contact name cannot be empty'
            }
        
        if not text or not text.strip():
            return {
                'success': False,
                'error': 'INVALID_MESSAGE',
                'message': 'Message text cannot be empty'
            }
        
        # Get WhatsApp page instance
        page = await get_page()
        
        # Send message using the improved WhatsApp function
        success = await send_whatsapp_message(page, contact.strip(), text.strip(), timeout)
        
        if success:
            logger.info(f"Message sent successfully to {contact}")
            return {
                'success': True,
                'message': f'Message sent successfully to {contact}',
                'contact': contact,
                'message_length': len(text)
            }
        else:
            return {
                'success': False,
                'error': 'SEND_FAILED',
                'message': 'Failed to send message'
            }
            
    except WhatsAppError as e:
        logger.error(f"WhatsApp error sending message to {contact}: {e}")
        return {
            'success': False,
            'error': 'WHATSAPP_ERROR',
            'message': f'WhatsApp operation failed: {str(e)}'
        }
    except Exception as e:
        logger.error(f"Unexpected error sending message to {contact}: {e}")
        return {
            'success': False,
            'error': 'UNEXPECTED_ERROR',
            'message': f'Unexpected error: {str(e)}'
        }