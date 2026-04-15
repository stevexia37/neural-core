"""Example: NeuralCore basic usage."""
from neural_core import NeuralEngine, CommitmentTracker
from neural_core.dream import dream
from datetime import datetime, timedelta

# --- 1. Memory Engine ---
print("=" * 50)
print("NeuralCore Memory Engine Demo")
print("=" * 50)

engine = NeuralEngine(agent_id="demo-agent")

# Store memories
uid1 = engine.remember("Server IP: 10.0.0.5, Port: 8080", importance=0.9)
uid2 = engine.remember("User prefers dark mode", importance=0.7)
uid3 = engine.remember("API key: sk-xxxx (expires Dec 2026)", importance=0.8)

print(f"Stored 3 memories: {uid1[:8]}..., {uid2[:8]}..., {uid3[:8]}...")

# Search
results = engine.recall("Server")
print(f"\nSearch 'Server': found {len(results)} result(s)")
for r in results:
    print(f"  > {r['content']}")

# Context injection
context = engine.get_context_injection("API")
print(f"\nContext injection for 'API':\n{context}")

# --- 2. Commitment Tracker ---
print("\n" + "=" * 50)
print("Commitment Tracker Demo")
print("=" * 50)

tracker = CommitmentTracker()

# Create a commitment due in 1 hour
deadline = datetime.now() + timedelta(hours=1)
cid = tracker.pledge(
    agent_id="demo-agent",
    user_id="demo-user",
    description="Deploy v2.0 to production",
    deadline_ts=deadline.timestamp()
)
print(f"Pledged: {cid[:8]}... (due: {deadline.strftime('%H:%M')})")

# Check for overdue tasks (should be none)
due = tracker.check_due_tasks("demo-agent")
print(f"Overdue tasks: {len(due)}")

# Fulfill the commitment
tracker.fulfill(cid)
print("Fulfilled the commitment!")

# Summary
summary = tracker.get_summary("demo-agent")
print(f"Summary: {summary}")

# --- 3. Dream Cycle ---
print("\n" + "=" * 50)
print("Dream Cycle Demo")
print("=" * 50)

result = dream("demo-agent")
print(result)

print("\n" + "=" * 50)
print("Demo complete! NeuralCore v0.1.0 is working.")
print("=" * 50)
