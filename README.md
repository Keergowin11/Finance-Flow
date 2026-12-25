# FinanceFlow: AI-Assisted Invoice Reconciliation

Finds duplicate invoices and payments, missing payments and amount mismatches.
The matching is done by Python rules. AI explains the issues, and a person reviews them.

## Architecture

```mermaid
flowchart TB
    subgraph DATA["1. Data layer"]
        CSV[CSV files] --> LOAD[load_data.py] --> DB[(MySQL)]
    end

    subgraph CORE["2. Matching engine"]
        MATCH[matcher.py<br/>duplicates, missing and wrong payments]
    end

    subgraph AI["3. AI layer"]
        POLICY[policy.txt] --> RAG[rag.py<br/>search by meaning]
        EXPLAIN[ai.py<br/>explain an issue]
        AGENT[agent.py<br/>chooses tools]
        LLM{{Gemini API}}
        POLICY --> EXPLAIN
        AGENT --> RAG
        EXPLAIN <--> LLM
        AGENT <--> LLM
        RAG <--> LLM
    end

    subgraph USE["4. Access layer"]
        UI[app.py<br/>Streamlit]
        API[api.py<br/>FastAPI /issues]
    end

    DB --> MATCH
    MATCH --> UI
    MATCH --> API
    MATCH --> EXPLAIN
    MATCH --> AGENT
    DB --> AGENT
    UI --> EXPLAIN
    UI --> AGENT
    UI --> RAG
    UI --> HUMAN([Human review]) --> REV[(Saved reviews)]

    classDef ai fill:#ede7f6,stroke:#5e35b1,color:#000
    classDef core fill:#e8f5e9,stroke:#2e7d32,color:#000
    class RAG,EXPLAIN,AGENT,LLM ai
    class MATCH core
```

## Features
- Rule-based matching with automated tests
- Streamlit screen for review and report download
- MySQL storage (SQLite by default)
- FastAPI endpoint: `/issues`
- Gemini explanations that follow a payment policy
- Policy search by meaning (simple RAG)
- AI agent with read-only tools

## Project files

| File | What it does |
|---|---|
| `matcher.py` | Finds the issues |
| `app.py` | Streamlit screen |
| `api.py` | FastAPI endpoint |
| `ai.py` | Explains one issue |
| `rag.py` | Finds a policy rule by meaning |
| `agent.py` | Answers questions using tools |
| `load_data.py` | Loads CSV data into the database |
| `test_matcher.py` | Tests |

## Run it (Windows Command Prompt)

    python -m pip install -r requirements.txt
    set "GEMINI_API_KEY=your-key"
    python load_data.py
    python -m streamlit run app.py

To use MySQL, create a database and set this before loading data:

    set "DATABASE_URL=mysql+pymysql://user:password@localhost/financeflow"

To run the API or the tests:

    python -m uvicorn api:app --reload
    python -m pytest

## Limitations
- Uses made-up sample data and policy rules.
- The AI can be wrong, so check its answers.
- The agent reads the database, not uploaded CSV files.
- Accuracy has not been measured on a large dataset yet.