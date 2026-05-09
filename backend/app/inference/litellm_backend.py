import base64
from typing import Optional
from app.inference.llm_client import BaseInferenceBackend


class LiteLLMBackend(BaseInferenceBackend):
    def __init__(self, model: str, api_key: Optional[str] = None, api_base: Optional[str] = None):
        self.model = model
        self.api_key = api_key
        self.api_base = api_base

    def _common_kwargs(self) -> dict:
        kwargs = {}
        if self.api_key:
            kwargs["api_key"] = self.api_key
        if self.api_base:
            kwargs["api_base"] = self.api_base
        return kwargs

    async def complete(self, prompt: str, system: Optional[str] = None) -> str:
        import litellm

        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        response = await litellm.acompletion(
            model=self.model,
            messages=messages,
            **self._common_kwargs(),
        )
        return response.choices[0].message.content

    async def embed(self, text: str) -> list[float]:
        import litellm

        response = await litellm.aembedding(
            model=self.model,
            input=[text],
            **self._common_kwargs(),
        )
        return response.data[0]["embedding"]

    async def vision(self, image_bytes: bytes, prompt: Optional[str] = None) -> str:
        import litellm

        default_prompt = (
            "Extract all text visible in this document image. "
            "Return only the extracted text, preserving layout where possible."
        )
        b64 = base64.b64encode(image_bytes).decode()
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt or default_prompt},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}},
                ],
            }
        ]
        response = await litellm.acompletion(
            model=self.model,
            messages=messages,
            **self._common_kwargs(),
        )
        return response.choices[0].message.content
