# Borrower Memory Agent 🧠

> An agentic AI system that builds persistent memory graphs for debt counselling conversations — making every borrower interaction smarter than the last.

---

## The Problem

AI debt counselling agents handle thousands of conversations daily. But each conversation starts cold — no understanding of who this borrower is, what has been tried before, or what messaging actually works for them.

**This system solves that.**

---

## What It Does

Every conversation is processed through a 6-agent LangGraph pipeline that:

1. **Pulls borrower history** from a Neo4j knowledge graph
2. **Extracts behavioral signals** — emotional journey, objections, what messaging worked
3. **Updates a persistent profile** — borrower type, behavior pattern, promise kept rate
4. **Decides the next best action** — follow-up call, payment link, escalate to human, flag high risk
5. **Executes that action**
6. **Scores the interaction** — empathy, resolution, trust building

The result: agents that remember a borrower broke their promise twice and automatically adjust tone. Agents that know a borrower responds to empathy and act accordingly.

---

## Agent Pipeline

```
New Conversation Transcript
         |
         v
+------------------+
|  Memory Agent    |  Pulls borrower history from Neo4j graph
+------------------+
         |
         v
+------------------+
|  Signal Agent    |  Extracts behavioral signals via LLM
+------------------+
         |
         v
+------------------+
|  Profile Agent   |  Updates Neo4j graph, calculates promise kept rate
+------------------+
         |
         v
+------------------+
|  Strategy Agent  |  Decides next best action with conditional routing
+------------------+
         |
         v
+------------------+
|  Action Agent    |  Executes: call / payment link / escalate / flag
+------------------+
         |
         v
+------------------+
|  Eval Agent      |  Scores empathy, resolution, trust building
+------------------+
```

---

## A/B Test Results

Memory-augmented agents vs cold-start agents across 5 borrowers, 2 conversations each:

| Metric                          | Lift            |
|---------------------------------|-----------------|
| Overall Score                   | +0.38 points    |
| Personalization                 | +0.80 points    |
| Resolution                      | +0.40 points    |
| Turns to First Positive Response| 0.8 turns faster|

---

## Tech Stack

| Layer                 | Technology                              |
|-----------------------|-----------------------------------------|
| Agent Orchestration   | LangGraph                               |
| LLM Inference         | Groq (Llama 3.1 8B)                     |
| Memory Graph          | Neo4j AuraDB                            |
| Evaluation            | A/B framework with empathy + resolution scoring |
| Backend API           | FastAPI                                 |
| Dashboard             | React + Recharts                        |
| Storage               | Supabase PostgreSQL                     |

---

## Running Locally

### Prerequisites

- Python 3.11+
- Node.js 18+
- Free accounts at Groq, Neo4j AuraDB, and Supabase

### 1. Clone and set up Python environment

```bash
git clone https://github.com/YOUR_USERNAME/borrower-memory-agent
cd borrower-memory-agent
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Set up environment variables

```bash
cp .env.example .env
```

Open .env and fill in your API keys:

```
GROQ_API_KEY=your_groq_key
NEO4J_URI=neo4j+s://xxxxxxxx.databases.neo4j.io
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_password
SUPABASE_URL=https://xxxxxxxxxx.supabase.co
SUPABASE_KEY=your_supabase_anon_key
```

### 3. Generate synthetic data and run the pipeline

```bash
python3 generate_transcripts.py
python3 main.py
python3 -m eval.ab_test
```

### 4. Start the dashboard

Open two terminals:

Terminal 1 - Backend:
```bash
uvicorn api.main:app --reload --port 8000
```

Terminal 2 - Frontend:
```bash
cd frontend
npm install
npm start
```

Open http://localhost:3000

---

## Project Structure

```
borrower-memory-agent/
├── agents/
│   ├── memory_agent.py       pulls Neo4j history
│   ├── signal_agent.py       extracts behavioral signals
│   ├── profile_agent.py      updates borrower profile
│   ├── strategy_agent.py     decides next action
│   ├── action_agent.py       executes action
│   └── eval_agent.py         scores interaction
├── graph/
│   ├── state.py              shared LangGraph state
│   └── workflow.py           agent wiring and conditional edges
├── tools/
│   ├── neo4j_tools.py        graph read and write
│   └── groq_tools.py         LLM calls
├── eval/
│   └── ab_test.py            memory vs no-memory evaluation
├── frontend/
│   └── src/App.tsx           React dashboard
├── api/
│   └── main.py               FastAPI endpoints
├── generate_transcripts.py   synthetic data generation
├── main.py                   pipeline entrypoint
├── requirements.txt
└── .env.example
```

---

## Key Design Decisions

**Why a graph database?**
Borrower relationships are naturally graph-structured. Conversations, signals, behavior patterns, and commitments are nodes and edges, not rows. Neo4j lets you query patterns across borrower histories in a single traversal.

**Why LangGraph over a simple chain?**
Conditional routing. A manipulative borrower and a distressed borrower need fundamentally different next actions. LangGraph's conditional edges make that branching explicit, testable, and extensible.

**Why A/B test on synthetic data?**
To prove the architecture works before touching real borrower data. The eval framework is designed to drop in real conversation data with zero code changes.

---

Built by [Sushanth Rajesh Prabhu](https://www.linkedin.com/in/sushanthpr/)