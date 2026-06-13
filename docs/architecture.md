# Architecture

## Goals

1. Take enriched LinkedIn-style contact data and produce **three** grounded,
   purchasable, professional gift recommendations per contact.
2. Avoid sensitive personalisation (religion, politics, health, ...).
3. Provide a clear audit trail of signals, queries, products, and reasoning.
4. Pause for human review before recommendations are considered final.
5. Degrade gracefully: no LLM output, no search results, no LLM ranker \u2192 the
   workflow still produces a usable bundle via deterministic fallbacks.

## Workflow

The workflow is a LangGraph `StateGraph` with 11 nodes. Each node has a
single, focused responsibility so it can be tested, swapped, or rerun
independently.

### Nodes

| # | Node                | Responsibility                                                   | LLM? |
|---|---------------------|------------------------------------------------------------------|------|
| 1 | `profile_analyzer`  | 3-4 sentence summary of the contact                              | yes  |
| 2 | `signal_extractor`  | Strong / weak gifting signals from posts, comments, topics        | yes  |
| 3 | `guardrail_filter`  | Remove sensitive signals (religion, politics, health, ...)        | yes  |
| 4 | `qurey_generator`   | Generate 3-5 high-signal web search queries                       | yes  |
| 5 | `product_search`    | Run queries against Tavily (DuckDuckGo fallback)                  | no   |
| 6 | `product_validator` | Rule + budget + country + FX checks                              | no   |
| 7 | `ranking_engine`    | LLM picks top 3 with reasoning (deterministic fallback)           | yes  |
| 8 | `message_generator` | Personalised note per gift                                       | yes  |
| 9 | `critic_agent`      | Quality review + regen decision                                  | yes  |
| 10| `human_review`      | Sets status to `pending_review`; exposes approve / reject / edit | no   |
| 11| `assemble_output`   | Convert state to the assignment output schema                    | no   |

### Conditional loop

`critic_agent` can request regeneration of `signals` or `queries` if it finds
the bundle weak. We loop back to the appropriate node, capped at 2 attempts
to avoid infinite regeneration.

## State

The state is a TypedDict (`GiftRecommendationState`) so any node can read
what earlier nodes produced. This makes the workflow transparent: the UI
can render any intermediate slice (e.g. just the validated products) without
re-running anything.

## Search strategy

- **Primary**: Tavily `search_depth=advanced` (returns cleaner, more
  product-shaped results than raw SERPs).
- **Fallback**: DuckDuckGo via the `duckduckgo-search` package (no key
  required).
- **Hard block list**: Wikipedia, YouTube, Reddit, social-media domains are
  filtered out so the validator never sees non-product URLs.
- **Dedupe**: products are de-duplicated by URL before validation.

## Validation

`product_validator` is **deterministic** on purpose. It:

- Drops products whose blob matches an inappropriate-keyword list
  (alcohol, religious items, weapons, ...).
- Drops products with invalid URLs or LinkedIn URLs.
- Converts each product price to USD using a small FX table and checks it
  against the budget.
- Computes a final score from relevance, professionalism, budget fit and
  country fit.

This means we can always explain *why* a product survived or was dropped.

## Ranking

`ranking_engine` asks the LLM to pick the top 3 from the validated set. The
prompt forces the LLM to copy the product URL verbatim, which prevents
hallucinated links. If the LLM call fails, the node falls back to the
deterministic top-3 from `final_score`.

## Personalised message

`message_generator` writes a 2-4 sentence note per gift, tuned to the
relationship context (existing customer, prospective customer, partner)
and the business goal. If the LLM call fails, a deterministic warm template
is used.

## Human review

The state is parked in `pending_review` after the critic. The Streamlit UI
exposes approve / reject / edit / regenerate buttons; the FastAPI `/review`
endpoint accepts the same actions. A real deployment would persist the
decision in a database and notify the next agent.

## Tradeoffs

- **Search quality vs latency**: We keep the per-query result count small
  (4) and cap total candidates at 12 to keep latency low. More candidates
  can be enabled via env vars if quality matters more than latency.
- **Single LLM per node**: We chose a single model (LLaMA 3.3 70B) to keep
  cost predictable. Different nodes could use different models in
  production.
- **Caching**: The workflow does not cache search results. Adding a Redis
  cache keyed on `(query, country)` would be a cheap win.
- **Currency conversion**: We use a static FX table. In production this
  should call a live FX API.
- **Edit / regenerate flow**: Currently session-scoped. Persisting the
  review decisions and re-running only the affected nodes would be a good
  follow-up.

## Future improvements

- Plug-in LLM providers (OpenAI, Anthropic, Gemini) via a config flag.
- Per-tenant prompt overrides.
- Async / streaming nodes for lower latency.
- Persistence of bundles in Postgres.
- Pluggable product quality scorer (e.g. embedding-based relevance).
- Bulk upload UI with progress bar and per-contact status.
- Background task queue (Celery / RQ) for >100 contacts.
