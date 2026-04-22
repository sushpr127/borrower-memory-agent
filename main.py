import os
import json
from graph.workflow import app

def load_transcripts(directory, conversation_number):
    transcripts = []
    for filename in sorted(os.listdir(directory)):
        if filename.endswith(".json"):
            with open(os.path.join(directory, filename)) as f:
                data = json.load(f)
                data["conversation_number"] = conversation_number
                transcripts.append(data)
    return transcripts

def run_pipeline(transcript_data, conversation_number):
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
    print(f"Processing: {transcript_data['borrower_name']} — Conversation {conversation_number}")
    print(f"{'='*60}")

    final_state = app.invoke(initial_state)

    print(f"\n{'─'*60}")
    print(f"✅ {final_state['borrower_name']} | {final_state.get('resolution')} | trust: {final_state.get('trust_score')}/10 | risk: {final_state.get('risk_flag')}")
    print(f"   Next: {final_state.get('next_action')} ({final_state.get('urgency')})")

    return final_state

def main():
    print("🚀 Borrower Memory Agent — Starting...\n")

    # Round 1 — first conversations
    print("📋 ROUND 1 — First Conversations")
    round1 = load_transcripts("data/transcripts", 1)
    for t in round1:
        run_pipeline(t, conversation_number=1)

    # Round 2 — follow up conversations
    print("\n\n📋 ROUND 2 — Follow Up Conversations")
    round2 = load_transcripts("data/transcripts_v2", 2)
    for t in round2:
        run_pipeline(t, conversation_number=2)

    # save summary
    os.makedirs("data/results", exist_ok=True)
    print(f"\n{'='*60}")
    print(f"✅ All borrowers processed across 2 rounds")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()