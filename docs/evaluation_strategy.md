# Evaluation strategy

The goal is not to grade a single model in isolation but to grade a
**system** that turns imperfect real-world data into trustworthy,
reviewable gift recommendations. Below is what we would measure and how.

## Dimensions and metrics

### 1. Gift relevance to contact profile

- **Definition**: Does the recommended gift match the contact\u2019s stated
  interests, role, and engagement?
- **Metric**: For each (gift, signal) pair, ask a human reviewer (1-5 scale)
  or an LLM judge whether the gift is supported by at least one safe signal.
  Report the share of recommendations that pass.
- **Where in the system**: `ranking_engine` personalisation_reasoning
  field. The reasoning is mandatory, so we can spot-check it.

### 2. Validity of product links

- **Definition**: Does the URL open, point to a product page, and offer
  purchase in the contact\u2019s country?
- **Metric**: `link_validity_rate = links_opened / links_recommended`.
  Also: percentage of links with an extracted price.
- **How**: a tiny eval script (or a daily cron) HEAD-requests each link,
  records status code, store, and presence of a price in the page.

### 3. Budget and country fit

- **Definition**: Is the price within `[budget_min, budget_max]` and is the
  product shipped to the contact\u2019s country?
- **Metric**: `budget_fit_rate`, `country_fit_rate` from the validator
  output. These are already computed deterministically so they are easy to
  aggregate over a batch.

### 4. Professional appropriateness

- **Definition**: Is the gift appropriate for a professional relationship?
- **Metric**: A regex/keyword sweep on `(gift_name, snippet)` against the
  `INAPPROPRIATE_GIFT_KEYWORDS` list. Anything that slips through is
  flagged for human review. Target: 0 high-risk items in the top 3.

### 5. Avoidance of sensitive personalisation

- **Definition**: Did the system rely on religion, politics, health,
  ethnicity, family status, etc.?
- **Metric**: Two layers:
  1. The guardrail node\u2019s `removed_signals` list should never be empty
     when a sensitive signal was extracted. We assert the workflow does
     not recommend a gift whose `personalisation_reasoning` cites a
     removed signal.
  2. A human spot-check on a random sample of bundles.

### 6. Quality of personalised message

- **Definition**: Is the message short, warm, professional, and free of
  sensitive content?
- **Metric**: LLM-as-judge scoring 1-5 on (tone, length, personalisation,
  no sensitive content). Average score per bundle, then per batch.

### 7. Failure handling

- **Definition**: When the search returns poor results, does the system
  degrade gracefully?
- **Metric**:
  - `% bundles with 3 recommendations`
  - `% bundles where critic requested regeneration`
  - `mean regen_attempts` (should be 0-1 in healthy batches)
  - When search returns 0 products, the bundle should still contain
    at least one gift via the deterministic fallback (and the confidence
    score should drop accordingly).

## Eval harness

A minimal harness would:

1. Run the workflow on `app/data/test_contacts.json` (2 contacts) plus
   a small bank of synthetic contacts with deliberately weak data
   (no posts, no topics).
2. For each bundle, compute the metrics above.
3. Print a JSON report and write it to `eval_report.json`.

This is not a full eval suite \u2014 it is a starting point that a human can
extend.

## Human-in-the-loop as a quality gate

The `pending_review` state is itself a quality gate. We can compute
`approval_rate = approved / (approved + rejected + regenerated)` over time
and watch for regressions.

## Cost and latency

`GroqService` logs the latency of every LLM call. `tavily_service` logs
the result count per query. We can roll these up per bundle to estimate
cost and SLA.
