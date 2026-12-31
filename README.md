# Refund AI

A customer support agent built with LangGraph. It chats, answers refund policy questions with RAG, and processes refunds with rule-based checks and human review.

## Features
- Intent routing (chat, policy, refund) with Pydantic structured output
- Policy answers retrieved from a FAISS index
- Order verification against SQLite
- Automatic refunds for small, clean orders
- Human review for large or complex ones, using `interrupt()`

The LLM routes and writes replies. Refund decisions are made only by Python rules.

## Flow

```mermaid
flowchart TD
    A[User message] --> R{Router}
    R -->|chat| C[Chat]
    R -->|policy| P[Retrieve] --> G[Generate answer]
    R -->|refund| V[Verify purchase]
    V -->|no order| D[Decline]
    V -->|found| S{Assess}
    S -->|not eligible| D
    S -->|small and clean| E[Execute refund]
    S -->|big or complex| H[Human review]
    H -->|approved| E
    H -->|rejected| D
    E --> Y[Reply]
    D --> Y
```

## Refund rules

| Condition (checked in order) | Result |
|---|---|
| Not paid, already refunded, or more than 7 days since delivery | Declined |
| Amount above ₹1,000, partial refund or dispute | Human review |
| Anything else | Auto refund |

## Tech stack
LangGraph, LangChain, Groq (`openai/gpt-oss-20b`), Gemini embeddings (`gemini-embedding-001`), FAISS, SQLite, uv

## Setup

1. Install dependencies:
   ```bash
   uv sync
   ```
2. Create a `.env` file (never commit it):
   ```
   GROQ_API_KEY=your_key
   GOOGLE_API_KEY=your_key
   ```
3. Create `database.db` with your database setup script, and build the FAISS policy index.
4. Run from the project root:
   ```bash
   uv run python -m src.graph
   ```

## Current limitations
- No real payment is made. A refund only marks the order in the database.
- Each customer has one order, identified by their unique name.
- The user ID is set in code. Login is not connected yet.
- The test run does not yet collect a reviewer's decision for paused refunds.
- Checkpoints are in memory, so pending reviews are lost on restart.

## Next steps
- Connect login
- Add a reviewer approval step and `SqliteSaver`
- Confirm with the user before refunding
- Add an audit log