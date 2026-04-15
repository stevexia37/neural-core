# NeuralCore

**Memory & Commitment Engine for AI Agents**

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![PyPI version](https://img.shields.io/badge/pypi-0.1.0-blue)]()

> AI agents have **no persistent memory** and **no concept of time**. NeuralCore fixes both.

## The Problem

Every AI Agent session starts blank. No memory of past interactions, no awareness of commitments, no deadline tracking. Agents suffer from:

- **Memory loss**: Every restart = amnesia
- **Time blindness**: No concept of "due tomorrow at 9 AM"
- **Broken promises**: No mechanism to track and fulfill commitments

## The Solution

NeuralCore provides three core capabilities:

| Module | What it does | Solves |
|--------|-------------|--------|
| `NeuralEngine` | SQLite-backed memory with full-text search | Memory loss |
| `CommitmentTracker` | Time-bound pledge → patrol → fulfill → alert | Broken promises |
| `dream()` | Auto-compress short-term → long-term memory | Context overflow |

## Quick Start

```bash
pip install neural-core
```

```python
from neural_core import NeuralEngine, CommitmentTracker

# Memory engine
engine = NeuralEngine(agent_id="my-agent")
engine.remember("User prefers dark mode and Python over Go", importance=0.8)
results = engine.recall("dark mode")

# Context injection (prepend to LLM prompt)
context = engine.get_context_injection("user preferences")

# Commitment tracking
tracker = CommitmentTracker()
cid = tracker.pledge(
    agent_id="my-agent",
    user_id="user-1",
    description="Deploy v2.0 by Friday",
    deadline_ts=1713513600.0  # Unix timestamp
)

# Cron patrol (run every 30 minutes)
due = tracker.check_due_tasks("my-agent")
for task in due:
    print(f"OVERDUE: {task['description']}")

# Fulfill when done
tracker.fulfill(cid)
```

## CLI Usage

```bash
# Store a memory
neural-core remember "The server IP is 10.0.0.5"

# Search memories
neural-core recall "server IP"

# Run dream cycle (compress memories)
neural-core dream

# Check status
neural-core status
```

## Architecture

```
neural_core/
├── db.py            # SQLite engine + FTS5 full-text search
├── engine.py        # NeuralEngine (remember/recall/inject)
├── tracker.py       # CommitmentTracker (pledge/patrol/fulfill)
├── dream.py         # Memory compression cycle
├── cli.py           # Command-line interface
├── hermes_hook.py   # Integration hook for Agent frameworks
└── config.py        # Configuration
```

## Integration with Agent Frameworks

```python
# In your agent's response loop:
from neural_core.hermes_hook import inject_neural_context

def handle_user_query(agent_id, user_question):
    # Automatically stores the interaction and retrieves relevant context
    context = inject_neural_context(agent_id, user_question)
    
    # Prepend to your system prompt
    full_prompt = context + "\n" + user_question
    return llm.generate(full_prompt)
```

## Cron Patrol Setup

Add to your crontab for automatic overdue detection:

```cron
*/30 * * * * cd /path/to/project && python3 -c "
from neural_core import CommitmentTracker
t = CommitmentTracker()
due = t.check_due_tasks('my-agent')
for task in due:
    print(f'ALERT: {task[\"description\"]} was due at {task[\"deadline_ts\"]}')
"
```

## Roadmap

- [x] v0.1: Core memory engine + commitment tracking
- [ ] v0.2: LLM-powered dream summarization
- [ ] v0.3: Automatic importance scoring based on interaction frequency
- [ ] v0.4: Multi-agent shared memory pool
- [ ] v0.5: Vector store integration for semantic search

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines. We welcome PRs!

## License

MIT License — see [LICENSE](LICENSE) for details.
