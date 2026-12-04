# Milestone 2: Prompt Engineering — Study Guide & Reference

This document explains **what we built in Milestone 2**, **how structured JSON outputs work**, and **why each file is designed the way it is**.

---

## 1. Goal of Milestone 2

In Milestone 1, the AI returned free-form markdown text. That's hard for an app to use reliably—for example, a React UI needs separate fields for the outfit title, list of items, and styling tips, and a database needs predictable columns.

In Milestone 2, we upgraded Closetly so that:
1. **Users can write naturally** (slang, typos, short phrases, incomplete sentences).
2. **The AI asks a follow-up question** if essential details are missing, instead of guessing.
3. **The AI responds in strict JSON**, validated by **Pydantic** so Python always receives clean, typed data.

---

## 2. Core Concepts to Understand

### 1. Input Validation with Pydantic (`OutfitRequest`)
Before sending anything to the LLM, `OutfitRequest` checks:
- `user_prompt` is at least 1 character and at most 1000 characters.
- Leading/trailing spaces are stripped, and blank-only prompts are rejected.

### 2. Prompt Engineering (`STYLIST_SYSTEM_PROMPT`)
We separate instructions into two roles:
- **System Prompt:** Tells the AI *how* to behave:
  - Understand informal language, typos, and abbreviations naturally.
  - Never force the user into a rigid template.
  - If essential context is missing (e.g., *"help me"* with no occasion or weather), set `needs_clarification` to `true` and ask a short `follow_up_question`.
  - Always return a single valid JSON object matching our exact schema.
- **User Prompt:** Contains only what the user actually typed.

### 3. JSON Mode (`response_format={"type": "json_object"}`)
GroqCloud supports **JSON Mode**. Passing `response_format={"type": "json_object"}` tells the model's decoder to output valid JSON rather than conversational prose or markdown fences.

### 4. Output Validation (`OutfitRecommendation`)
Even with JSON mode, an LLM could miss a field or return the wrong data type. Passing the raw JSON string into `OutfitRecommendation.model_validate_json(raw_json)` guarantees:
- Every field (`needs_clarification`, `follow_up_question`, `outfit_title`, `items`, `color_palette`, `reasoning`, `styling_tips`) matches our Python types.
- If the model ever returns broken/non-matching JSON, `GroqLLMClient` raises a clear `LLMOutputError` instead of crashing later in the UI.

### 5. Reusing Shared Logic (`_create_completion`)
In `src/llm_client.py`, both `ask()` (Milestone 1) and `recommend_outfit()` (Milestone 2) share `_create_completion()`, so retry logic and error handling (`401`, `429`, timeouts) live in one place.

---

## 3. Data Flow (Milestone 2)

```text
  User types: "wht shud i wear 2 a beach wedng its hot"
                 │
                 ▼
      [ OutfitRequest ] (src/schemas.py) ── trims & checks length (1..1000)
                 │
                 ▼
  [ build_outfit_messages() ] (src/prompts.py) ── adds STYLIST_SYSTEM_PROMPT
                 │
                 ▼
  [ GroqLLMClient.recommend_outfit() ] (src/llm_client.py)
        │  calls Groq with response_format={"type": "json_object"}
        │  validates reply with OutfitRecommendation.model_validate_json()
                 │
                 ▼
  [ _print_recommendation() ] (main.py)
        ├── if needs_clarification == True  ──▶ prints follow_up_question
        └── if needs_clarification == False ──▶ prints title, colors, items, reasoning, tips
```

---

## 4. File-by-File Summary

| File | Role in Milestone 2 |
|---|---|
| `src/schemas.py` | Defines `OutfitRequest`, `OutfitItem`, and `OutfitRecommendation` |
| `src/prompts.py` | Holds `STYLIST_SYSTEM_PROMPT` and `build_outfit_messages()` |
| `src/llm_client.py` | Adds `_create_completion()`, `LLMOutputError`, and `recommend_outfit()` |
| `main.py` | Validates input with `OutfitRequest` and formats `OutfitRecommendation` |
| `tests/test_prompts.py` | 7 unit tests for validation, prompts, JSON parsing, clarification, and bad JSON |
