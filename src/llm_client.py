"""Modular LLM client wrapper for Closetly.

Wrapping GroqCloud behind a small interface keeps provider-specific details
isolated here so the LLM backend can be swapped later without rewriting the app.
"""

import time
from typing import Any
from groq import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    Groq,
    RateLimitError,
)
from pydantic import ValidationError

from src.prompts import build_outfit_messages
from src.schemas import OutfitRecommendation, OutfitRequest


class LLMError(Exception):
    """Base exception for LLM-related failures."""


class LLMAuthError(LLMError):
    """Raised when API authentication fails."""


class LLMRateLimitError(LLMError):
    """Raised when the provider rate limit is exceeded."""


class LLMConnectionError(LLMError):
    """Raised when the provider cannot be reached or times out."""


class LLMOutputError(LLMError):
    """Raised when the LLM returns invalid or unparseable structured output."""


class GroqLLMClient:
    """Thin wrapper around the GroqChat completions API."""

    def __init__(
        self,
        api_key: str,
        model: str = "llama-3.3-70b-versatile",
        max_retries: int = 2,
        retry_delay_seconds: float = 1.5,
        client: Groq | None = None,
    ) -> None:
        if not api_key or not api_key.strip():
            raise ValueError("api_key must be a non-empty string.")

        self.model = model
        self.max_retries = max_retries
        self.retry_delay_seconds = retry_delay_seconds
        # Allow injecting a mock/custom client for unit testing.
        self._client = client or Groq(api_key=api_key)

    def _create_completion(
        self,
        messages: list[dict[str, str]],
        max_tokens: int = 1024,
        temperature: float = 0.7,
        response_format: dict[str, Any] | None = None,
    ) -> str:
        """Execute a chat completion with unified retry and error handling."""
        last_rate_limit_error: Exception | None = None

        kwargs: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if response_format is not None:
            kwargs["response_format"] = response_format

        for attempt in range(self.max_retries + 1):
            try:
                response = self._client.chat.completions.create(**kwargs)
                content = response.choices[0].message.content
                if not content:
                    raise LLMError("The LLM returned an empty response.")
                return content.strip()

            except AuthenticationError as exc:
                raise LLMAuthError(
                    "Authentication failed. Please check GROQ_API_KEY in your .env file."
                ) from exc

            except RateLimitError as exc:
                last_rate_limit_error = exc
                if attempt < self.max_retries:
                    time.sleep(self.retry_delay_seconds * (2**attempt))
                    continue
                raise LLMRateLimitError(
                    "GroqCloud rate limit reached. Please wait a moment and try again."
                ) from exc

            except (APIConnectionError, APITimeoutError) as exc:
                raise LLMConnectionError(
                    "Could not connect to GroqCloud. Check your internet connection and try again."
                ) from exc

            except APIStatusError as exc:
                raise LLMError(
                    f"GroqCloud API returned an unexpected error (status {exc.status_code})."
                ) from exc

        raise LLMRateLimitError("GroqCloud rate limit reached.") from last_rate_limit_error

    def ask(self, question: str) -> str:
        """Send a free-form fashion question to the LLM and return its text response."""
        cleaned = question.strip()
        if not cleaned:
            raise ValueError("Question cannot be empty.")

        messages = [
            {
                "role": "system",
                "content": (
                    "You are Closetly, a helpful, practical personal fashion stylist. "
                    "Give clear, beginner-friendly outfit and styling advice."
                ),
            },
            {"role": "user", "content": cleaned},
        ]
        return self._create_completion(messages=messages, max_tokens=1024)

    def recommend_outfit(self, request: OutfitRequest) -> OutfitRecommendation:
        """Return a structured outfit recommendation (or clarifying question) as JSON."""
        messages = build_outfit_messages(request)
        raw_json = self._create_completion(
            messages=messages,
            max_tokens=1024,
            temperature=0.5,
            response_format={"type": "json_object"},
        )

        try:
            return OutfitRecommendation.model_validate_json(raw_json)
        except ValidationError as exc:
            raise LLMOutputError(
                "The LLM returned JSON that did not match the expected outfit schema."
            ) from exc
