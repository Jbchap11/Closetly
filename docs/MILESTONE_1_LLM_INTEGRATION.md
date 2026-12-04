# Milestone 1: LLM Integration — Study Guide & Reference

This document explains **what we built in Milestone 1**, **why each file exists**, and the **core GenAI & software engineering concepts** behind it.

---

## 1. Goal of Milestone 1

Connect Python to a pretrained Large Language Model (LLM) hosted on **GroqCloud** so Closetly can take a plain-English fashion question and return styling advice—safely, cleanly, and with proper error handling.

---

## 2. Core Concepts to Understand

### What is an LLM API?
Training a large language model from scratch requires massive datasets and expensive GPUs. Instead, we use a **pretrained model** (`llama-3.3-70b-versatile`) hosted by **GroqCloud**.
- Your Python code sends an HTTPS request containing a **prompt** (text messages) to Groq's servers.
- Groq runs the model and sends back the generated text response.

### Why Wrap the SDK in `src/llm_client.py`?
Instead of importing `Groq` directly in `main.py` (and later in RAG, tools, and agents), we put all Groq-specific code inside `GroqLLMClient`.
- **Benefit:** If you later switch from Groq to OpenAI, Anthropic, or a local model, you only update `src/llm_client.py`—the rest of Closetly stays untouched.
- **Custom Exceptions:** `GroqLLMClient` translates Groq-specific errors into our own exceptions (`LLMAuthError`, `LLMRateLimitError`, `LLMConnectionError`, `LLMError`) so the rest of the app doesn't depend on Groq's internal error classes.

### Why Use `.env` and `.gitignore`?
Your `GROQ_API_KEY` is a secret credential.
- Putting it in `.env` keeps it out of your Python files.
- Listing `.env` in `.gitignore` prevents Git from ever committing your key to GitHub.
- `.env.example` is a safe template (with no real keys) that shows other developers (or future you) which environment variables the project expects.

### Why Handle Rate Limits & Errors?
Free-tier APIs limit how many requests or tokens you can send per minute.
- **`AuthenticationError` (401):** Raised when `GROQ_API_KEY` is invalid or missing.
- **`RateLimitError` (429):** Raised when you send too many requests too quickly. `GroqLLMClient` automatically retries with **exponential backoff** (waiting `1.5s`, then `3.0s`) before raising `LLMRateLimitError`.
- **`APIConnectionError` / `APITimeoutError`:** Raised when the network is offline or the request times out.

### Unit Tests vs. Live Tests
- **Unit Tests (`tests/test_llm_client.py`):** Run offline with `pytest` using **mocks** (fake Groq objects). They take ~1.5 seconds, cost zero API quota, and let us safely simulate errors like `401` and `429`.
- **Live Tests (`main.py`):** Send a real request to GroqCloud using your `.env` key to verify the whole pipeline end-to-end.

---

## 3. Architecture & Data Flow

```text
  User Question (CLI argument or input())
                 │
                 ▼
            [ main.py ]
                 │
                 ├──▶ [ src/config.py ] ──reads──▶ [ .env ] (GROQ_API_KEY, GROQ_MODEL)
                 │
                 ▼
         [ src/llm_client.py ] (GroqLLMClient.ask)
                 │
                 │  Builds system + user messages
                 │  Calls GroqChat completions API
                 │  Retries on 429; maps errors to LLMError subclasses
                 ▼
          [ GroqCloud API ]
                 │
                 ▼
     Stylist Response printed to terminal
```

---

## 4. File-by-File Breakdown

| File | Purpose | Key Symbols |
|---|---|---|
| `.gitignore` | Keeps `.env`, `.venv/`, and cache files out of Git | — |
| `.env.example` | Safe template of required environment variables | `GROQ_API_KEY`, `GROQ_MODEL` |
| `requirements.txt` | Lists Python dependencies (`groq`, `python-dotenv`, `pytest`) | — |
| `src/config.py` | Loads `.env` and validates that `GROQ_API_KEY` is set | `Settings`, `load_settings()` |
| `src/llm_client.py` | Modular Groq wrapper with retries & error mapping | `GroqLLMClient`, `ask()`, `LLMError` |
| `main.py` | CLI entry point to ask a fashion question | `main()` |
| `tests/test_llm_client.py` | 8 mocked unit tests for config & error handling | `test_ask_*`, `test_load_settings_*` |

---

## 5. Useful Commands

**Run a live test (calls real GroqCloud API):**
```powershell
.\.venv\Scripts\python.exe main.py "What should I wear to a casual outdoor brunch?"
```

**Run interactive live test:**
```powershell
.\.venv\Scripts\python.exe main.py
```

**Run offline unit tests:**
```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

---

## 6. What's Next: Milestone 2 — Prompt Engineering

Right now, `GroqLLMClient.ask()` sends a basic system prompt and returns free-form text (which can also get cut off if `max_tokens=512` is too small for long answers).

In **Milestone 2**, we will learn and implement:
1. **System vs. User Prompts** — Controlling persona, tone, and rules cleanly.
2. **Context Injection** — Passing structured context (occasion, weather, style preferences) into prompts.
3. **Structured JSON Output** — Getting predictable JSON responses validated with **Pydantic** so Closetly's backend and future recommendation engine can use the output programmatically.
