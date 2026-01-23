import os
from pinecone import Pinecone
from typing import List, Dict, Any

class PineconeMemory:
    def __init__(self):
        api_key = os.getenv("PINECONE_API_KEY")
        if api_key:
            self.pc = Pinecone(api_key=api_key)
            self.index_name = "venture-trends-2026"
            # Check if index exists, if not strictly defined we assume setup
            # In a real app we'd create it here if missing
            self.index = self.pc.Index(self.index_name)
        else:
            self.pc = None
            print("Pinecone API Key missing. Memory disabled.")

    def search_similar_ventures(self, vector: List[float], top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Search for similar ventures in 2026 dataset.
        """
        if not self.pc:
            return []
            
        try:
            results = self.index.query(vector=vector, top_k=top_k, include_metadata=True)
            return [match.metadata for match in results.matches]
        except Exception as e:
            print(f"Pinecone search failed: {e}")
            return []

    def store_finding(self, finding_text: str, finding_type: str):
        # Placeholder for embedding generation and storage
        # Would require an embedding model (e.g. text-embedding-3-small)
        pass
