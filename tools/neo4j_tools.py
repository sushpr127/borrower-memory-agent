import os
from neo4j import GraphDatabase
from dotenv import load_dotenv

load_dotenv()

driver = GraphDatabase.driver(
    os.getenv("NEO4J_URI"),
    auth=(os.getenv("NEO4J_USERNAME"), os.getenv("NEO4J_PASSWORD"))
)

def get_borrower_history(borrower_id: str) -> dict:
    """Pull everything we know about a borrower from the graph."""
    with driver.session() as session:
        result = session.run("""
            MATCH (b:Borrower {id: $borrower_id})
            OPTIONAL MATCH (b)-[:HAD_CONVERSATION]->(c:Conversation)
            OPTIONAL MATCH (b)-[:HAS_PROFILE]->(p:BehaviorProfile)
            WITH b, p, c
            ORDER BY c.conversation_number DESC
            RETURN b, collect(c) as conversations, p
        """, borrower_id=borrower_id)

        record = result.single()
        if not record:
            return {}

        borrower = dict(record["b"]) if record["b"] else {}
        conversations = [dict(c) for c in record["conversations"]] if record["conversations"] else []
        profile = dict(record["p"]) if record["p"] else {}

        return {
            "borrower": borrower,
            "conversations": conversations,
            "profile": profile
        }

def save_conversation(state: dict):
    """Save a conversation and its signals to Neo4j."""
    with driver.session() as session:

        # Create or merge borrower node
        session.run("""
            MERGE (b:Borrower {id: $borrower_id})
            SET b.name = $name,
                b.loan_amount = $loan_amount,
                b.missed_emis = $missed_emis
        """,
            borrower_id=state["borrower_id"],
            name=state["borrower_name"],
            loan_amount=state["loan_amount"],
            missed_emis=state["missed_emis"]
        )

        # Create conversation node with transcript
        session.run("""
            MATCH (b:Borrower {id: $borrower_id})
            CREATE (c:Conversation {
                conversation_number: $conv_num,
                emotional_journey: $emotional_journey,
                primary_hardship: $primary_hardship,
                language_preference: $language_preference,
                messaging_that_worked: $messaging_that_worked,
                messaging_that_failed: $messaging_that_failed,
                best_contact_approach: $best_contact_approach,
                resolution: $resolution,
                trust_score: $trust_score,
                risk_flag: $risk_flag,
                objections_raised: $objections_raised,
                commitments_made: $commitments_made,
                transcript: $transcript
            })
            CREATE (b)-[:HAD_CONVERSATION]->(c)
        """,
            borrower_id=state["borrower_id"],
            conv_num=state["conversation_number"],
            emotional_journey=state.get("emotional_journey", ""),
            primary_hardship=state.get("primary_hardship", ""),
            language_preference=state.get("language_preference", ""),
            messaging_that_worked=state.get("messaging_that_worked", ""),
            messaging_that_failed=state.get("messaging_that_failed", ""),
            best_contact_approach=state.get("best_contact_approach", ""),
            resolution=state.get("resolution", ""),
            trust_score=state.get("trust_score", 0),
            risk_flag=state.get("risk_flag", "medium"),
            objections_raised=state.get("objections_raised", []),
            commitments_made=state.get("commitments_made", []),
            transcript=state.get("transcript", "")
        )

def update_behavior_profile(state: dict):
    """Update or create the borrower's behavior profile."""
    with driver.session() as session:
        session.run("""
            MATCH (b:Borrower {id: $borrower_id})
            MERGE (p:BehaviorProfile {borrower_id: $borrower_id})
            SET p.borrower_type = $borrower_type,
                p.behavior_pattern = $behavior_pattern,
                p.promise_kept_rate = $promise_kept_rate,
                p.best_contact_approach = $best_contact_approach,
                p.risk_flag = $risk_flag
            MERGE (b)-[:HAS_PROFILE]->(p)
        """,
            borrower_id=state["borrower_id"],
            borrower_type=state.get("borrower_type", "unknown"),
            behavior_pattern=state.get("behavior_pattern", ""),
            promise_kept_rate=state.get("promise_kept_rate", 0.0),
            best_contact_approach=state.get("best_contact_approach", ""),
            risk_flag=state.get("risk_flag", "medium")
        )

def close():
    driver.close()