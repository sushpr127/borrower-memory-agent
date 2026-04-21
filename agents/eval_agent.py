from graph.state import BorrowerState
from tools.groq_tools import call_llm_json

def eval_agent(state: BorrowerState) -> BorrowerState:
    """
    Final agent in the pipeline.
    Scores the overall interaction quality.
    This is your Ragas-style eval layer.
    """
    print(f"\n📋 Eval Agent — scoring interaction for {state['borrower_name']}...")

    prompt = f"""
    You are an AI quality evaluator for debt counselling conversations.
    
    Evaluate this interaction and return scores.
    
    Transcript snippet context:
    - Emotional journey: {state.get('emotional_journey')}
    - Resolution: {state.get('resolution')}
    - Trust score given by borrower: {state.get('trust_score')}/10
    - Commitments made: {state.get('commitments_made', [])}
    - Messaging that worked: {state.get('messaging_that_worked')}
    - Borrower type: {state.get('borrower_type')}
    - Risk flag: {state.get('risk_flag')}
    - Action taken: {state.get('action_taken')}
    
    Return ONLY a JSON object, no markdown, no backticks:
    {{
        "empathy_score": 8.5,
        "resolution_score": 7.0,
        "overall_score": 7.8,
        "eval_notes": "one sentence on what the agent did well and what could improve"
    }}
    
    Scoring guide:
    - empathy_score: did the agent show genuine understanding? (1-10)
    - resolution_score: how well did the conversation move toward resolution? (1-10)
    - overall_score: weighted average considering borrower difficulty (1-10)
    """
    
    result = call_llm_json(prompt)
    
    print(f"   Empathy score: {result.get('empathy_score')}/10")
    print(f"   Resolution score: {result.get('resolution_score')}/10")
    print(f"   Overall score: {result.get('overall_score')}/10")
    print(f"   Notes: {result.get('eval_notes')}")

    return {
        **state,
        "empathy_score": result.get("empathy_score"),
        "resolution_score": result.get("resolution_score"),
        "overall_score": result.get("overall_score"),
        "eval_notes": result.get("eval_notes")
    }