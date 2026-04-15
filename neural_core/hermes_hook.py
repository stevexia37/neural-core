"""Hermes Hook — non-invasive integration for AI Agent frameworks.

Usage in your agent's response loop:
    from neural_core.hermes_hook import inject_neural_context

    # Before generating a response:
    context = inject_neural_context(agent_id, user_question)
    # Prepend `context` to your system prompt
"""
import sys
import os

if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from .engine import NeuralEngine
from .dream import dream


def inject_neural_context(agent_id: str, user_query: str) -> str:
    """Call before generating a response. Returns context string to prepend."""
    try:
        nc = NeuralEngine(agent_id)
        nc.remember(f"User asked: {user_query}", importance=0.6)
        return nc.get_context_injection(user_query)
    except Exception as e:
        return f"[NeuralCore Error] {str(e)}"


def run_dream_cycle(agent_id: str) -> str:
    """Call in a cron job or idle time."""
    return dream(agent_id)
