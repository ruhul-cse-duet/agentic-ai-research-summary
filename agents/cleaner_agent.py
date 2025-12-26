import re
from utils.logger import setup_logger

logger = setup_logger(__name__)

def clean_text(text, max_length=50000):
    """
    Clean and normalize scraped text.
    
    Args:
        text (str): Raw text to clean
        max_length (int): Maximum length to truncate to
    
    Returns:
        str: Cleaned text
    """
    if not text:
        logger.warning("Empty text provided for cleaning")
        return ""
    
    try:
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,!?;:()\-\'"]+', '', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        # Truncate if too long
        if len(text) > max_length:
            logger.warning(f"Text truncated from {len(text)} to {max_length} characters")
            text = text[:max_length]
        
        logger.debug(f"Cleaned text: {len(text)} characters")
        return text
    
    except Exception as e:
        logger.error(f"Error cleaning text: {e}")
        return text  # Return original text if cleaning fails
