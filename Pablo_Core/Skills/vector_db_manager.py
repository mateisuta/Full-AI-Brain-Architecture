import os
import thread_context

# NOTE: In production, install chromadb: `pip install chromadb`
try:
    import chromadb
    from chromadb.config import Settings
    HAS_CHROMA = True
except ImportError:
    HAS_CHROMA = False

def _get_vector_client():
    if not HAS_CHROMA:
        raise ImportError("ChromaDB is not installed. Run `pip install chromadb`")
        
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    persist_dir = os.path.join(base_dir, "vector_memory")
    
    client = chromadb.PersistentClient(path=persist_dir)
    return client

def save_vector_memory(category: str, content: str) -> str:
    """
    Saves a dense vector representation of the memory for instantaneous semantic search (RAG).
    """
    if not HAS_CHROMA:
        return "ERROR: ChromaDB is missing. Fallback to SQLite recommended."
        
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    
    try:
        client = _get_vector_client()
        # Get or create a collection per user
        collection = client.get_or_create_collection(name=f"memory_{user_id}")
        
        # In a full implementation, you would use an embedding model here.
        # ChromaDB uses a default sentence-transformer if none is provided.
        doc_id = f"{category}_{os.urandom(4).hex()}"
        
        collection.add(
            documents=[content],
            metadatas=[{"category": category}],
            ids=[doc_id]
        )
        return f"SUCCESS: Memory vectorized and saved under {doc_id}."
    except Exception as e:
        return f"ERROR saving vector memory: {e}"

def semantic_search(query: str, n_results: int = 3) -> str:
    """
    Performs a semantic similarity search across all of Pablo's Long Term Vector Memory.
    """
    if not HAS_CHROMA:
        return "ERROR: ChromaDB is missing."
        
    user_id = getattr(thread_context.local_data, "user_id", "Unknown")
    
    try:
        client = _get_vector_client()
        collection = client.get_collection(name=f"memory_{user_id}")
        
        results = collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        if not results['documents'] or not results['documents'][0]:
            return f"No semantic matches found for '{query}'."
            
        output = f"Top {n_results} Semantic Matches:\n"
        for idx, doc in enumerate(results['documents'][0]):
            meta = results['metadatas'][0][idx]
            output += f"- [{meta['category']}]: {doc}\n"
            
        return output
    except ValueError:
        # Collection doesn't exist yet
        return f"No vector memory initialized for user {user_id}."
    except Exception as e:
        return f"ERROR searching vector memory: {e}"
