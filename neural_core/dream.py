"""Dream system — compress short-term memories into long-term.

In the MVP, this simply promotes expired short-term memories to long-term.
Future versions will use LLM summarization for intelligent consolidation.
"""
from datetime import datetime
from .db import NeuralDB
from .config import SHORT_TERM_HOURS


def dream(agent_id: str) -> str:
    """Run the dream cycle: promote expired short-term memories to long-term.

    Returns a summary string of processed memories.
    """
    db = NeuralDB()
    cutoff = datetime.now().timestamp() - (SHORT_TERM_HOURS * 3600)
    short_mems = db.get_short_term(agent_id, cutoff)

    processed = 0
    for mem_id, content in short_mems:
        db.promote_to_long_term(mem_id)
        processed += 1

    return f"Dream cycle complete: {processed} memories promoted to long-term."
