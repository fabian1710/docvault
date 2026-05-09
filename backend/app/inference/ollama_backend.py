import base64
from typing import Optional
from app.inference.llm_client import BaseInferenceBackend


class OllamaBackend(BaseInferenceBackend):
    def __init__(self, model: str, base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url
        # Import here so the class can be instantiated without ollama installed
        import ollama
        self._client = ollama.AsyncClient(host=base_url)

    async def complete(self, prompt: str, system: Optional[str] = None) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        response = await self._client.chat(model=self.model, messages=messages)
        return response.message.content

    async def embed(self, text: str) -> list[float]:
        response = await self._client.embeddings(model=self.model, prompt=text)
        return response.embedding

    async def vision(self, image_bytes: bytes, prompt: Optional[str] = None) -> str:
        default_prompt = (
            "Extract all text visible in this document image. "
            "Return only the extracted text, preserving layout where possible."
        )
        messages = [
            {
                "role": "user",
                "content": prompt or default_prompt,
                "images": [base64.b64encode(image_bytes).decode()],
            }
        ]
        response = await self._client.chat(model=self.model, messages=messages)
        return response.message.content
