"""
Planner Agent - Orchestrates the multi-agent research pipeline
"""
from agents import search_agent, scraper_agent, cleaner_agent, rag_agent, summary_agent
from config.settings import OLLAMA_MODEL, MAX_ARTICLES
from utils.logger import setup_logger
import time

logger = setup_logger(__name__)


class PipelineError(Exception):
    """Custom exception for pipeline errors"""
    pass


class PlannerAgent:
    """Orchestrates the multi-agent research pipeline with comprehensive error handling."""
    
    def __init__(self, model=OLLAMA_MODEL):
        """
        Initialize the planner agent.
        
        Args:
            model (str): LLM model to use for generation
            
        Raises:
            ValueError: If model name is invalid
        """
        if not model or not isinstance(model, str):
            raise ValueError("Model name must be a non-empty string")
        
        self.model = model
        logger.info(f"PlannerAgent initialized with model: {model}")
    
    def _validate_topic(self, topic):
        """
        Validate research topic.
        
        Args:
            topic (str): Research topic to validate
            
        Returns:
            tuple: (is_valid, error_message)
        """
        if not topic or not topic.strip():
            return False, "No topic provided"
        
        if len(topic) > 500:
            return False, "Topic too long (max 500 characters)"
        
        if len(topic.strip()) < 3:
            return False, "Topic too short (min 3 characters)"
        
        return True, None
    
    def run(self, topic, timeout=300):
        """
        Execute the complete research pipeline with timeout.
        
        Args:
            topic (str): Research topic
            timeout (int): Maximum execution time in seconds
        
        Returns:
            dict: Results from each pipeline step with status indicators
        """
        start_time = time.time()
        results = {
            "success": False,
            "error": None,
            "execution_time": 0,
            "step_1_urls": [],
            "step_2_scraped": [],
            "step_3_cleaned": [],
            "step_4_retrieved": [],
            "step_5_summary": ""
        }
        
        try:
            # Validate topic
            is_valid, error_msg = self._validate_topic(topic)
            if not is_valid:
                logger.error(f"Topic validation failed: {error_msg}")
                results["error"] = error_msg
                results["step_5_summary"] = f"Error: {error_msg}"
                return results
            
            logger.info(f"Starting research pipeline for topic: '{topic}'")
            
            # Step 1: Search for URLs with timeout check
            if time.time() - start_time > timeout:
                raise TimeoutError("Pipeline execution timeout")
            
            try:
                logger.info("Step 1: Searching for URLs")
                urls = search_agent.search(topic, max_results=MAX_ARTICLES)
                results["step_1_urls"] = urls
                
                if not urls:
                    error_msg = "No URLs found. Please check your SERPAPI_KEY or try a different topic."
                    logger.warning(error_msg)
                    results["error"] = "search_failed"
                    results["step_5_summary"] = error_msg
                    return results
                
                logger.info(f"Found {len(urls)} URLs")
            
            except TimeoutError:
                raise
            except Exception as e:
                error_msg = f"Search failed: {str(e)}"
                logger.error(error_msg, exc_info=True)
                results["error"] = "search_error"
                results["step_5_summary"] = error_msg
                return results
            
            # Step 2: Scrape content from URLs
            if time.time() - start_time > timeout:
                raise TimeoutError("Pipeline execution timeout")
            
            try:
                logger.info("Step 2: Scraping content")
                texts = []
                successful_scrapes = 0
                failed_urls = []
                
                for idx, url in enumerate(urls, 1):
                    if time.time() - start_time > timeout:
                        logger.warning(f"Timeout reached, scraped {successful_scrapes}/{len(urls)} URLs")
                        break
                    
                    logger.debug(f"Scraping URL {idx}/{len(urls)}: {url}")
                    txt = scraper_agent.scrape(url)
                    
                    if txt and len(txt) > 200:
                        texts.append(txt)
                        successful_scrapes += 1
                        logger.debug(f"Successfully scraped {len(txt)} characters")
                    else:
                        failed_urls.append(url)
                        logger.debug(f"Skipped URL (insufficient content): {url}")
                
                results["step_2_scraped"] = texts
                logger.info(f"Scraped {successful_scrapes}/{len(urls)} URLs successfully")
                
                if failed_urls:
                    logger.warning(f"Failed to scrape {len(failed_urls)} URLs")
                
                if not texts:
                    error_msg = "No content could be scraped. URLs might be inaccessible or require authentication."
                    logger.warning(error_msg)
                    results["error"] = "scraping_failed"
                    results["step_5_summary"] = error_msg
                    return results
            
            except TimeoutError:
                raise
            except Exception as e:
                error_msg = f"Scraping failed: {str(e)}"
                logger.error(error_msg, exc_info=True)
                results["error"] = "scraping_error"
                results["step_5_summary"] = error_msg
                return results
            
            # Step 3: Clean the scraped text
            if time.time() - start_time > timeout:
                raise TimeoutError("Pipeline execution timeout")
            
            try:
                logger.info("Step 3: Cleaning scraped text")
                cleaned_texts = []
                
                for idx, text in enumerate(texts, 1):
                    try:
                        cleaned = cleaner_agent.clean_text(text)
                        if cleaned and len(cleaned) > 100:  # Ensure meaningful content
                            cleaned_texts.append(cleaned)
                        else:
                            logger.debug(f"Document {idx} discarded after cleaning (too short)")
                    except Exception as e:
                        logger.warning(f"Failed to clean document {idx}: {e}")
                        continue
                
                results["step_3_cleaned"] = cleaned_texts
                logger.info(f"Cleaned {len(cleaned_texts)}/{len(texts)} documents")
                
                if not cleaned_texts:
                    error_msg = "Text cleaning resulted in no usable content."
                    logger.warning(error_msg)
                    results["error"] = "cleaning_failed"
                    results["step_5_summary"] = error_msg
                    return results
            
            except TimeoutError:
                raise
            except Exception as e:
                error_msg = f"Text cleaning failed: {str(e)}"
                logger.error(error_msg, exc_info=True)
                results["error"] = "cleaning_error"
                results["step_5_summary"] = error_msg
                return results
            
            # Step 4: Ingest into RAG and retrieve relevant chunks
            if time.time() - start_time > timeout:
                raise TimeoutError("Pipeline execution timeout")
            
            try:
                logger.info("Step 4: RAG ingestion and retrieval")
                
                # Ingest documents with source tracking
                relevant_sources = urls[:len(cleaned_texts)]
                success = rag_agent.ingest(cleaned_texts, relevant_sources)
                
                if not success:
                    raise PipelineError("Failed to ingest documents into vector store")
                
                # Retrieve relevant chunks
                retrieved = rag_agent.retrieve(topic, k=min(5, len(cleaned_texts)))
                results["step_4_retrieved"] = retrieved
                
                if not retrieved:
                    error_msg = "No relevant information could be retrieved from the vector store."
                    logger.warning(error_msg)
                    results["error"] = "retrieval_failed"
                    results["step_5_summary"] = error_msg
                    return results
                
                logger.info(f"Retrieved {len(retrieved)} relevant chunks")
            
            except TimeoutError:
                raise
            except Exception as e:
                error_msg = f"RAG processing failed: {str(e)}"
                logger.error(error_msg, exc_info=True)
                results["error"] = "rag_error"
                results["step_5_summary"] = error_msg
                return results
            
            # Step 5: Generate summary
            if time.time() - start_time > timeout:
                raise TimeoutError("Pipeline execution timeout")
            
            try:
                logger.info("Step 5: Generating summary")
                summary = summary_agent.summarize(retrieved, topic, model=self.model)
                
                if not summary or summary.startswith("[Error"):
                    raise PipelineError(f"Summary generation failed: {summary}")
                
                results["step_5_summary"] = summary
                results["summary"] = summary
                results["success"] = True
                
                execution_time = time.time() - start_time
                results["execution_time"] = round(execution_time, 2)
                
                logger.info(f"Research pipeline completed successfully in {execution_time:.2f}s")
                return results
            
            except TimeoutError:
                raise
            except Exception as e:
                error_msg = f"Summary generation failed: {str(e)}"
                logger.error(error_msg, exc_info=True)
                results["error"] = "summary_error"
                results["step_5_summary"] = error_msg
                return results
        
        except TimeoutError:
            execution_time = time.time() - start_time
            error_msg = f"Pipeline timeout after {execution_time:.2f}s"
            logger.error(error_msg)
            results["error"] = "timeout"
            results["execution_time"] = round(execution_time, 2)
            results["step_5_summary"] = f"Error: {error_msg}. Please try a more specific topic."
            return results
        
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"Unexpected pipeline error: {str(e)}"
            logger.error(error_msg, exc_info=True)
            results["error"] = "unexpected_error"
            results["execution_time"] = round(execution_time, 2)
            results["step_5_summary"] = f"Error: {error_msg}"
            return results
