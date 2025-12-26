from services.embedding_service import vector_store
from utils.logger import setup_logger

logger = setup_logger(__name__)

def ingest(docs, sources):
    """
    Ingest documents into the vector store.
    
    Args:
        docs (list): List of document texts
        sources (list): List of source URLs
    
    Returns:
        bool: True if successful, False otherwise
    """
    if not docs:
        logger.warning("No documents provided for ingestion")
        return False
    
    if not sources:
        logger.warning("No sources provided for ingestion")
        return False
    
    if len(docs) != len(sources):
        logger.error(f"Mismatch: {len(docs)} docs but {len(sources)} sources")
        return False
    
    if vector_store is None:
        logger.error("Vector store not initialized")
        return False
    
    try:
        logger.info(f"Ingesting {len(docs)} documents")
        vector_store.add(docs, sources)
        logger.info("Documents ingested successfully")
        return True
    
    except Exception as e:
        logger.error(f"Failed to ingest documents: {e}")
        return False

def retrieve(query, k=5):
    """
    Retrieve relevant documents for a query.
    
    Args:
        query (str): Search query
        k (int): Number of documents to retrieve
    
    Returns:
        list: List of (text, source) tuples
    """
    if not query or not query.strip():
        logger.warning("Empty query provided for retrieval")
        return []
    
    if vector_store is None:
        logger.error("Vector store not initialized")
        return []
    
    try:
        logger.info(f"Retrieving top-{k} documents for query: {query[:50]}...")
        results = vector_store.retrieve(query, k)
        logger.info(f"Retrieved {len(results)} documents")
        return results
    
    except Exception as e:
        logger.error(f"Failed to retrieve documents: {e}")
        return []
