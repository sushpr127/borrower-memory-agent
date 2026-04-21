import os
import json
import time
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

BORROWER_PROFILES = [
    {
        "id": "borrower_001",
        "name": "Ravi Kumar",
        "loan_amount": 50000,
        "missed_emis": 2,
        "reason": "job loss",
        "personality": "evasive at first, opens up when shown empathy",
        "language": "Hinglish",
        "last_resolution": "partial_commitment",
        "last_commitment": "pay ₹5000 by Friday",
        "kept_promise": False
    },
    {
        "id": "borrower_002",
        "name": "Priya Sharma",
        "loan_amount": 30000,
        "missed_emis": 1,
        "reason": "medical emergency in family",
        "personality": "cooperative but stressed",
        "language": "English",
        "last_resolution": "partial_commitment",
        "last_commitment": "pay half amount next week",
        "kept_promise": True
    },
    {
        "id": "borrower_003",
        "name": "Mohammed Irfan",
        "loan_amount": 75000,
        "missed_emis": 3,
        "reason": "business loss",
        "personality": "defensive and distrustful of lenders",
        "language": "Hinglish",
        "last_resolution": "partial_commitment",
        "last_commitment": "will discuss with family",
        "kept_promise": False
    },
    {
        "id": "borrower_004",
        "name": "Anjali Nair",
        "loan_amount": 20000,
        "missed_emis": 1,
        "reason": "salary delay",
        "personality": "anxious but willing to pay",
        "language": "English",
        "last_resolution": "partial_commitment",
        "last_commitment": "pay full amount once salary arrives",
        "kept_promise": True
    },
    {
        "id": "borrower_005",
        "name": "Suresh Babu",
        "loan_amount": 100000,
        "missed_emis": 4,
        "reason": "habitual defaulter, keeps making excuses",
        "personality": "manipulative, avoids commitment",
        "language": "Hinglish",
        "last_resolution": "partial_commitment",
        "last_commitment": "pay something next month",
        "kept_promise": False
    }
]

def generate_second_transcript(borrower):
    kept = "kept their promise" if borrower['kept_promise'] else "did NOT keep their promise"
    
    prompt = f"""
    Generate a SECOND conversation between an AI debt counsellor and the same borrower.
    This is a follow-up call after a previous interaction.
    
    Borrower details:
    - Name: {borrower['name']}
    - Loan amount: ₹{borrower['loan_amount']}
    - Missed EMIs: {borrower['missed_emis']}
    - Situation: {borrower['reason']}
    - Personality: {borrower['personality']}
    - Language style: {borrower['language']}
    
    What happened since last call:
    - Last commitment made: {borrower['last_commitment']}
    - They {kept}
    - Emotional state coming in: {"grateful and more open" if borrower['kept_promise'] else "defensive and guilty"}
    
    Rules:
    - Agent references the previous conversation naturally
    - Show how the relationship has evolved since last call
    - Borrower reacts based on whether they kept their promise
    - End with a clearer resolution than last time
    - Format as: AGENT: ... / BORROWER: ... alternating turns
    - 8 to 12 turns total
    """
    
    time.sleep(10)
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.85
    )
    return response.choices[0].message.content

def main():
    os.makedirs("data/transcripts_v2", exist_ok=True)

    for borrower in BORROWER_PROFILES:
        print(f"Generating second transcript for {borrower['name']}...")
        transcript = generate_second_transcript(borrower)
        
        output = {
            "borrower_id": borrower["id"],
            "borrower_name": borrower["name"],
            "loan_amount": borrower["loan_amount"],
            "missed_emis": borrower["missed_emis"],
            "transcript": transcript,
            "conversation_number": 2,
            "kept_last_promise": borrower["kept_promise"]
        }
        
        filepath = f"data/transcripts_v2/{borrower['id']}_v2.json"
        with open(filepath, "w") as f:
            json.dump(output, f, indent=2)
        
        print(f"  ✓ Saved to {filepath}")

    print("\nAll second transcripts generated!")

if __name__ == "__main__":
    main()