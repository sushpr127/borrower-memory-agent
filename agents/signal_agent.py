from graph.state import BorrowerState
from tools.groq_tools import call_llm_json

def signal_agent(state: BorrowerState) -> BorrowerState:
    """
    Second agent in the pipeline.
    Extracts structured signals from the raw transcript.
    Uses past context to make extraction smarter.
    """
    print(f"\n🔍 Signal Agent — extracting signals for {state['borrower_name']}...")
    
    past_context_note = ""
    if state.get("has_history") and state.get("past_context"):
        profile = state["past_context"].get("profile", {})
        last_conv = state["past_context"].get("last_conversation", {})
        past_context_note = f"""
        Note: This borrower has spoken to us before.
        Previous borrower type: {profile.get('borrower_type', 'unknown')}
        Last resolution: {last_conv.get('resolution', 'unknown')}
        Last trust score: {last_conv.get('trust_score', 'unknown')}
        What worked before: {last_conv.get('messaging_that_worked', 'unknown')}
        Use this to inform your analysis of how they've changed.
        """

    prompt = f"""
    You are an expert analyst reviewing a debt counselling conversation.
    {past_context_note}
    
    Analyze this transcript and return ONLY a JSON object.
    No explanation, no markdown, no backticks. Just raw JSON.
    
    Transcript:
    {state['transcript']}
    
    Return exactly this JSON structure:
    {{
        "emotional_journey": "describe emotional shift in one line",
        "primary_hardship": "main reason for default in 3-5 words",
        "language_preference": "English or Hinglish or Hindi",
        "objections_raised": ["list", "of", "objections"],
        "commitments_made": ["list of commitments or empty list if none"],
        "messaging_that_worked": "what approach made borrower open up",
        "messaging_that_failed": "what caused resistance",
        "best_contact_approach": "tone and style for next call",
        "borrower_type": "one of: cooperative / avoidant / distressed / manipulative / overwhelmed",
        "resolution": "one of: full_commitment / partial_commitment / no_resolution",
        "trust_score": 7,
        "risk_flag": "one of: low / medium / high"
    }}
    """
    
    signals = call_llm_json(prompt)
    
    print(f"   Resolution: {signals.get('resolution')}")
    print(f"   Trust score: {signals.get('trust_score')}/10")
    print(f"   Risk: {signals.get('risk_flag')}")
    print(f"   Borrower type: {signals.get('borrower_type')}")

    return {
        **state,
        "emotional_journey": signals.get("emotional_journey"),
        "primary_hardship": signals.get("primary_hardship"),
        "language_preference": signals.get("language_preference"),
        "objections_raised": signals.get("objections_raised", []),
        "commitments_made": signals.get("commitments_made", []),
        "messaging_that_worked": signals.get("messaging_that_worked"),
        "messaging_that_failed": signals.get("messaging_that_failed"),
        "best_contact_approach": signals.get("best_contact_approach"),
        "borrower_type": signals.get("borrower_type"),
        "resolution": signals.get("resolution"),
        "trust_score": signals.get("trust_score"),
        "risk_flag": signals.get("risk_flag")
    }