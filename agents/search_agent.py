from serpapi import GoogleSearch
import time
from config.settings import SERPAPI_KEY, MAX_RETRIES
from utils.logger import setup_logger

logger = setup_logger(__name__)

def search(topic, max_results=5):
    urls = []

    if not SERPAPI_KEY:
        logger.error("SERPAPI_KEY not configured")
        return urls

    retry_count = 0

    while retry_count < MAX_RETRIES:
        try:
            logger.info(f"SerpAPI searching: {topic} (attempt {retry_count + 1})")

            params = {
                "engine": "duckduckgo",   # use Google for stable results
                "q": topic,
                "api_key": SERPAPI_KEY,
            }

            search_client = GoogleSearch(params)
            results = search_client.get_dict()

            # log and check if we have organic_results
            if not results or "organic_results" not in results:
                logger.warning("No organic_results in response")
                return urls

            organic = results["organic_results"]

            for item in organic[:max_results]:
                url = item.get("link") or item.get("url")
                if url:
                    urls.append(url)

            logger.info(f"Found {len(urls)} URLs from SerpAPI")
            return urls

        except Exception as e:
            retry_count += 1
            logger.warning(f"SerpAPI search attempt {retry_count} failed: {e}")
            time.sleep(retry_count * 2)

    return urls
