import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def extract_signals(borrower_id, borrower_name, transcript):
    prompt = f"""
    You are an expert analyst reviewing a debt counselling conversation.
    
    Analyze this transcript and return ONLY a JSON object with exactly these fields.
    No explanation, no markdown, no backticks. Just raw JSON.
    
    Transcript:
    {transcript}
    
    Return this exact JSON structure:
    {{
        "borrower_id": "{borrower_id}",
        "borrower_name": "{borrower_name}",
        "emotional_journey": "describe emotional shift across conversation in one line",
        "primary_hardship": "main reason for default in 3-5 words",
        "language_preference": "English or Hinglish or Hindi",
        "objections_raised": ["list", "of", "objections"],
        "commitments_made": ["list", "of", "commitments or empty if none"],
        "messaging_that_worked": "what approach made the borrower open up",
        "messaging_that_failed": "what approach caused resistance",
        "best_contact_approach": "tone and style recommendation for next call",
        "borrower_type": "one of: cooperative / avoidant / distressed / manipulative / overwhelmed",
        "resolution": "one of: full_commitment / partial_commitment / no_resolution",
        "trust_score": "number 1-10 how much borrower trusted the agent",
        "risk_flag": "one of: low / medium / high based on likelihood of default continuing"
    }}
    """

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )

    raw = response.choices[0].message.content.strip()
    
    # clean any accidental markdown
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()
    
    return json.loads(raw)

def main():
    os.makedirs("data/signals", exist_ok=True)
    
    transcript_dir = "data/transcripts"
    files = [f for f in os.listdir(transcript_dir) if f.endswith(".json")]
    
    for filename in files:
        filepath = os.path.join(transcript_dir, filename)
        
        with open(filepath, "r") as f:
            data = json.load(f)
        
        borrower_id = data["borrower_id"]
        borrower_name = data["borrower_name"]
        transcript = data["transcript"]
        
        print(f"Extracting signals for {borrower_name}...")
        
        signals = extract_signals(borrower_id, borrower_name, transcript)
        
        # merge with original metadata
        signals["loan_amount"] = data["loan_amount"]
        signals["missed_emis"] = data["missed_emis"]
        signals["conversation_number"] = 1
        
        output_path = f"data/signals/{borrower_id}_signals.json"
        with open(output_path, "w") as f:
            json.dump(signals, f, indent=2)
        
        print(f"  ✓ {borrower_name}: {signals['resolution']} | trust: {signals['trust_score']}/10 | risk: {signals['risk_flag']}")
    
    print("\nAll signals extracted!")

if __name__ == "__main__":
    main()