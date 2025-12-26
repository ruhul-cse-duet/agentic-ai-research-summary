import requests
from bs4 import BeautifulSoup
from newspaper import Article
from config.settings import SCRAPING_TIMEOUT, MAX_RETRIES
from utils.logger import setup_logger
import time

logger = setup_logger(__name__)

def scrape(url, retry_count=0):
    """
    Scrape content from a URL with fallback mechanisms.
    
    Args:
        url (str): URL to scrape
        retry_count (int): Current retry attempt
    
    Returns:
        str: Scraped text content or empty string on failure
    """
    if not url or not url.strip():
        logger.warning("Empty URL provided")
        return ""
    
    # Validate URL format
    if not url.startswith(('http://', 'https://')):
        logger.warning(f"Invalid URL format: {url}")
        return ""
    
    logger.info(f"Scraping URL: {url}")
    
    # Method 1: Try newspaper3k
    try:
        logger.debug("Attempting scrape with newspaper3k")
        article = Article(url)
        article.download()
        article.parse()
        
        if article.text and article.text.strip():
            text_length = len(article.text)
            logger.info(f"Successfully scraped {text_length} characters using newspaper3k")
            return article.text
        else:
            logger.debug("newspaper3k returned empty content, trying fallback")
    
    except Exception as e:
        logger.debug(f"newspaper3k failed: {e}")
    
    # Method 2: Fallback to BeautifulSoup
    try:
        logger.debug("Attempting scrape with BeautifulSoup")
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, timeout=SCRAPING_TIMEOUT, headers=headers)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        
        text = soup.get_text(separator=" ", strip=True)
        
        if text and len(text) > 100:  # Ensure we got meaningful content
            logger.info(f"Successfully scraped {len(text)} characters using BeautifulSoup")
            return text
        else:
            logger.warning(f"Insufficient content scraped from {url}")
    
    except requests.Timeout:
        logger.error(f"Timeout while scraping {url}")
        if retry_count < MAX_RETRIES - 1:
            wait_time = (retry_count + 1) * 2
            logger.info(f"Retrying in {wait_time} seconds...")
            time.sleep(wait_time)
            return scrape(url, retry_count + 1)
    
    except requests.RequestException as e:
        logger.error(f"Request error while scraping {url}: {e}")
    
    except Exception as e:
        logger.error(f"Unexpected error while scraping {url}: {e}")
    
    logger.warning(f"Failed to scrape content from {url}")
    return ""
