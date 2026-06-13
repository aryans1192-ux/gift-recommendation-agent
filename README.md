# 🎁 Hyper-Personalised Gift Recommendation Agent

An end-to-end multi-agent AI workflow that analyzes professional contact profiles and recommends highly relevant, real-world gifts with purchasable product links, personalized messaging, safety guardrails, and human review.

Built using **LangGraph**, **Groq LLMs**, **Tavily Search**, **FastAPI**, and **Streamlit**.

---

## Problem Statement

Professionals often maintain hundreds of business relationships but struggle to identify thoughtful, relevant gifts that strengthen those relationships.

Most gift recommendation systems rely on generic preferences or demographic assumptions.

This project takes a different approach.

Given enriched professional profile data (LinkedIn summaries, posts, comments, interests, engagement patterns, relationship context, budget constraints, and gifting objectives), the system:

* Understands the contact's interests
* Removes sensitive or inappropriate personalization signals
* Searches the web for real products
* Validates product suitability
* Ranks recommendations
* Generates personalized gifting messages
* Requires human approval before final delivery

The result is a transparent, explainable, and safe AI-assisted gifting workflow.

---

# Key Features

### Multi-Agent Workflow

The system decomposes the recommendation process into specialized agents:

* Profile Analysis Agent
* Signal Extraction Agent
* Guardrail Agent
* Query Generation Agent
* Product Search Agent
* Product Validation Agent
* Ranking Agent
* Message Generation Agent
* Critic Agent
* Human Review Agent

This architecture improves reliability, explainability, and observability compared to a single-prompt solution.

---

### Real Product Recommendations

Unlike many LLM demos, recommendations are not hallucinated.

The system:

* Searches live product data
* Retrieves real purchasable products
* Returns actual URLs
* Validates relevance before ranking

---

### Responsible AI Guardrails

The workflow explicitly prevents personalization based on:

* Religion
* Politics
* Ethnicity
* Health conditions
* Sexual orientation
* Family status
* Other sensitive personal attributes

The system combines:

* LLM-based safety review
* Rule-based safeguards
* Human approval

to ensure responsible recommendations.

---

### Human-in-the-Loop Review

AI recommendations are never considered final.

Reviewers can:

* Approve
* Reject
* Edit
* Regenerate

recommendations before use.

---

# System Architecture

```text
Input Contact JSON
        │
        ▼
Profile Analyzer
        │
        ▼
Signal Extractor
        │
        ▼
Guardrail Filter
        │
        ▼
Query Generator
        │
        ▼
Product Search
        │
        ▼
Product Validator
        │
        ▼
Ranking Engine
        │
        ▼
Message Generator
        │
        ▼
Critic Agent
        │
        ▼
Human Review
        │
        ▼
Final Recommendation Bundle
```

---

# Technology Stack

| Layer                  | Technology           |
| ---------------------- | -------------------- |
| Workflow Orchestration | LangGraph            |
| LLM                    | Groq (Llama 3.3 70B) |
| Search                 | Tavily + DuckDuckGo  |
| Backend API            | FastAPI              |
| Frontend               | Streamlit            |
| Validation             | Pydantic v2          |
| Testing                | Pytest               |
| Language               | Python 3.10+         |

---

# Repository Structure

```text
gift-recommendation-agent/
│
├── app/
│   ├── config.py
│   ├── state.py
│   ├── graph.py
│   ├── main.py
│   │
│   ├── models/
│   ├── nodes/
│   ├── prompts/
│   ├── services/
│   ├── utils/
│   └── data/
│
├── streamlit_app/
├── tests/
├── docs/
├── screenshots/
│
├── run_workflow.py
├── requirements.txt
├── README.md
└── .env.example
```

---

# Installation

## Clone Repository

```bash
git clone <repository-url>
cd gift-recommendation-agent
```

## Create Environment

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS / Linux:

```bash
source .venv/bin/activate
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# Configuration

Create a `.env` file:

```env
GROQ_API_KEY=your_groq_key
TAVILY_API_KEY=your_tavily_key
```

API Providers:

* Groq: https://console.groq.com
* Tavily: https://tavily.com

---

# Running the Application

## Streamlit UI

```bash
streamlit run streamlit_app/app.py
```

Upload a contact dataset and run the workflow.

The UI exposes:

* Extracted signals
* Removed signals
* Search trace
* Product evidence
* Ranked gifts
* Review actions

---

## FastAPI

```bash
uvicorn app.main:app --reload
```

Endpoints:

### POST /recommend

Generate recommendation bundles.

### POST /review

Approve or reject recommendations.

---

## CLI

```bash
python run_workflow.py \
  --input app/data/test_contacts.json \
  --output output.json
```

---

# Example Workflow

### Input

```json
{
  "name": "Aarav Mehta",
  "role": "VP Sales",
  "interests": [
    "Cricket",
    "Revenue Leadership",
    "SaaS"
  ]
}
```

### Output

```json
{
  "recommended_gifts": [
    {
      "product_name": "...",
      "product_url": "...",
      "reason": "...",
      "confidence": 0.92
    }
  ]
}
```

---

# Evaluation Criteria

The system evaluates recommendations across:

* Relevance
* Personalization quality
* Link validity
* Budget fit
* Country suitability
* Professional appropriateness
* Diversity of recommendations
* Safety compliance

The Critic Agent performs an additional quality review before human approval.

---

# Future Improvements

* Amazon Product Advertising API integration
* Multi-language support
* Historical gifting memory
* CRM integrations
* Retrieval-Augmented Generation (RAG)
* Automated A/B evaluation framework
* Recommendation feedback learning

---

#Screenshot

<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/64011f64-abf4-4303-9787-97d73ac91012" />

# License

MIT License

---

# Author

Built as a multi-agent AI workflow demonstrating:

* Agent orchestration
* Responsible AI practices
* Search-augmented reasoning
* Human-in-the-loop decision systems
* Production-oriented AI architecture
