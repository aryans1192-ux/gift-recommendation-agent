# \U0001F381 Hyper-Personalised Gift Recommendation Agent

A multi-step AI workflow that takes enriched professional contact data and
recommends the top 3 personalised gifts for each contact, with real
purchasable product links, reasoning, and a human-in-the-loop review step.

The agent is **not a chatbot**. You upload a contacts JSON, the LangGraph
workflow runs, and you review the structured bundles in the Streamlit UI or
via the FastAPI endpoint.

---

## What is in the box

- **LangGraph workflow** with 11 nodes:
  `profile_analyzer \u2192 signal_extractor \u2192 guardrail_filter \u2192
  qurey_generator \u2192 product_search \u2192 product_validator \u2192
  ranking_engine \u2192 message_generator \u2192 critic_agent \u2192
  human_review \u2192 assemble_output`
- **FastAPI server** exposing `POST /recommend` and `POST /review`
- **Streamlit UI** for upload, run, and review
- **CLI runner** (`run_workflow.py`)
- **Tavily** as the primary web search API, with a **DuckDuckGo fallback**
- **Groq (LLaMA 3.3 70B)** as the default LLM
- **Rule-based guardrails** on top of the LLM-based filter
- **Deterministic budget / FX / appropriateness checks** for product validation
- **Smoke + integration tests**

## Tech stack

- Python 3.10+
- LangGraph + LangChain
- Groq (`llama-3.3-70b-versatile`) - swappable for OpenAI / Anthropic / Gemini
- Tavily + DuckDuckGo
- FastAPI + Streamlit
- Pydantic v2

## Repository layout

```
gift-recommendation-agent/
\u251c\u2500\u2500 app/
\u2502   \u251c\u2500\u2500 config.py
\u2502   \u251c\u2500\u2500 state.py            # LangGraph state
\u2502   \u251c\u2500\u2500 graph.py            # workflow assembly
\u2502   \u251c\u2500\u2500 main.py             # FastAPI entrypoint
\u2502   \u251c\u2500\u2500 models/             # Pydantic models
\u2502   \u251c\u2500\u2500 nodes/              # LangGraph nodes
\u2502   \u251c\u2500\u2500 services/           # LLM, search, scoring, validation
\u2502   \u251c\u2500\u2500 prompts/            # Prompt templates (.txt)
\u2502   \u251c\u2500\u2500 utils/              # constants, helpers, logger
\u2502   \u2514\u2500\u2500 data/               # sample input / output
\u251c\u2500\u2500 streamlit_app/         # Streamlit UI (sections + components)
\u251c\u2500\u2500 tests/                 # pytest
\u251c\u2500\u2500 docs/                  # architecture + evaluation
\u251c\u2500\u2500 run_workflow.py        # CLI entrypoint
\u251c\u2500\u2500 requirements.txt
\u2514\u2500\u2500 .env.example
```

## Setup

```bash
# 1. Create a virtual environment
python -m venv .venv
. .venv/Scripts/activate          # Windows
# source .venv/bin/activate       # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure secrets
cp .env.example .env
# Edit .env and add your GROQ_API_KEY and TAVILY_API_KEY
```

Get free API keys at:
- **Groq**: <https://console.groq.com>
- **Tavily**: <https://tavily.com> (free tier)

## Usage

### Option A \u2014 Streamlit UI (recommended)

```bash
streamlit run streamlit_app/app.py
```

1. Upload `app/data/test_contacts.json` (or your own file).
2. Click **Run recommendation workflow**.
3. Review the signals, guardrails, search trace, and top 3 gifts.
4. Approve / reject / regenerate per contact.

### Option B \u2014 CLI

```bash
python run_workflow.py --input app/data/test_contacts.json --output out.json
```

### Option C \u2014 FastAPI

```bash
uvicorn app.main:app --reload
```

```bash
curl -X POST http://localhost:8000/recommend \
  -H "Content-Type: application/json" \
  -d @app/data/test_contacts.json
```

## Tests

```bash
# Smoke tests (no network, no LLM)
pytest tests/test_workflow_smoke.py -v

# Full integration test (requires API keys in .env)
RUN_LIVE_TESTS=1 pytest tests/test_workflow_integration.py -v
```

## Sample input / output

- Input: `app/data/sample_input.json`
- Output: `app/data/sample_output.json` (illustrative; real bundles are
  produced by running the workflow)

## Architecture overview

See `docs/architecture.md` for the full diagram, design decisions, and
tradeoffs. The short version:

```
Input contact JSON
   \u2193
profile_analyzer      \u2192 3-4 sentence summary
   \u2193
signal_extractor      \u2192 strong + weak gifting signals
   \u2193
guardrail_filter      \u2192 drop religion, politics, health, ...
   \u2193
qurey_generator       \u2192 3-5 shopping queries
   \u2193
product_search        \u2192 Tavily (+ DuckDuckGo fallback)
   \u2193
product_validator     \u2192 rules + budget + country + FX
   \u2193
ranking_engine        \u2192 LLM picks top 3 with reasoning
   \u2193
message_generator     \u2192 personalised note per gift
   \u2193
critic_agent          \u2192 quality check + regen signals
   \u2193 (loops back to signal_extractor / qurey_generator if needed)
human_review          \u2192 approve / reject / edit / regenerate
   \u2193
assemble_output       \u2192 structured bundle
```

## Evaluation strategy

See `docs/evaluation_strategy.md`. The short version: we measure relevance,
link validity, budget / country fit, professionalism, sensitive-personalisation
avoidance, message quality, and failure handling \u2014 with a small eval
script and a human-review loop.

## Tradeoffs and future work

See `docs/architecture.md` \u00a7 \u201cTradeoffs\u201d.

## License

MIT
