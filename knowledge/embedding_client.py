"""
AI CTO Office — Embedding Client Abstraction

Generates vector embeddings for knowledge documents.
Default: sentence-transformers (free, local, no API key needed).
Future: OpenAI, Azure OpenAI embeddings.
"""

from __future__ import annotations

import os
from typing import Optional

from dotenv import load_dotenv

load_dotenv()


class EmbeddingClient:
    """
    Embedding provider abstraction.

    Providers:
      - "local" → sentence-transformers, runs on CPU, free (default)
      - "openai" → OpenAI text-embedding-3-small
      - "azure_openai" → Azure OpenAI embeddings
    """

    def __init__(self, provider: Optional[str] = None):
        self.provider = provider or os.getenv("EMBEDDING_PROVIDER", "local")
        self._model = None
        self._client = None
        self._initialize()

    def _initialize(self):
        if self.provider == "local":
            self._init_local()
        elif self.provider == "openai":
            self._init_openai()
        elif self.provider == "azure_openai":
            self._init_azure_openai()
        else:
            print(f"⚠️  Unknown embedding provider: {self.provider}. Using local.")
            self.provider = "local"
            self._init_local()

    def _init_local(self):
        """Initialize local sentence-transformers model."""
        try:
            from sentence_transformers import SentenceTransformer
            model_name = os.getenv("LOCAL_EMBEDDING_MODEL", "all-MiniLM-L6-v2")
            print(f"[*] Loading local embedding model: {model_name}...")
            self._model = SentenceTransformer(model_name)
            print("[OK] Local embedding model loaded.")
        except ImportError:
            print(
                "[WARN] sentence-transformers not installed.\n"
                "   Install with: pip install sentence-transformers\n"
                "   Embeddings will use ChromaDB's built-in default."
            )
            self._model = None

    def _init_openai(self):
        """Initialize OpenAI embeddings (future)."""
        try:
            from openai import OpenAI
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                print("[WARN]  OPENAI_API_KEY not set. Falling back to local embeddings.")
                self.provider = "local"
                self._init_local()
                return
            self._client = OpenAI(api_key=api_key)
            self._model = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
        except ImportError:
            print("[WARN]  OpenAI not installed. Falling back to local embeddings.")
            self.provider = "local"
            self._init_local()

    def _init_azure_openai(self):
        """Initialize Azure OpenAI embeddings (future)."""
        try:
            from openai import AzureOpenAI
            endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
            api_key = os.getenv("AZURE_OPENAI_API_KEY")
            if not endpoint or not api_key:
                print("[WARN]  Azure OpenAI not configured. Falling back to local.")
                self.provider = "local"
                self._init_local()
                return
            self._client = AzureOpenAI(
                azure_endpoint=endpoint,
                api_key=api_key,
                api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-06-01"),
            )
            self._model = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-small")
        except ImportError:
            self.provider = "local"
            self._init_local()

    def embed(self, texts: list[str]) -> list[list[float]]:
        """
        Generate embeddings for a list of texts.

        Args:
            texts: List of text strings to embed.

        Returns:
            List of embedding vectors.
        """
        if self.provider == "local":
            return self._embed_local(texts)
        elif self.provider in ("openai", "azure_openai"):
            return self._embed_openai(texts)
        else:
            return self._embed_local(texts)

    def _embed_local(self, texts: list[str]) -> list[list[float]]:
        """Embed using local sentence-transformers."""
        if self._model is None:
            # Return None to signal ChromaDB should use its default
            return None  # type: ignore
        embeddings = self._model.encode(texts, show_progress_bar=False)
        return embeddings.tolist()

    def _embed_openai(self, texts: list[str]) -> list[list[float]]:
        """Embed using OpenAI / Azure OpenAI."""
        try:
            response = self._client.embeddings.create(
                model=self._model,
                input=texts,
            )
            return [item.embedding for item in response.data]
        except Exception as e:
            print(f"⚠️  Embedding error: {e}. Falling back to local.")
            return self._embed_local(texts)

    def get_info(self) -> dict:
        """Return provider info."""
        return {
            "provider": self.provider,
            "model": (
                str(self._model) if self.provider == "local"
                else self._model or "N/A"
            ),
            "ready": self._model is not None or self._client is not None,
        }
