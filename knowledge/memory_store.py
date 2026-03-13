"""
AI CTO Office — Memory Store (ChromaDB Vector Database)

Each agent has its own isolated collection of domain knowledge.
Supports add, query, count, and clear operations per domain.
"""

from __future__ import annotations

import os
from typing import Optional

from dotenv import load_dotenv

load_dotenv()


class MemoryStore:
    """
    Vector database wrapper using ChromaDB.

    Each agent domain maps to a separate ChromaDB collection:
      - devops → devops_knowledge
      - security → security_knowledge
      - architecture → architecture_knowledge
      - etc.
    """

    def __init__(self, persist_dir: Optional[str] = None, embedding_client=None):
        self.persist_dir = persist_dir or os.getenv("CHROMA_PERSIST_DIR", "./chroma_data")
        self.embedding_client = embedding_client
        self._client = None
        self._initialize()

    def _initialize(self):
        """Initialize ChromaDB persistent client."""
        try:
            import chromadb
            self._client = chromadb.PersistentClient(path=self.persist_dir)
            print(f"[OK] ChromaDB initialized at: {self.persist_dir}")
        except ImportError:
            print(
                "[WARN] ChromaDB not installed.\n"
                "   Install with: pip install chromadb\n"
                "   Knowledge system will operate without memory."
            )
            self._client = None

    def _collection_name(self, domain: str) -> str:
        """Standardize collection names."""
        return f"{domain}_knowledge"

    def _get_or_create_collection(self, domain: str):
        """Get or create a collection for the given domain."""
        if not self._client:
            return None
        return self._client.get_or_create_collection(
            name=self._collection_name(domain),
            metadata={"domain": domain},
        )

    def add_documents(
        self,
        domain: str,
        documents: list[str],
        metadatas: Optional[list[dict]] = None,
        ids: Optional[list[str]] = None,
    ) -> int:
        """
        Add documents to a domain's knowledge collection.

        Args:
            domain: Agent domain (e.g., 'devops', 'security').
            documents: List of text chunks to store.
            metadatas: Optional metadata for each document.
            ids: Optional unique IDs. Auto-generated if not provided.

        Returns:
            Number of documents added.
        """
        collection = self._get_or_create_collection(domain)
        if not collection:
            return 0

        if not ids:
            # Generate deterministic IDs based on domain + index
            existing = collection.count()
            ids = [f"{domain}_{existing + i}" for i in range(len(documents))]

        # Generate embeddings if we have an embedding client
        embeddings = None
        if self.embedding_client:
            embeddings = self.embedding_client.embed(documents)

        kwargs = {
            "documents": documents,
            "ids": ids,
        }
        if metadatas:
            kwargs["metadatas"] = metadatas
        if embeddings is not None:
            kwargs["embeddings"] = embeddings

        collection.add(**kwargs)
        return len(documents)

    def query(
        self,
        collection_name: str,
        query_text: str,
        n_results: int = 5,
    ) -> list[str]:
        """
        Query a domain's knowledge collection for relevant documents.

        Args:
            collection_name: The agent domain to search.
            query_text: The search query.
            n_results: Number of results to return.

        Returns:
            List of relevant document strings.
        """
        collection = self._get_or_create_collection(collection_name)
        if not collection:
            return []

        if collection.count() == 0:
            return []

        # Generate query embedding if we have an embedding client
        query_embedding = None
        if self.embedding_client:
            emb = self.embedding_client.embed([query_text])
            if emb is not None:
                query_embedding = emb[0]

        kwargs = {"n_results": min(n_results, collection.count())}
        if query_embedding is not None:
            kwargs["query_embeddings"] = [query_embedding]
        else:
            kwargs["query_texts"] = [query_text]

        results = collection.query(**kwargs)
        return results.get("documents", [[]])[0]

    def count(self, domain: str) -> int:
        """Return the number of documents in a domain's collection."""
        collection = self._get_or_create_collection(domain)
        if not collection:
            return 0
        return collection.count()

    def list_collections(self) -> list[dict]:
        """List all collections with their document counts."""
        if not self._client:
            return []
        collections = self._client.list_collections()
        return [
            {"name": c.name, "count": c.count()}
            for c in collections
        ]

    def clear(self, domain: Optional[str] = None):
        """
        Clear knowledge from a domain or all domains.

        Args:
            domain: Specific domain to clear. If None, clears all.
        """
        if not self._client:
            return
        if domain:
            try:
                self._client.delete_collection(self._collection_name(domain))
                print(f"[CLEAR] Cleared collection: {domain}")
            except Exception:
                pass
        else:
            for col in self._client.list_collections():
                self._client.delete_collection(col.name)
            print("[CLEAR] All knowledge collections cleared.")

    def get_status(self) -> dict:
        """Return overall memory store status."""
        collections = self.list_collections()
        total_docs = sum(c["count"] for c in collections)
        return {
            "backend": "ChromaDB",
            "persist_dir": self.persist_dir,
            "collections": len(collections),
            "total_documents": total_docs,
            "ready": self._client is not None,
            "details": collections,
        }
