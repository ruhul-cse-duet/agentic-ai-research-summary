from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from config.settings import EMBEDDING_MODEL, EMBEDDING_DIMENSION
from utils.logger import setup_logger

logger = setup_logger(__name__)

class EmbeddingService:
    """Service for text embeddings using SentenceTransformers."""
    
    def __init__(self, model_name=EMBEDDING_MODEL):
        """
        Initialize the embedding model.
        
        Args:
            model_name (str): Name of the sentence transformer model
        """
        try:
            logger.info(f"Loading embedding model: {model_name}")
            self.model = SentenceTransformer(model_name, trust_remote_code=False)
            logger.info("Embedding model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise RuntimeError(f"Cannot load embedding model: {e}")
    
    def encode(self, texts, show_progress=False):
        """
        Encode texts into embeddings.
        
        Args:
            texts (list): List of text strings to encode
            show_progress (bool): Whether to show progress bar
        
        Returns:
            numpy.ndarray: Array of embeddings
        """
        if not texts:
            logger.warning("Empty text list provided for encoding")
            return np.array([])
        
        try:
            logger.debug(f"Encoding {len(texts)} text(s)")
            embeddings = self.model.encode(texts, show_progress_bar=show_progress)
            logger.debug(f"Successfully encoded {len(embeddings)} embedding(s)")
            return embeddings
        except Exception as e:
            logger.error(f"Failed to encode texts: {e}")
            raise RuntimeError(f"Encoding failed: {e}")


class VectorStore:
    """FAISS-based vector store for semantic search."""
    
    def __init__(self, dimension=EMBEDDING_DIMENSION):
        """
        Initialize vector store.
        
        Args:
            dimension (int): Dimension of embeddings
        """
        try:
            self.dimension = dimension
            self.index = faiss.IndexFlatL2(dimension)
            self.texts = []
            self.sources = []
            self.embedding_service = EmbeddingService()
            logger.info(f"Vector store initialized with dimension {dimension}")
        except Exception as e:
            logger.error(f"Failed to initialize vector store: {e}")
            raise RuntimeError(f"Vector store initialization failed: {e}")
    
    def add(self, chunks, sources):
        """
        Add text chunks to the vector store.
        
        Args:
            chunks (list): List of text chunks
            sources (list): List of source URLs corresponding to chunks
        """
        if not chunks:
            logger.warning("No chunks provided to add to vector store")
            return
        
        if len(chunks) != len(sources):
            logger.error(f"Mismatch between chunks ({len(chunks)}) and sources ({len(sources)})")
            raise ValueError("Number of chunks and sources must match")
        
        try:
            logger.info(f"Adding {len(chunks)} chunks to vector store")
            embeddings = self.embedding_service.encode(chunks, show_progress=False)
            
            # Convert to float32 for FAISS
            embeddings = np.array(embeddings).astype('float32')
            
            # Add to FAISS index
            self.index.add(embeddings)
            self.texts.extend(chunks)
            self.sources.extend(sources)
            
            logger.info(f"Successfully added {len(chunks)} chunks. Total vectors: {self.index.ntotal}")
        except Exception as e:
            logger.error(f"Failed to add chunks to vector store: {e}")
            raise RuntimeError(f"Failed to add to vector store: {e}")
    
    def retrieve(self, query, k=5):
        """
        Retrieve top-k most similar chunks for a query.
        
        Args:
            query (str): Query text
            k (int): Number of results to retrieve
        
        Returns:
            list: List of tuples (text, source)
        """
        if not query or not query.strip():
            logger.warning("Empty query provided")
            return []
        
        if self.index.ntotal == 0:
            logger.warning("Vector store is empty, cannot retrieve")
            return []
        
        try:
            # Limit k to available vectors
            k = min(k, self.index.ntotal)
            
            logger.debug(f"Retrieving top-{k} results for query")
            q_emb = self.embedding_service.encode([query])
            q_emb = np.array(q_emb).astype('float32')
            
            distances, indices = self.index.search(q_emb, k)
            
            results = []
            for idx in indices[0]:
                if 0 <= idx < len(self.texts):
                    results.append((self.texts[idx], self.sources[idx]))
            
            logger.debug(f"Retrieved {len(results)} results")
            return results
        except Exception as e:
            logger.error(f"Failed to retrieve from vector store: {e}")
            return []
    
    def clear(self):
        """Clear all data from the vector store."""
        try:
            self.index.reset()
            self.texts = []
            self.sources = []
            logger.info("Vector store cleared")
        except Exception as e:
            logger.error(f"Failed to clear vector store: {e}")


# Singleton store
try:
    vector_store = VectorStore()
    logger.info("Global vector store instance created")
except Exception as e:
    logger.error(f"Failed to create vector store instance: {e}")
    vector_store = None
