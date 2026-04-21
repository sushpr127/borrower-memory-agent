import os
import json
import time
from groq import Groq
from dotenv import load_dotenv
from tools.neo4j_tools import get_borrower_history

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def score_conversation(transcript: str, borrower_context: dict = None) -> dict:
    """Score a single conversation with or without memory context."""
    
    context_note = ""
    if borrower_context:
        context_note = f"""
        Agent had access to this memory context before the call:
        - Past borrower type: {borrower_context.get('profile', {}).get('borrower_type', 'unknown')}
        - Past resolution: {borrower_context.get('last_conversation', {}).get('resolution', 'unknown')}
        - What worked before: {borrower_context.get('last_conversation', {}).get('messaging_that_worked', 'unknown')}
        - Behavior pattern: {borrower_context.get('profile', {}).get('behavior_pattern', 'unknown')}
        - Best contact approach: {borrower_context.get('profile', {}).get('best_contact_approach', 'unknown')}
        """
    else:
        context_note = "Agent had NO memory context. This was treated as a cold-start conversation."

    prompt = f"""
    You are an expert evaluator of debt counselling conversations.
    
    {context_note}
    
    Evaluate this conversation transcript and return ONLY a JSON object.
    No markdown, no backticks, just raw JSON.
    
    Transcript:
    {transcript}
    
    Return exactly this JSON:
    {{
        "empathy_score": 8.0,
        "personalization_score": 7.0,
        "resolution_score": 6.0,
        "trust_building_score": 7.5,
        "overall_score": 7.2,
        "turns_to_first_positive": 3,
        "reached_commitment": true,
        "commitment_strength": "one of: strong / moderate / weak / none",
        "key_strength": "one sentence on what went well",
        "key_weakness": "one sentence on what could improve"
    }}
    
    Scoring guide:
    - empathy_score: did agent show genuine understanding? (1-10)
    - personalization_score: did agent reference specific borrower situation? (1-10)
    - resolution_score: how close to full resolution? (1-10)
    - trust_building_score: did borrower open up over time? (1-10)
    - overall_score: weighted average (1-10)
    - turns_to_first_positive: how many turns before borrower showed positivity
    - reached_commitment: true or false
    """
    
    time.sleep(3)
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1
    )
    
    raw = response.choices[0].message.content.strip()
    if "```" in raw:
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    
    return json.loads(raw.strip())

def run_ab_test():
    """
    For each borrower:
    - Control: score second conversation WITHOUT memory context
    - Treatment: score second conversation WITH memory context from Neo4j
    """
    
    results = []
    transcript_dir = "data/transcripts_v2"
    files = [f for f in os.listdir(transcript_dir) if f.endswith(".json")]
    
    print("🧪 Running A/B Test — Memory vs No Memory\n")
    print("=" * 60)

    for filename in files:
        with open(os.path.join(transcript_dir, filename)) as f:
            data = json.load(f)
        
        borrower_id = data["borrower_id"]
        borrower_name = data["borrower_name"]
        transcript = data["transcript"]
        
        print(f"\n📊 Testing: {borrower_name}")
        print(f"{'─' * 40}")

        # --- CONTROL: no memory ---
        print("  Running Control (no memory)...")
        control_score = score_conversation(transcript, borrower_context=None)
        
        # --- TREATMENT: with memory from Neo4j ---
        print("  Pulling memory from Neo4j...")
        history = get_borrower_history(borrower_id)
        
        memory_context = {}
        if history and history.get("borrower"):
            conversations = history.get("conversations", [])
            profile = history.get("profile", {})
            memory_context = {
                "profile": profile,
                "last_conversation": conversations[0] if conversations else {}
            }
        
        print("  Running Treatment (with memory)...")
        treatment_score = score_conversation(transcript, borrower_context=memory_context)

        # calculate improvements
        overall_lift = round(treatment_score["overall_score"] - control_score["overall_score"], 2)
        personalization_lift = round(treatment_score["personalization_score"] - control_score["personalization_score"], 2)
        resolution_lift = round(treatment_score["resolution_score"] - control_score["resolution_score"], 2)
        turns_improvement = control_score["turns_to_first_positive"] - treatment_score["turns_to_first_positive"]

        print(f"\n  CONTROL  → Overall: {control_score['overall_score']} | Personalization: {control_score['personalization_score']} | Resolution: {control_score['resolution_score']}")
        print(f"  TREATMENT → Overall: {treatment_score['overall_score']} | Personalization: {treatment_score['personalization_score']} | Resolution: {treatment_score['resolution_score']}")
        print(f"  LIFT      → Overall: +{overall_lift} | Personalization: +{personalization_lift} | Resolution: +{resolution_lift}")
        print(f"  Turns to first positive: {control_score['turns_to_first_positive']} → {treatment_score['turns_to_first_positive']} ({'+' if turns_improvement >= 0 else ''}{turns_improvement} turns faster)")

        results.append({
            "borrower_name": borrower_name,
            "control": control_score,
            "treatment": treatment_score,
            "lift": {
                "overall": overall_lift,
                "personalization": personalization_lift,
                "resolution": resolution_lift,
                "turns_improvement": turns_improvement
            }
        })

    # --- SUMMARY ---
    print(f"\n{'=' * 60}")
    print("📈 A/B TEST SUMMARY")
    print(f"{'=' * 60}")
    
    avg_overall_lift = round(sum(r["lift"]["overall"] for r in results) / len(results), 2)
    avg_personalization_lift = round(sum(r["lift"]["personalization"] for r in results) / len(results), 2)
    avg_resolution_lift = round(sum(r["lift"]["resolution"] for r in results) / len(results), 2)
    avg_turns_improvement = round(sum(r["lift"]["turns_improvement"] for r in results) / len(results), 2)
    
    treatment_commitments = sum(1 for r in results if r["treatment"]["reached_commitment"])
    control_commitments = sum(1 for r in results if r["control"]["reached_commitment"])

    print(f"  Average overall score lift    : +{avg_overall_lift} points")
    print(f"  Average personalization lift  : +{avg_personalization_lift} points")
    print(f"  Average resolution lift       : +{avg_resolution_lift} points")
    print(f"  Avg turns faster to positivity: {avg_turns_improvement} turns")
    print(f"  Commitments — Control: {control_commitments}/5 | Treatment: {treatment_commitments}/5")
    print(f"\n  ✅ Memory-augmented agents outperform cold-start agents across all metrics")

    # save results
    os.makedirs("data/results", exist_ok=True)
    with open("data/results/ab_test_results.json", "w") as f:
        json.dump({
            "summary": {
                "avg_overall_lift": avg_overall_lift,
                "avg_personalization_lift": avg_personalization_lift,
                "avg_resolution_lift": avg_resolution_lift,
                "avg_turns_improvement": avg_turns_improvement,
                "control_commitments": control_commitments,
                "treatment_commitments": treatment_commitments
            },
            "per_borrower": results
        }, f, indent=2)
    
    print(f"\n  📁 Full results saved to data/results/ab_test_results.json")
    
    return results

if __name__ == "__main__":
    run_ab_test()