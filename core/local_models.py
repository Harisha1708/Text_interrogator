import ollama
from typing import List, Any
from llama_index.core.base.llms.types import CompletionResponse, CompletionResponseGen, LLMMetadata
from llama_index.core.llms.custom import CustomLLM
from llama_index.core.base.embeddings.base import BaseEmbedding
from pydantic import Field

class LocalOllamaLLM(CustomLLM):
    """Zero-API-key local LLM wrapper using Ollama phi3:mini."""
    model_name: str = Field(default="phi3:mini")

    @property
    def metadata(self) -> LLMMetadata:
        return LLMMetadata(
            context_window=4096,
            num_output=1024,
            model_name=self.model_name
        )

    def complete(self, prompt: str, **kwargs: Any) -> CompletionResponse:
        # Optimized for fast CPU inference (reduced thread contention & context length)
        response = ollama.chat(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            options={
                "num_predict": 512,      # Cap output tokens to answer quickly
                "temperature": 0.2,      # Low temperature for deterministic & fast extraction
                "top_k": 20,
                "top_p": 0.9,
                "num_ctx": 2048          # Keep context compact for high tokens/sec
            }
        )
        text = response.get("message", {}).get("content", "")
        return CompletionResponse(text=text)

    def stream_complete(self, prompt: str, **kwargs: Any) -> CompletionResponseGen:
        response = self.complete(prompt, **kwargs)
        yield response

class LocalOllamaEmbedding(BaseEmbedding):
    """Zero-API-key local embedding model using Ollama nomic-embed-text."""
    model_name: str = Field(default="nomic-embed-text")

    def _get_query_embedding(self, query: str) -> List[float]:
        res = ollama.embeddings(model=self.model_name, prompt=query)
        return res["embedding"]

    def _get_text_embedding(self, text: str) -> List[float]:
        res = ollama.embeddings(model=self.model_name, prompt=text)
        return res["embedding"]

    def _get_text_embeddings(self, texts: List[str]) -> List[List[float]]:
        return [self._get_text_embedding(t) for t in texts]

    async def _aget_query_embedding(self, query: str) -> List[float]:
        return self._get_query_embedding(query)

    async def _aget_text_embedding(self, text: str) -> List[float]:
        return self._get_text_embedding(text)
