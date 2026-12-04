"""Pydantic schemas for Milestone 2 structured inputs and outputs."""

from pydantic import BaseModel, Field, field_validator


class OutfitRequest(BaseModel):
    """Natural-language outfit request from the user."""

    user_prompt: str = Field(
        min_length=1,
        max_length=1000,
    )

    @field_validator("user_prompt")
    @classmethod
    def strip_and_validate_non_empty(cls, value: str) -> str:
        """Trim surrounding whitespace and reject blank prompts."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("user_prompt cannot be empty or whitespace only.")
        return cleaned


class OutfitItem(BaseModel):
    """A single clothing or accessory item in a recommended outfit."""

    category: str = Field(description="e.g., top, bottom, outerwear, footwear, accessory")
    description: str = Field(description="Specific item, color, fit, or fabric")


class OutfitRecommendation(BaseModel):
    """Structured styling response returned by the LLM."""

    needs_clarification: bool = Field(
        default=False,
        description="True when essential context is missing and a follow-up question is needed.",
    )
    follow_up_question: str | None = Field(
        default=None,
        description="Clarifying question to ask the user when needs_clarification is True.",
    )
    outfit_title: str | None = Field(
        default=None,
        description="Short name for the recommended outfit.",
    )
    items: list[OutfitItem] = Field(
        default_factory=list,
        description="List of items making up the outfit.",
    )
    color_palette: list[str] = Field(
        default_factory=list,
        description="Key colors used in the outfit.",
    )
    reasoning: str | None = Field(
        default=None,
        description="Why this outfit suits the user's request.",
    )
    styling_tips: list[str] = Field(
        default_factory=list,
        description="Practical tips for wearing or adapting the outfit.",
    )
