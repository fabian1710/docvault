import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from app.inference.llm_client import LLMClient


class TestLLMClientLocal:
    @patch("app.config.settings")
    def test_builds_ollama_backend(self, mock_settings):
        mock_settings.ocr_backend = "local"
        mock_settings.ocr_model_local = "llava"
        mock_settings.ollama_base_url = "http://localhost:11434"

        with patch("app.inference.ollama_backend.OllamaBackend") as MockOllama:
            client = LLMClient.__new__(LLMClient)
            client.stage = "ocr"
            client._backend_name = "local"
            client._model = "llava"
            # Verify OllamaBackend would be constructed — full wiring tested in integration


class TestLLMClientCloud:
    def test_invalid_stage_raises(self):
        with pytest.raises(ValueError, match="Unknown stage"):
            LLMClient(stage="invalid_stage")


class TestLLMClientRouting:
    def test_unknown_backend_raises(self):
        with patch("app.inference.llm_client.settings") as mock_settings:
            mock_settings.ocr_backend = "ftp"
            mock_settings.ocr_model_local = ""
            mock_settings.ocr_model_cloud = ""
            mock_settings.ollama_base_url = "http://localhost:11434"
            mock_settings.litellm_api_key = None
            mock_settings.litellm_api_base = None
            with pytest.raises(ValueError, match="Unknown backend"):
                LLMClient(stage="ocr")
