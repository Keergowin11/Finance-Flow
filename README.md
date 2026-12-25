# FinanceFlow: AI-Assisted Invoice Reconciliation

Finds duplicate invoices and payments, missing payments and amount mismatches.
The matching is done by Python rules. AI explains the issues, and a person reviews them.

## Architecture

```mermaid
flowchart TD
    csv["CSV files"] --> loader["load_data.py"]
    loader --> db[("MySQL")]
    db --> match["matcher.py: matching rules"]
    match --> ui["app.py: Streamlit screen"]
    match --> api["api.py: FastAPI"]
    match --> agent["agent.py: AI agent"]
    ui --> explain["ai.py: AI explanation"]
    ui --> agent
    ui --> rag["rag.py: policy search"]
    policy["policy.txt"] --> explain
    policy --> rag
    agent --> rag
    explain --> gemini["Gemini API"]
    agent --> gemini
    rag --> gemini
    ui --> human["Human review"]
    human --> reviews[("Saved reviews")]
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
