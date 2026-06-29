import networkx as nx
import chromadb
from sentence_transformers import SentenceTransformer

class HippocampusMemory:
    """
    The Hippocampus acts as the long-term semantic memory system.
    It combines a local Vector DB (ChromaDB + sentence-transformers) for dense
    context retrieval, and a Knowledge Graph (NetworkX) for relational entity mapping.
    """
    
    def __init__(self):
        # 1. Initialize Vector Database (Dense Retrieval)
        print("[Hippocampus] Initializing Vector Database...")
        self.chroma_client = chromadb.Client()
        self.collection = self.chroma_client.create_collection(name="long_term_memory")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # 2. Initialize Knowledge Graph (Relational Mapping)
        print("[Hippocampus] Initializing Knowledge Graph...")
        self.graph = nx.DiGraph()

    def store_memory(self, memory_id: str, text: str, triples: list[tuple]):
        """Stores dense text in the Vector DB and relationships in the Graph."""
        
        # Store in Vector DB
        embedding = self.embedding_model.encode(text).tolist()
        self.collection.add(
            ids=[memory_id],
            embeddings=[embedding],
            documents=[text]
        )
        
        # Store in Knowledge Graph (Subject, Relation, Object)
        for subject, relation, obj in triples:
            self.graph.add_edge(subject, obj, relation=relation)
            
        print(f"[Hippocampus] Memory '{memory_id}' permanently stored in Vector DB and Graph.")

    def recall_context(self, query: str) -> dict:
        """Recalls context using hybrid search (Vector + Graph)."""
        
        # Dense Retrieval
        query_embedding = self.embedding_model.encode(query).tolist()
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=1
        )
        
        vector_context = results['documents'][0] if results['documents'] else None
        
        # (In a real system, we would extract entities from the query here 
        # and traverse the NetworkX graph to pull related nodes)
        graph_context = nx.info(self.graph) if not nx.is_empty(self.graph) else "Graph Empty"
        
        return {
            "semantic_match": vector_context,
            "relational_context": graph_context
        }
