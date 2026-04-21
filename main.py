import os
import json
from graph.workflow import app

def load_transcripts():
    """Load all transcripts — v1 first, then v2"""
    transcripts = []
    
    # load v2 transcripts (second conversations)
    transcript_dir = "data/transcripts_v2"
    for filename in sorted(os.listdir(transcript_dir)):
        if filename.endswith(".json"):
            with open(os.path.join(transcript_dir, filename)) as f:
                data = json.load(f)
                data["conversation_number"] = 2
                transcripts.append(data)
    
    return transcripts

def run_pipeline(transcript_data: dict, conversation_number: int = 1):
    """Run one borrower through the full agentic pipeline."""
    
    initial_state = {
        "borrower_id": transcript_data["borrower_id"],
        "borrower_name": transcript_data["borrower_name"],
        "loan_amount": transcript_data["loan_amount"],
        "missed_emis": transcript_data["missed_emis"],
        "transcript": transcript_data["transcript"],
        "conversation_number": conversation_number,
        "past_context": None,
        "has_history": False
    }

    print(f"\n{'='*60}")
    print(f"Processing: {transcript_data['borrower_name']}")
    print(f"Loan: ₹{transcript_data['loan_amount']} | Missed EMIs: {transcript_data['missed_emis']}")
    print(f"{'='*60}")

    final_state = app.invoke(initial_state)

    # print final summary
    print(f"\n{'─'*60}")
    print(f"✅ FINAL SUMMARY — {final_state['borrower_name']}")
    print(f"{'─'*60}")
    print(f"Borrower type    : {final_state.get('borrower_type')}")
    print(f"Resolution       : {final_state.get('resolution')}")
    print(f"Trust score      : {final_state.get('trust_score')}/10")
    print(f"Risk flag        : {final_state.get('risk_flag')}")
    print(f"Promise kept rate: {final_state.get('promise_kept_rate', 0) * 100}%")
    print(f"Next action      : {final_state.get('next_action')}")
    print(f"Urgency          : {final_state.get('urgency')}")
    print(f"Overall score    : {final_state.get('overall_score')}/10")
    print(f"Eval notes       : {final_state.get('eval_notes')}")
    
    return final_state

def main():
    print("🚀 Riverline Borrower Memory Agent — Starting...")
    
    transcripts = load_transcripts()
    print(f"Found {len(transcripts)} transcripts to process\n")
    
    results = []
    for i, transcript in enumerate(transcripts):
        result = run_pipeline(transcript, conversation_number=1)
        results.append(result)
    
    # save all results
    os.makedirs("data/results", exist_ok=True)
    with open("data/results/run_summary.json", "w") as f:
        summary = [{
            "borrower_name": r["borrower_name"],
            "borrower_type": r.get("borrower_type"),
            "resolution": r.get("resolution"),
            "trust_score": r.get("trust_score"),
            "risk_flag": r.get("risk_flag"),
            "next_action": r.get("next_action"),
            "urgency": r.get("urgency"),
            "overall_score": r.get("overall_score"),
            "eval_notes": r.get("eval_notes")
        } for r in results]
        json.dump(summary, f, indent=2)
    
    print(f"\n{'='*60}")
    print(f"✅ All {len(results)} borrowers processed")
    print(f"📁 Summary saved to data/results/run_summary.json")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()