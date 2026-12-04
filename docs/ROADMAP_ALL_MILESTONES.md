# Closetly AI — Complete 10-Milestone Roadmap & Study Guide

This guide explains **every milestone** in the Closetly AI/ML roadmap—what each component does, why it exists, key beginner concepts, and how they connect together.

> **Progress:**
> - [x] **Milestone 1:** LLM Integration ([Study Guide](MILESTONE_1_LLM_INTEGRATION.md))
> - [ ] **Milestone 2:** Prompt Engineering
> - [ ] **Milestone 3:** Vision
> - [ ] **Milestone 4:** Embeddings
> - [ ] **Milestone 5:** Similarity Search
> - [ ] **Milestone 6:** Recommendation Engine
> - [ ] **Milestone 7:** RAG (Retrieval-Augmented Generation)
> - [ ] **Milestone 8:** Tool Calling
> - [ ] **Milestone 9:** Agentic AI
> - [ ] **Milestone 10:** Integration with Closetly App

---

## Big Picture: How the Pieces Fit Together

```text
User Request / Clothing Photo
        │
        ▼
  [ AI Agent (9) ]  ──decides which tools to call──▶  [ Tool Calling (8) ]
        │                                                    │
        ├──▶ [ Vision (3) ]         (extracts item attributes from photos)
        ├──▶ [ Embeddings (4) ]     (turns text/items into vectors)
        ├──▶ [ Similarity Search (5) ] (finds matching wardrobe items via FAISS/Chroma)
        ├──▶ [ Recommendation (6) ] (scores & ranks outfit combinations)
        ├──▶ [ RAG (7) ]            (retrieves fashion rules & knowledge)
        │
        ▼
  [ Prompt Engineering (2) + LLM (1) ]  ──▶  Structured, explained outfit advice
        │
        ▼
  [ Closetly Full-Stack App (10) ]  (React / Vite + Node / Express + MongoDB)
```

---

## Milestone 1: LLM Integration ✅
**What it does:** Connects Python to a pretrained LLM hosted on GroqCloud (`llama-3.3-70b-versatile`) with secure `.env` config, modular client wrapping, error handling, and rate-limit retries.

**Key concepts:**
- Pretrained models vs. training from scratch
- API keys in `.env` + `.gitignore`
- Wrapper pattern (`src/llm_client.py`) so providers can be swapped later
- Mocked unit tests vs. live API tests

---

## Milestone 2: Prompt Engineering
**What it does:** Upgrades free-form text replies into reliable, structured styling outputs tailored to user context (occasion, weather, preferences).

**Key concepts:**
- **System prompt:** Sets the AI's role, rules, and constraints.
- **User prompt + context:** Injects occasion, weather, dress code, and style preferences cleanly.
- **Structured JSON output:** Instructs the LLM to return JSON (e.g., `outfit_items`, `reasoning`, `tips`) and validates it with **Pydantic** so code can reliably read fields.

---

## Milestone 3: Vision (Clothing Image Understanding)
**What it does:** Analyzes uploaded clothing photos and automatically extracts structured attributes such as category (`shirt`, `jeans`), color (`navy`), pattern (`striped`), fabric/style (`casual`, `linen`), and season.

**Key concepts:**
- **Multimodal / Vision-Language Models (VLMs):** Pretrained models that accept both an image and a text prompt.
- **Image-to-JSON extraction:** Turning an unstructured photo into clean metadata ready to store in a database or embed for search.

---

## Milestone 4: Embeddings
**What it does:** Converts clothing descriptions (e.g., *"lightweight beige linen button-down shirt for summer"*) into numerical vectors (lists of numbers) that capture meaning.

**Key concepts:**
- **Embeddings:** Numerical representations where similar meanings sit close together in vector space (e.g., `"denim jacket"` is closer to `"jean jacket"` than `"leather loafers"`).
- **Sentence Transformers / Hugging Face:** Running lightweight pretrained embedding models locally in Python for free.

---

## Milestone 5: Similarity Search
**What it does:** Stores clothing embeddings in a vector index so Closetly can quickly search a user's wardrobe by meaning (e.g., *"something warm for a rainy evening"* or *"items similar to this jacket"*).

**Key concepts:**
- **Vector Databases / Indexes (FAISS or Chroma):** Tools optimized for fast nearest-neighbor search over thousands of vectors.
- **Cosine similarity / L2 distance:** How we measure "closeness" between a query vector and wardrobe item vectors.

---

## Milestone 6: Recommendation Engine
**What it does:** Combines wardrobe items into complete outfits (top + bottom + shoes + outerwear) and ranks them using custom Python logic—not just an LLM guess.

**Key concepts:**
- **Rule-based + semantic scoring:** Checking color harmony, formality match (e.g., avoiding running shoes with a suit), weather appropriateness, and user preferences.
- **Explainability:** Passing the top-ranked combinations to the LLM so it can explain *why* each outfit works.

---

## Milestone 7: RAG (Retrieval-Augmented Generation)
**What it does:** Retrieves relevant fashion knowledge (dress codes, color theory, fabric care, layering guides) from a local knowledge base before the LLM answers.

**Key concepts:**
- **Why RAG?** Prevents hallucinations and grounds answers in curated fashion rules rather than relying purely on model memory.
- **Pipeline:** Chunk documents → embed chunks → store in vector index → retrieve top matches for the user's question → inject into the prompt.

---

## Milestone 8: Tool Calling (Function Calling)
**What it does:** Lets the LLM ask Python to execute real functions when it needs live data or wants to save state.

**Planned tools:**
- `getWardrobe()` — Fetch the user's clothing items.
- `searchClothing()` — Search wardrobe items semantically or by filter.
- `getUserPreferences()` — Retrieve style preferences, sizes, and favorite colors.
- `getWeather()` — Check current/forecast weather for the occasion.
- `saveOutfit()` — Save a recommended outfit for the user.

**Key concepts:**
- **Tool schemas:** Describing function names, descriptions, and parameters to the LLM.
- **Execution loop:** LLM requests a tool call → Python runs the function safely → Python feeds the result back to the LLM → LLM writes the final answer.

---

## Milestone 9: Agentic AI
**What it does:** Coordinates multi-step tasks autonomously—deciding *which* tools to call, in *what order*, and recovering if something is missing.

**Example multi-step task:**
> *"Plan an outfit for my outdoor wedding reception in Lahore tomorrow and save it."*
1. Check weather (`getWeather`)
2. Check user preferences (`getUserPreferences`)
3. Search wardrobe (`getWardrobe` / `searchClothing`)
4. Rank outfits (Recommendation Engine) + check dress-code rules (RAG)
5. Save the best option (`saveOutfit`) and explain the choice.

**Key concepts:**
- **Agent loop (Plan → Act → Observe → Repeat)**
- **LangGraph (when appropriate):** Modeling multi-step workflows with clear state, branching, and guardrails.

---

## Milestone 10: Integration with Closetly App
**What it does:** Connects the completed, modular Python AI layer to your existing full-stack Closetly application (**React / Vite** frontend, **Node.js / Express** backend, **MongoDB** database).

**Key concepts:**
- Exposing the AI layer over a clean API (e.g., FastAPI service called by Express, or clean service endpoints).
- Connecting `getWardrobe()`, `saveOutfit()`, and image uploads to real MongoDB collections.
- Evaluating hosting, latency, and cost before moving beyond local development.
