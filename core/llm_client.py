"""
AI CTO Office — LLM Client Abstraction

Supports multiple LLM providers with a unified interface.
Current: Ollama (free/local) — no API key required.
Future:  OpenAI, Azure OpenAI, AWS Bedrock (when enabled).
"""

from __future__ import annotations

import os
from typing import Optional

from dotenv import load_dotenv

load_dotenv()


class LLMClient:
    """
    Unified LLM client that abstracts the provider.

    Providers:
        - "ollama"       → Free, local. Requires Ollama running on localhost.
        - "openai"       → Requires OPENAI_API_KEY.
        - "azure_openai" → Requires AZURE_OPENAI_* vars.
        - "bedrock"      → Requires AWS credentials.
        - "template"     → No LLM needed, uses template-based analysis (fallback).
    """

    def __init__(self, provider: Optional[str] = None):
        self.provider = provider or os.getenv("LLM_PROVIDER", "template")
        self._client = None
        self._model = None
        self._initialize()

    def _initialize(self):
        """Initialize the appropriate LLM client."""
        if self.provider == "ollama":
            self._init_ollama()
        elif self.provider == "openai":
            self._init_openai()
        elif self.provider == "azure_openai":
            self._init_azure_openai()
        elif self.provider == "bedrock":
            self._init_bedrock()
        elif self.provider == "template":
            pass  # No initialization needed
        else:
            raise ValueError(f"Unknown LLM provider: {self.provider}")

    def _init_ollama(self):
        """Initialize Ollama client (free, local)."""
        try:
            import ollama as ollama_lib
            self._client = ollama_lib.Client(
                host=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
            )
            self._model = os.getenv("OLLAMA_MODEL", "llama3")
        except ImportError:
            print("[WARN]  Ollama package not installed. Falling back to template mode.")
            print("   Install with: pip install ollama")
            self.provider = "template"

    def _init_openai(self):
        """Initialize OpenAI client (future scaling)."""
        try:
            from openai import OpenAI
            api_key = os.getenv("OPENAI_API_KEY")
            if not api_key:
                print("[WARN]  OPENAI_API_KEY not set. Falling back to template mode.")
                self.provider = "template"
                return
            self._client = OpenAI(api_key=api_key)
            self._model = os.getenv("OPENAI_MODEL", "gpt-4o")
        except ImportError:
            print("[WARN]  OpenAI package not installed. Falling back to template mode.")
            self.provider = "template"

    def _init_azure_openai(self):
        """Initialize Azure OpenAI client (future scaling)."""
        try:
            from openai import AzureOpenAI
            endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
            api_key = os.getenv("AZURE_OPENAI_API_KEY")
            if not endpoint or not api_key:
                print("[WARN]  Azure OpenAI not configured. Falling back to template mode.")
                self.provider = "template"
                return
            self._client = AzureOpenAI(
                azure_endpoint=endpoint,
                api_key=api_key,
                api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-06-01"),
            )
            self._model = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")
        except ImportError:
            print("[WARN]  OpenAI package not installed. Falling back to template mode.")
            self.provider = "template"

    def _init_bedrock(self):
        """Initialize AWS Bedrock client (future scaling)."""
        try:
            import boto3
            region = os.getenv("AWS_REGION", "us-east-1")
            self._client = boto3.client("bedrock-runtime", region_name=region)
            self._model = os.getenv("AWS_BEDROCK_MODEL_ID", "anthropic.claude-3-sonnet-20240229-v1:0")
        except ImportError:
            print("[WARN]  boto3 not installed. Falling back to template mode.")
            self.provider = "template"

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 4096,
    ) -> str:
        """
        Generate a response from the LLM.

        Args:
            system_prompt: The system/role instructions.
            user_prompt: The user/analysis prompt.
            temperature: Creativity level (0.0–1.0).
            max_tokens: Maximum response length.

        Returns:
            The generated text response.
        """
        if self.provider == "template":
            return self._template_response(system_prompt, user_prompt)
        elif self.provider == "ollama":
            return self._generate_ollama(system_prompt, user_prompt, temperature)
        elif self.provider in ("openai", "azure_openai"):
            return self._generate_openai(system_prompt, user_prompt, temperature, max_tokens)
        elif self.provider == "bedrock":
            return self._generate_bedrock(system_prompt, user_prompt, temperature, max_tokens)
        else:
            return self._template_response(system_prompt, user_prompt)

    def _generate_ollama(self, system_prompt: str, user_prompt: str, temperature: float) -> str:
        """Generate via Ollama (local)."""
        try:
            response = self._client.chat(
                model=self._model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                options={"temperature": temperature},
            )
            return response["message"]["content"]
        except Exception as e:
            print(f"[WARN]  Ollama error: {e}. Falling back to template.")
            return self._template_response(system_prompt, user_prompt)

    def _generate_openai(self, system_prompt: str, user_prompt: str, temperature: float, max_tokens: int) -> str:
        """Generate via OpenAI / Azure OpenAI."""
        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"[WARN]  OpenAI error: {e}. Falling back to template.")
            return self._template_response(system_prompt, user_prompt)

    def _generate_bedrock(self, system_prompt: str, user_prompt: str, temperature: float, max_tokens: int) -> str:
        """Generate via AWS Bedrock."""
        import json
        try:
            body = json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "temperature": temperature,
                "system": system_prompt,
                "messages": [{"role": "user", "content": user_prompt}],
            })
            response = self._client.invoke_model(
                modelId=self._model,
                body=body,
                contentType="application/json",
            )
            result = json.loads(response["body"].read())
            return result["content"][0]["text"]
        except Exception as e:
            print(f"[WARN]  Bedrock error: {e}. Falling back to template.")
            return self._template_response(system_prompt, user_prompt)

    def _template_response(self, system_prompt: str, user_prompt: str) -> str:
        """
        Template-based fallback when no LLM is available.
        Returns a structured placeholder that maintains report format.
        """
        return (
            "Analysis generated in **template mode** (no LLM connected).\n\n"
            "To enable AI-powered analysis, configure one of:\n"
            "- **Ollama** (free, local): Install from https://ollama.ai and run `ollama pull llama3`\n"
            "- **OpenAI**: Set `OPENAI_API_KEY` in `.env`\n"
            "- **Azure OpenAI**: Set `AZURE_OPENAI_*` variables in `.env`\n"
            "- **AWS Bedrock**: Configure AWS credentials and set `AWS_BEDROCK_MODEL_ID` in `.env`\n\n"
            "The knowledge base and analysis structure are fully functional — "
            "connecting an LLM will activate AI-powered insights.\n"
        )

    @property
    def is_ai_enabled(self) -> bool:
        """Check if a real LLM is connected (not template mode)."""
        return self.provider != "template"

    def get_provider_info(self) -> dict:
        """Return info about the current provider configuration."""
        return {
            "provider": self.provider,
            "model": self._model or "N/A",
            "ai_enabled": self.is_ai_enabled,
        }
