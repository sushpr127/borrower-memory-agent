from langgraph.graph import StateGraph, END
from graph.state import BorrowerState
from agents.memory_agent import memory_agent
from agents.signal_agent import signal_agent
from agents.profile_agent import profile_agent
from agents.strategy_agent import strategy_agent
from agents.action_agent import action_agent
from agents.eval_agent import eval_agent

def should_escalate(state: BorrowerState) -> str:
    """
    Conditional edge — after strategy agent decides,
    check if we need to take a different path.
    """
    next_action = state.get("next_action", "")
    risk = state.get("risk_flag", "low")
    
    if next_action == "escalate_to_human" or risk == "high":
        return "escalate"
    return "continue"

def build_workflow():
    workflow = StateGraph(BorrowerState)
    
    # add all agents as nodes
    workflow.add_node("memory_agent", memory_agent)
    workflow.add_node("signal_agent", signal_agent)
    workflow.add_node("profile_agent", profile_agent)
    workflow.add_node("strategy_agent", strategy_agent)
    workflow.add_node("action_agent", action_agent)
    workflow.add_node("eval_agent", eval_agent)

    # entry point
    workflow.set_entry_point("memory_agent")

    # linear edges
    workflow.add_edge("memory_agent", "signal_agent")
    workflow.add_edge("signal_agent", "profile_agent")
    workflow.add_edge("profile_agent", "strategy_agent")

    # conditional edge after strategy
    workflow.add_conditional_edges(
        "strategy_agent",
        should_escalate,
        {
            "escalate": "action_agent",  # goes straight to action
            "continue": "action_agent"   # same for now, extendable later
        }
    )

    workflow.add_edge("action_agent", "eval_agent")
    workflow.add_edge("eval_agent", END)

    return workflow.compile()

app = build_workflow()