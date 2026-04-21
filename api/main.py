import os
import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from tools.neo4j_tools import get_borrower_history
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BORROWER_IDS = [
    {"id": "borrower_001", "name": "Ravi Kumar"},
    {"id": "borrower_002", "name": "Priya Sharma"},
    {"id": "borrower_003", "name": "Mohammed Irfan"},
    {"id": "borrower_004", "name": "Anjali Nair"},
    {"id": "borrower_005", "name": "Suresh Babu"},
]

@app.get("/api/borrowers")
def get_all_borrowers():
    borrowers = []
    for b in BORROWER_IDS:
        history = get_borrower_history(b["id"])
        profile = history.get("profile", {})
        conversations = history.get("conversations", [])
        borrower_data = history.get("borrower", {})
        
        borrowers.append({
            "id": b["id"],
            "name": b["name"],
            "loan_amount": borrower_data.get("loan_amount", 0),
            "missed_emis": borrower_data.get("missed_emis", 0),
            "borrower_type": profile.get("borrower_type", "unknown"),
            "risk_flag": profile.get("risk_flag", "medium"),
            "behavior_pattern": profile.get("behavior_pattern", ""),
            "best_contact_approach": profile.get("best_contact_approach", ""),
            "promise_kept_rate": profile.get("promise_kept_rate", 0),
            "total_conversations": len(conversations),
            "latest_resolution": conversations[0].get("resolution") if conversations else "none",
            "latest_trust_score": conversations[0].get("trust_score") if conversations else 0,
        })
    
    return borrowers

@app.get("/api/borrowers/{borrower_id}")
def get_borrower(borrower_id: str):
    history = get_borrower_history(borrower_id)
    profile = history.get("profile", {})
    conversations = history.get("conversations", [])
    borrower_data = history.get("borrower", {})
    
    return {
        "id": borrower_id,
        "name": borrower_data.get("name", ""),
        "loan_amount": borrower_data.get("loan_amount", 0),
        "missed_emis": borrower_data.get("missed_emis", 0),
        "profile": profile,
        "conversations": conversations,
        "total_conversations": len(conversations)
    }

@app.get("/api/ab-results")
def get_ab_results():
    try:
        with open("data/results/ab_test_results.json") as f:
            return json.load(f)
    except:
        return {"error": "No A/B test results found"}

@app.get("/api/summary")
def get_summary():
    try:
        with open("data/results/run_summary.json") as f:
            return json.load(f)
    except:
        return {"error": "No summary found"}