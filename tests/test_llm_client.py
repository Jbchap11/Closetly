"""Unit tests for configuration loading and the Groq LLM client."""

from unittest.mock import MagicMock
import httpx
import pytest
from groq import APIConnectionError, AuthenticationError, RateLimitError

from src.config import DEFAULT_GROQ_MODEL, load_settings
from src.llm_client import (
    GroqLLMClient,
    LLMAuthError,
    LLMConnectionError,
    LLMRateLimitError,
)


def _make_httpx_response(status_code: int) -> httpx.Response:
    request = httpx.Request("POST", "https://api.groq.com/openai/v1/chat/completions")
    return httpx.Response(status_code=status_code, request=request)


def test_load_settings_missing_key(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("", encoding="utf-8")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    with pytest.raises(ValueError, match="GROQ_API_KEY"):
        load_settings(env_path=str(env_file))


def test_load_settings_placeholder_key(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("GROQ_API_KEY=your_groq_api_key_here\n", encoding="utf-8")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)

    with pytest.raises(ValueError, match="GROQ_API_KEY"):
        load_settings(env_path=str(env_file))


def test_load_settings_valid(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("GROQ_API_KEY=gsk_test_123\n", encoding="utf-8")
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_MODEL", raising=False)

    settings = load_settings(env_path=str(env_file))
    assert settings.groq_api_key == "gsk_test_123"
    assert settings.groq_model == DEFAULT_GROQ_MODEL


def test_ask_returns_response_text() -> None:
    mock_groq = MagicMock()
    mock_message = MagicMock()
    mock_message.content = "  Try navy chinos with a crisp white linen shirt.  "
    mock_choice = MagicMock()
    mock_choice.message = mock_message
    mock_groq.chat.completions.create.return_value = MagicMock(choices=[mock_choice])

    client = GroqLLMClient(api_key="gsk_test_123", client=mock_groq)
    reply = client.ask("What should I wear to a casual brunch?")

    assert reply == "Try navy chinos with a crisp white linen shirt."
    mock_groq.chat.completions.create.assert_called_once()


def test_ask_rejects_empty_question() -> None:
    client = GroqLLMClient(api_key="gsk_test_123", client=MagicMock())
    with pytest.raises(ValueError, match="empty"):
        client.ask("   ")


def test_ask_handles_auth_error() -> None:
    mock_groq = MagicMock()
    mock_groq.chat.completions.create.side_effect = AuthenticationError(
        "Invalid API Key",
        response=_make_httpx_response(401),
        body=None,
    )

    client = GroqLLMClient(api_key="bad_key", client=mock_groq)
    with pytest.raises(LLMAuthError, match="Authentication failed"):
        client.ask("What goes with white sneakers?")


def test_ask_retries_and_raises_rate_limit_error() -> None:
    mock_groq = MagicMock()
    mock_groq.chat.completions.create.side_effect = RateLimitError(
        "Rate limit exceeded",
        response=_make_httpx_response(429),
        body=None,
    )

    client = GroqLLMClient(
        api_key="gsk_test_123",
        max_retries=2,
        retry_delay_seconds=0.0,
        client=mock_groq,
    )
    with pytest.raises(LLMRateLimitError, match="rate limit"):
        client.ask("What should I wear in rainy weather?")

    assert mock_groq.chat.completions.create.call_count == 3


def test_ask_handles_connection_error() -> None:
    mock_groq = MagicMock()
    request = httpx.Request("POST", "https://api.groq.com/openai/v1/chat/completions")
    mock_groq.chat.completions.create.side_effect = APIConnectionError(request=request)

    client = GroqLLMClient(api_key="gsk_test_123", client=mock_groq)
    with pytest.raises(LLMConnectionError, match="connect"):
        client.ask("What colors pair well with olive green?")
