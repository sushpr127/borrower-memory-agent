from graph.state import BorrowerState
from tools.groq_tools import call_llm_json

def strategy_agent(state: BorrowerState) -> BorrowerState:
    """
    Fourth agent in the pipeline.
    Decides the next best action based on everything we know.
    This is the brain of the system.
    """
    print(f"\n🎯 Strategy Agent — deciding next action for {state['borrower_name']}...")

    prompt = f"""
    You are a senior debt recovery strategist reviewing a borrower case.
    
    Borrower profile:
    - Name: {state['borrower_name']}
    - Loan: ₹{state['loan_amount']}
    - Missed EMIs: {state['missed_emis']}
    - Borrower type: {state.get('borrower_type')}
    - Risk flag: {state.get('risk_flag')}
    - Resolution this call: {state.get('resolution')}
    - Trust score: {state.get('trust_score')}/10
    - Promise kept rate: {state.get('promise_kept_rate', 0) * 100}%
    - Behavior pattern: {state.get('behavior_pattern')}
    - Commitments made: {state.get('commitments_made', [])}
    - What worked: {state.get('messaging_that_worked')}
    - Best contact approach: {state.get('best_contact_approach')}
    
    Choose the single best next action from these options:
    - schedule_followup_call: borrower showed willingness, needs gentle follow up
    - send_payment_link: borrower committed to paying, send link now
    - escalate_to_human: situation too complex or emotional for AI
    - flag_high_risk_to_lender: borrower is manipulative or refusing all contact
    - send_empathy_message: borrower is distressed, needs reassurance before next call
    - close_resolved: borrower fully committed and paid
    
    Return ONLY a JSON object, no markdown, no backticks:
    {{
        "next_action": "one of the actions above",
        "next_action_reason": "one sentence explaining why",
        "urgency": "one of: immediate / within_24hrs / within_3days / within_week",
        "suggested_message": "the actual message or script to use in next interaction"
    }}
    """
    
    result = call_llm_json(prompt)
    
    print(f"   Next action: {result.get('next_action')}")
    print(f"   Urgency: {result.get('urgency')}")
    print(f"   Reason: {result.get('next_action_reason')}")

    return {
        **state,
        "next_action": result.get("next_action"),
        "next_action_reason": result.get("next_action_reason"),
        "urgency": result.get("urgency"),
        "action_message": result.get("suggested_message")
    }