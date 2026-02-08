from rest_framework.views import exception_handler
from rest_framework import status
import logging

logger = logging.getLogger(__name__)

def custom_exception_handler(exc, context):
    """Custom exception handler for API"""
    response = exception_handler(exc, context)
    
    if response is None:
        logger.exception("Unhandled exception", exc_info=exc)
        return None
    
    # Add error code
    if response.status_code >= 500:
        logger.error(f"Server error: {response.data}")
    
    return response