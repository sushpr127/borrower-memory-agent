from graph.state import BorrowerState
from tools.neo4j_tools import get_borrower_history

def memory_agent(state: BorrowerState) -> BorrowerState:
    """
    First agent in the pipeline.
    Checks if we've spoken to this borrower before.
    Pulls all past context from Neo4j graph.
    """
    print(f"\n🧠 Memory Agent — checking history for {state['borrower_name']}...")
    
    history = get_borrower_history(state["borrower_id"])
    
    if not history or not history.get("borrower"):
        print(f"   No prior history found. First conversation.")
        return {
            **state,
            "past_context": {},
            "has_history": False
        }
    
    conversations = history.get("conversations", [])
    profile = history.get("profile", {})
    
    # build a clean context summary to pass downstream
    past_context = {
        "total_conversations": len(conversations),
        "profile": profile,
        "last_conversation": conversations[0] if conversations else {},
        "all_resolutions": [c.get("resolution") for c in conversations],
        "trust_trend": [c.get("trust_score") for c in conversations],
        "risk_history": [c.get("risk_flag") for c in conversations]
    }
    
    print(f"   Found {len(conversations)} past conversation(s)")
    print(f"   Borrower type: {profile.get('borrower_type', 'unknown')}")
    print(f"   Past resolutions: {past_context['all_resolutions']}")
    
    return {
        **state,
        "past_context": past_context,
        "has_history": True
    }