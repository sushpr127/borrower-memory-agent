from typing import TypedDict, Optional, List

class BorrowerState(TypedDict):
    # Input
    borrower_id: str
    borrower_name: str
    loan_amount: float
    missed_emis: int
    transcript: str
    conversation_number: int

    # Memory Agent output
    past_context: Optional[dict]
    has_history: Optional[bool]

    # Signal Agent output
    emotional_journey: Optional[str]
    primary_hardship: Optional[str]
    language_preference: Optional[str]
    objections_raised: Optional[List[str]]
    commitments_made: Optional[List[str]]
    messaging_that_worked: Optional[str]
    messaging_that_failed: Optional[str]
    best_contact_approach: Optional[str]
    borrower_type: Optional[str]
    resolution: Optional[str]
    trust_score: Optional[int]
    risk_flag: Optional[str]

    # Profile Agent output
    profile_updated: Optional[bool]
    behavior_pattern: Optional[str]
    promise_kept_rate: Optional[float]

    # Strategy Agent output
    next_action: Optional[str]
    next_action_reason: Optional[str]
    urgency: Optional[str]

    # Action Agent output
    action_taken: Optional[str]
    action_message: Optional[str]

    # Eval Agent output
    empathy_score: Optional[float]
    resolution_score: Optional[float]
    overall_score: Optional[float]
    eval_notes: Optional[str]