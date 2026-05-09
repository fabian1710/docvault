from abc import ABC, abstractmethod
from typing import Optional
from app.config import settings


class BaseInferenceBackend(ABC):
    @abstractmethod
    async def complete(self, prompt: str, system: Optional[str] = None) -> str:
        pass

    @abstractmethod
    async def embed(self, text: str) -> list[float]:
        pass

    @abstractmethod
    async def vision(self, image_bytes: bytes, prompt: Optional[str] = None) -> str:
        pass


_BACKEND_ENV = {
    "ocr": "ocr_backend",
    "llm_structuring": "llm_backend",
    "embedding": "embedding_backend",
}

_MODEL_ENV = {
    ("ocr", "local"): "ocr_model_local",
    ("ocr", "cloud"): "ocr_model_cloud",
    ("llm_structuring", "local"): "llm_model_local",
    ("llm_structuring", "cloud"): "llm_model_cloud",
    ("embedding", "local"): "embedding_model_local",
    ("embedding", "cloud"): "embedding_model_cloud",
}


def configured_model_for_stage(stage: str) -> str:
    """Return the configured model name for a pipeline stage."""
    if stage not in _BACKEND_ENV:
        raise ValueError(f"Unknown stage '{stage}'. Valid stages: {list(_BACKEND_ENV)}")

    backend_name: str = getattr(settings, _BACKEND_ENV[stage])
    model_attr = _MODEL_ENV.get((stage, backend_name))
    if model_attr is None:
        raise ValueError(f"Unknown backend '{backend_name}'. Use 'local' or 'cloud'.")
    return getattr(settings, model_attr, "")


class LLMClient:
    """
    Unified inference interface. Pipeline code interacts only with this class —
    it never imports Ollama or LiteLLM directly.
    """

    def __init__(self, stage: str):
        if stage not in _BACKEND_ENV:
            raise ValueError(f"Unknown stage '{stage}'. Valid stages: {list(_BACKEND_ENV)}")

        self.stage = stage
        self._backend_name: str = getattr(settings, _BACKEND_ENV[stage])
        self._model: str = configured_model_for_stage(stage)
        self._backend: BaseInferenceBackend = self._build_backend()

    @property
    def model(self) -> str:
        return self._model

    @property
    def backend_name(self) -> str:
        return self._backend_name

    def _build_backend(self) -> BaseInferenceBackend:
        if self._backend_name == "local":
            from app.inference.ollama_backend import OllamaBackend
            return OllamaBackend(model=self._model, base_url=settings.ollama_base_url)
        elif self._backend_name == "cloud":
            from app.inference.litellm_backend import LiteLLMBackend
            return LiteLLMBackend(
                model=self._model,
                api_key=settings.litellm_api_key,
                api_base=settings.litellm_api_base,
            )
        else:
            raise ValueError(f"Unknown backend '{self._backend_name}'. Use 'local' or 'cloud'.")

    async def complete(self, prompt: str, system: Optional[str] = None) -> str:
        return await self._backend.complete(prompt=prompt, system=system)

    async def embed(self, text: str) -> list[float]:
        return await self._backend.embed(text=text)

    async def vision(self, image_bytes: bytes, prompt: Optional[str] = None) -> str:
        return await self._backend.vision(image_bytes=image_bytes, prompt=prompt)
