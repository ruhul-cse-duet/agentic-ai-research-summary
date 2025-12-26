from ollama import Client
import time
from config.settings import OLLAMA_MODEL, OLLAMA_HOST, OLLAMA_TIMEOUT, MAX_RETRIES
from utils.logger import setup_logger

logger = setup_logger(__name__)

class OllamaService:
    """Service for interacting with Ollama LLM."""
    
    def __init__(self, host=OLLAMA_HOST):
        """
        Initialize Ollama client.
        
        Args:
            host (str): Ollama server host URL
        """
        try:
            self.client = Client(host=host)
            logger.info(f"Ollama client initialized with host: {host}")
        except Exception as e:
            logger.error(f"Failed to initialize Ollama client: {e}")
            raise ConnectionError(f"Cannot connect to Ollama at {host}. Ensure Ollama is running.")
    
    def check_connection(self):
        """
        Check if Ollama service is reachable.
        
        Returns:
            bool: True if connection is successful, False otherwise
        """
        try:
            # Try to list models as a health check
            self.client.list()
            logger.info("Ollama connection verified")
            return True
        except Exception as e:
            logger.error(f"Ollama connection check failed: {e}")
            return False
    
    def generate(self, prompt, model=OLLAMA_MODEL, temperature=0.3, max_tokens=2000):
        """
        Generate text using Ollama with retry logic and error handling.
        
        Args:
            prompt (str): The prompt to generate from
            model (str): Model name to use
            temperature (float): Temperature for generation
            max_tokens (int): Maximum tokens per chunk
        
        Returns:
            str: Generated text or error message
        """
        if not prompt or not prompt.strip():
            logger.warning("Empty prompt provided")
            return "[Error: Empty prompt provided]"
        
        # Break prompt into chunks to avoid too large single prompt
        chunks = [prompt[i:i+max_tokens] for i in range(0, len(prompt), max_tokens)]
        result_text = ""
        
        logger.info(f"Processing {len(chunks)} chunk(s) with model {model}")
        
        for idx, chunk in enumerate(chunks, 1):
            retry_count = 0
            success = False
            
            while retry_count < MAX_RETRIES and not success:
                try:
                    logger.debug(f"Processing chunk {idx}/{len(chunks)} (attempt {retry_count + 1})")
                    
                    # Call generate with timeout handling
                    resp = self.client.generate(
                        model=model,
                        prompt=chunk,
                        options={"temperature": temperature}
                    )
                    
                    # Extract response
                    if isinstance(resp, dict) and "response" in resp:
                        result_text += resp["response"] + "\n"
                        success = True
                        logger.debug(f"Chunk {idx} processed successfully")
                    else:
                        result_text += str(resp) + "\n"
                        success = True
                        logger.warning(f"Unexpected response format for chunk {idx}")
                    
                    # Small delay between chunks
                    if idx < len(chunks):
                        time.sleep(0.3)
                
                except Exception as e:
                    retry_count += 1
                    logger.warning(f"Error processing chunk {idx} (attempt {retry_count}/{MAX_RETRIES}): {e}")
                    
                    if retry_count < MAX_RETRIES:
                        wait_time = retry_count * 2  # Exponential backoff
                        logger.info(f"Retrying after {wait_time} seconds...")
                        time.sleep(wait_time)
                    else:
                        logger.error(f"Failed to process chunk {idx} after {MAX_RETRIES} attempts")
                        result_text += f"[Error processing chunk {idx}: {str(e)}]\n"
        
        final_result = result_text.strip()
        
        if not final_result:
            logger.error("No content generated")
            return "[Error: No content generated from the model]"
        
        logger.info(f"Generation completed. Output length: {len(final_result)} characters")
        return final_result


# Singleton instance
try:
    ollama_service = OllamaService()
    logger.info("Ollama service initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Ollama service: {e}")
    ollama_service = None


def generate(prompt, model=OLLAMA_MODEL, temperature=0.3):
    """
    Convenience function to generate text.
    
    Args:
        prompt (str): The prompt to generate from
        model (str): Model name to use
        temperature (float): Temperature for generation
    
    Returns:
        str: Generated text or error message
    """
    if ollama_service is None:
        error_msg = "Ollama service not available. Please ensure Ollama is running."
        logger.error(error_msg)
        return f"[Error: {error_msg}]"
    
    try:
        return ollama_service.generate(prompt, model, temperature)
    except Exception as e:
        error_msg = f"Generation failed: {str(e)}"
        logger.error(error_msg)
        return f"[Error: {error_msg}]"
