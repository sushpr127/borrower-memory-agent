from graph.state import BorrowerState
from tools.neo4j_tools import save_conversation, update_behavior_profile
from tools.groq_tools import call_llm_json

def profile_agent(state: BorrowerState) -> BorrowerState:
    """
    Third agent in the pipeline.
    Updates the borrower's long term behavior profile in Neo4j.
    Calculates promise kept rate across all conversations.
    """
    print(f"\n📊 Profile Agent — updating profile for {state['borrower_name']}...")

    # calculate promise kept rate
    past_context = state.get("past_context", {})
    past_resolutions = past_context.get("all_resolutions", [])
    current_resolution = state.get("resolution", "no_resolution")
    all_resolutions = past_resolutions + [current_resolution]
    
    kept = sum(1 for r in all_resolutions if r == "full_commitment")
    promise_kept_rate = round(kept / len(all_resolutions), 2) if all_resolutions else 0.0

    # ask LLM to identify the behavior pattern across all conversations
    history_note = ""
    if past_context.get("profile"):
        history_note = f"Previous behavior pattern: {past_context['profile'].get('behavior_pattern', 'none')}"

    prompt = f"""
    Based on this borrower's data, identify their behavior pattern in one sentence.
    
    Borrower type: {state.get('borrower_type')}
    Primary hardship: {state.get('primary_hardship')}
    Resolution history: {all_resolutions}
    Promise kept rate: {promise_kept_rate}
    Emotional journey this call: {state.get('emotional_journey')}
    {history_note}
    
    Return ONLY a JSON object, no markdown, no backticks:
    {{
        "behavior_pattern": "one sentence describing their pattern across conversations"
    }}
    """
    
    result = call_llm_json(prompt)
    behavior_pattern = result.get("behavior_pattern", "")

    # save to Neo4j
    save_conversation(state)
    
    updated_state = {
        **state,
        "behavior_pattern": behavior_pattern,
        "promise_kept_rate": promise_kept_rate,
        "profile_updated": True
    }
    
    update_behavior_profile(updated_state)
    
    print(f"   Promise kept rate: {promise_kept_rate * 100}%")
    print(f"   Behavior pattern: {behavior_pattern}")
    print(f"   Profile saved to Neo4j ✓")

    return updated_state