"""NeuralEngine — the main interface for agent memory operations."""
import uuid
from .db import NeuralDB
from .config import RETRIEVAL_LIMIT


class NeuralEngine:
    """High-level memory engine for AI agents.

    Usage:
        engine = NeuralEngine(agent_id="my-agent")
        uid = engine.remember("User prefers dark mode", importance=0.8)
        results = engine.recall("dark mode")
        context = engine.get_context_injection("UI preferences")
    """

    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.db = NeuralDB()

    def remember(self, content: str, importance: float = 0.5) -> str:
        """Store a memory and return its UUID."""
        mem_uuid = str(uuid.uuid4())
        self.db.store(self.agent_id, content, mem_uuid, 'short', importance)
        return mem_uuid

    def recall(self, query: str) -> list:
        """Search for relevant memories."""
        return self.db.search(self.agent_id, query, limit=RETRIEVAL_LIMIT)

    def get_context_injection(self, query: str) -> str:
        """Recall and format memories for prompt injection."""
        memories = self.recall(query)
        if not memories:
            return ""
        ctx = "[NeuralCore Memory Injection]\n"
        for m in memories:
            ctx += f"- ({m['mem_type']}) {m['content']}\n"
        return ctx
