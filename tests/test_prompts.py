"""Unit tests for Milestone 2 schemas, prompts, and structured JSON output."""

import json
from unittest.mock import MagicMock
import pytest
from pydantic import ValidationError

from src.llm_client import GroqLLMClient, LLMOutputError
from src.prompts import STYLIST_SYSTEM_PROMPT, build_outfit_messages
from src.schemas import OutfitRecommendation, OutfitRequest


def test_outfit_request_accepts_informal_prompt() -> None:
    req = OutfitRequest(user_prompt="  wht shud i wear 2 a beach wedng its hot  ")
    assert req.user_prompt == "wht shud i wear 2 a beach wedng its hot"


def test_outfit_request_rejects_blank_prompt() -> None:
    with pytest.raises(ValidationError):
        OutfitRequest(user_prompt="   ")


def test_outfit_request_rejects_overlong_prompt() -> None:
    with pytest.raises(ValidationError):
        OutfitRequest(user_prompt="a" * 1001)


def test_build_outfit_messages_structure() -> None:
    req = OutfitRequest(user_prompt="casual coffee date")
    messages = build_outfit_messages(req)

    assert len(messages) == 2
    assert messages[0] == {"role": "system", "content": STYLIST_SYSTEM_PROMPT}
    assert messages[1] == {"role": "user", "content": "casual coffee date"}


def test_recommend_outfit_parses_structured_json() -> None:
    payload = {
        "needs_clarification": False,
        "follow_up_question": None,
        "outfit_title": "Breezy Beach Wedding Guest",
        "items": [
            {"category": "top", "description": "Light beige linen button-down shirt"},
            {"category": "bottom", "description": "Tailored cream chinos"},
            {"category": "footwear", "description": "Tan suede loafers"},
        ],
        "color_palette": ["beige", "cream", "tan"],
        "reasoning": "Breathable linen and light colors keep you cool while looking polished.",
        "styling_tips": ["Roll sleeves to the forearm for a relaxed finish."],
    }

    mock_groq = MagicMock()
    mock_choice = MagicMock()
    mock_choice.message = MagicMock(content=json.dumps(payload))
    mock_groq.chat.completions.create.return_value = MagicMock(choices=[mock_choice])

    client = GroqLLMClient(api_key="gsk_test_123", client=mock_groq)
    result = client.recommend_outfit(OutfitRequest(user_prompt="beach wedng hot"))

    assert isinstance(result, OutfitRecommendation)
    assert result.needs_clarification is False
    assert result.outfit_title == "Breezy Beach Wedding Guest"
    assert len(result.items) == 3
    assert result.items[0].category == "top"
    _, call_kwargs = mock_groq.chat.completions.create.call_args
    assert call_kwargs["response_format"] == {"type": "json_object"}


def test_recommend_outfit_supports_clarification_question() -> None:
    payload = {
        "needs_clarification": True,
        "follow_up_question": "What is the occasion and what will the weather be like?",
        "outfit_title": None,
        "items": [],
        "color_palette": [],
        "reasoning": None,
        "styling_tips": [],
    }

    mock_groq = MagicMock()
    mock_choice = MagicMock()
    mock_choice.message = MagicMock(content=json.dumps(payload))
    mock_groq.chat.completions.create.return_value = MagicMock(choices=[mock_choice])

    client = GroqLLMClient(api_key="gsk_test_123", client=mock_groq)
    result = client.recommend_outfit(OutfitRequest(user_prompt="help me"))

    assert result.needs_clarification is True
    assert "occasion" in (result.follow_up_question or "").lower()


def test_recommend_outfit_raises_on_invalid_json() -> None:
    mock_groq = MagicMock()
    mock_choice = MagicMock()
    mock_choice.message = MagicMock(content="not valid json at all")
    mock_groq.chat.completions.create.return_value = MagicMock(choices=[mock_choice])

    client = GroqLLMClient(api_key="gsk_test_123", client=mock_groq)
    with pytest.raises(LLMOutputError, match="expected outfit schema"):
        client.recommend_outfit(OutfitRequest(user_prompt="dinner date"))
