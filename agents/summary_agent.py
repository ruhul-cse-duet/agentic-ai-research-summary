from services.llm_service import generate
from config.settings import OLLAMA_MODEL
from utils.logger import setup_logger

logger = setup_logger(__name__)

def summarize(rag_results, topic, model=OLLAMA_MODEL):
    """
    Generate a structured research summary from RAG results.
    
    Args:
        rag_results (list): List of (text, source) tuples from RAG
        topic (str): Research topic
        model (str): LLM model to use
    
    Returns:
        str: Generated summary with citations
    """
    if not rag_results:
        logger.warning("No RAG results provided for summarization")
        return "No relevant information found to generate a summary."
    
    if not topic or not topic.strip():
        logger.warning("No topic provided for summarization")
        return "Error: No research topic specified."
    
    try:
        logger.info(f"Generating summary for topic: {topic}")
        
        # Build context with citations
        context = ""
        refs = {}
        
        for i, (text, src) in enumerate(rag_results, start=1):
            # Truncate very long text chunks
            text_chunk = text[:1000] if len(text) > 1000 else text
            context += f"[{i}] {text_chunk}\n\n"
            refs[i] = src
        
        # Create the prompt
        prompt = f"""You are a research assistant. Create a comprehensive research summary on the topic: {topic}

Use ONLY the context provided below. Cite sources using [number] notation where appropriate.

Context:
{context}

Create a well-structured summary with the following sections:
1. Overview - Brief introduction to the topic
2. Key Findings - Main discoveries and insights
3. Challenges - Current obstacles and limitations
4. Future Scope - Potential directions and opportunities

Be concise and factual. Each section should be 2-3 paragraphs.
"""

        # Generate summary
        logger.debug("Calling LLM for summary generation")
        summary = generate(prompt, model=model)
        
        if not summary or summary.startswith("[Error"):
            logger.error("LLM failed to generate valid summary")
            return f"Error generating summary: {summary}"
        
        # Append references
        references = "\n\n=== REFERENCES ===\n"
        for i, url in refs.items():
            references += f"[{i}] {url}\n"
        
        final_output = summary + references
        logger.info(f"Summary generated successfully ({len(final_output)} characters)")
        return final_output
    
    except Exception as e:
        logger.error(f"Error during summarization: {e}")
        return f"Error generating summary: {str(e)}"
