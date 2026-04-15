#!/usr/bin/env python3
"""CLI tool for memory operations."""
import sys
import os

# Allow running as `python3 -m neural_core.cli`
if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from neural_core.engine import NeuralEngine
from neural_core.dream import dream
from neural_core.db import NeuralDB


def main():
    args = sys.argv[1:]
    if not args:
        print("Usage: neural_core <command> [args]")
        print("Commands: remember, recall, dream, status")
        return

    cmd = args[0]
    agent = os.environ.get("NEURAL_AGENT_ID", "default-agent")

    # Ensure DB exists
    NeuralDB()

    if cmd == "remember":
        content = " ".join(args[1:])
        nc = NeuralEngine(agent)
        mid = nc.remember(content)
        print(f"[OK] Memory stored: {mid[:8]}...")

    elif cmd == "recall":
        query = " ".join(args[1:])
        nc = NeuralEngine(agent)
        results = nc.recall(query)
        if not results:
            print("[INFO] No relevant memories found.")
        else:
            print(f"[NeuralCore] Found {len(results)} memories:")
            for r in results:
                print(f"  > {r['content']} (Type: {r['mem_type']})")

    elif cmd == "dream":
        result = dream(agent)
        print(f"[DREAM] {result}")

    elif cmd == "status":
        import sqlite3
        from neural_core.config import NEURAL_CORE_DB_PATH
        c = sqlite3.connect(NEURAL_CORE_DB_PATH).cursor()
        c.execute("SELECT mem_type, COUNT(*) FROM memories GROUP BY mem_type")
        counts = dict(c.fetchall())
        print("[STATUS] NeuralCore v0.1.0")
        print(f"  Short-term: {counts.get('short', 0)}")
        print(f"  Long-term: {counts.get('long', 0)}")
        print(f"  Total: {sum(counts.values())}")
    else:
        print(f"Unknown command: {cmd}")


if __name__ == "__main__":
    main()
