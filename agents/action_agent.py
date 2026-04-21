from graph.state import BorrowerState

ACTION_DESCRIPTIONS = {
    "schedule_followup_call": "📞 Follow-up call scheduled",
    "send_payment_link": "💸 Payment link sent to borrower",
    "escalate_to_human": "🚨 Escalated to human counsellor",
    "flag_high_risk_to_lender": "⛳ High risk flag sent to lender",
    "send_empathy_message": "💬 Empathy message sent to borrower",
    "close_resolved": "✅ Case marked as resolved"
}

def action_agent(state: BorrowerState) -> BorrowerState:
    """
    Fifth agent in the pipeline.
    Executes the action decided by the strategy agent.
    In a real system this would trigger APIs - here we simulate it.
    """
    print(f"\n⚡ Action Agent — executing for {state['borrower_name']}...")
    
    next_action = state.get("next_action", "schedule_followup_call")
    description = ACTION_DESCRIPTIONS.get(next_action, "Action taken")
    
    # in production these would be real API calls:
    # - Twilio for calls/SMS
    # - Razorpay for payment links
    # - Slack/email for human escalation
    # - Lender webhook for risk flags
    
    print(f"   {description}")
    print(f"   Message: {state.get('action_message', '')[:100]}...")

    return {
        **state,
        "action_taken": next_action,
    }