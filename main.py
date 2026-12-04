"""CLI entry point for Closetly (Milestone 2: Structured Prompt Engineering)."""

import sys
from pydantic import ValidationError

from src.config import load_settings
from src.llm_client import GroqLLMClient, LLMError
from src.schemas import OutfitRecommendation, OutfitRequest


def _print_recommendation(result: OutfitRecommendation) -> None:
    """Format and display a structured OutfitRecommendation cleanly."""
    print("\nClosetly Stylist:")
    if result.needs_clarification:
        print(result.follow_up_question or "Could you share a bit more about the occasion or weather?")
        return

    if result.outfit_title:
        print(f"Outfit: {result.outfit_title}")

    if result.color_palette:
        print(f"Colors: {', '.join(result.color_palette)}")

    if result.items:
        print("\nItems:")
        for item in result.items:
            print(f"  - [{item.category}] {item.description}")

    if result.reasoning:
        print(f"\nWhy it works:\n  {result.reasoning}")

    if result.styling_tips:
        print("\nStyling tips:")
        for tip in result.styling_tips:
            print(f"  * {tip}")


def main() -> int:
    """Read a natural-language fashion request and print a structured recommendation."""
    if len(sys.argv) > 1:
        raw_prompt = " ".join(sys.argv[1:])
    else:
        raw_prompt = input(
            "Tell Closetly what you need an outfit for (natural language is fine): "
        )

    try:
        request = OutfitRequest(user_prompt=raw_prompt)
        settings = load_settings()
        client = GroqLLMClient(
            api_key=settings.groq_api_key,
            model=settings.groq_model,
        )
        recommendation = client.recommend_outfit(request)
    except (ValueError, ValidationError, LLMError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    _print_recommendation(recommendation)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
