"""Tests for NeuralCore."""
import pytest
import tempfile
import os
from datetime import datetime, timedelta

from neural_core.db import NeuralDB
from neural_core.engine import NeuralEngine
from neural_core.tracker import CommitmentTracker
from neural_core.dream import dream


@pytest.fixture
def tmp_db_path(tmp_path):
    """Provide a temporary database path for each test."""
    return str(tmp_path / "test_neural.db")


@pytest.fixture
def engine(tmp_db_path):
    """Provide a NeuralEngine with a temp DB."""
    eng = NeuralEngine("test-agent")
    eng.db.db_path = tmp_db_path
    eng.db = NeuralDB(tmp_db_path)
    return eng


@pytest.fixture
def tracker(tmp_db_path):
    """Provide a CommitmentTracker with a temp DB."""
    tr = CommitmentTracker()
    # Override DB path by creating a new connection to tmp DB
    tr.conn.close()
    import sqlite3
    tr.conn = sqlite3.connect(tmp_db_path, check_same_thread=False)
    tr.conn.row_factory = sqlite3.Row
    tr._init_db()
    return tr


# --- NeuralDB Tests ---

class TestNeuralDB:
    def test_store_and_retrieve(self, tmp_db_path):
        db = NeuralDB(tmp_db_path)
        db.store("agent-1", "test memory", "uuid-1")
        results = db.search("agent-1", "test")
        assert len(results) == 1
        assert results[0]["content"] == "test memory"

    def test_importance_ordering(self, tmp_db_path):
        db = NeuralDB(tmp_db_path)
        db.store("agent-1", "low priority", "u1", importance=0.1)
        db.store("agent-1", "high priority", "u2", importance=0.9)
        results = db.search("agent-1", "priority")
        assert results[0]["content"] == "high priority"

    def test_agent_isolation(self, tmp_db_path):
        db = NeuralDB(tmp_db_path)
        db.store("agent-1", "secret-1", "u1")
        db.store("agent-2", "secret-2", "u2")
        results = db.search("agent-1", "secret")
        assert len(results) == 1
        assert results[0]["content"] == "secret-1"

    def test_promote_to_long_term(self, tmp_db_path):
        db = NeuralDB(tmp_db_path)
        db.store("agent-1", "to promote", "u1")
        row = db.get_short_term("agent-1", datetime.now().timestamp() + 1)
        assert len(row) == 1
        db.promote_to_long_term(row[0]["id"])
        results = db.search("agent-1", "promote")
        assert results[0]["mem_type"] == "long"


# --- NeuralEngine Tests ---

class TestNeuralEngine:
    def test_remember_returns_uuid(self, engine):
        uid = engine.remember("test content")
        assert len(uid) == 36  # UUID format

    def test_recall_finds_memory(self, engine):
        engine.remember("The API key is abc123")
        results = engine.recall("API key")
        assert len(results) >= 1

    def test_context_injection_format(self, engine):
        engine.remember("User prefers dark mode")
        ctx = engine.get_context_injection("dark mode")
        assert "[NeuralCore Memory Injection]" in ctx
        assert "dark mode" in ctx

    def test_empty_context_injection(self, engine):
        ctx = engine.get_context_injection("nonexistent query")
        assert ctx == ""


# --- CommitmentTracker Tests ---

class TestCommitmentTracker:
    def test_pledge_and_check(self, tracker):
        future = datetime.now() + timedelta(hours=1)
        cid = tracker.pledge("agent-1", "user-1", "Deploy v1.0", future.timestamp())
        due = tracker.check_due_tasks("agent-1")
        assert len(due) == 0  # Not due yet

    def test_overdue_detection(self, tracker):
        past = datetime.now() - timedelta(hours=1)
        cid = tracker.pledge("agent-1", "user-1", "Late deploy", past.timestamp())
        due = tracker.check_due_tasks("agent-1")
        assert len(due) == 1
        assert due[0]["description"] == "Late deploy"

    def test_fulfill(self, tracker):
        past = datetime.now() - timedelta(hours=1)
        cid = tracker.pledge("agent-1", "user-1", "Task", past.timestamp())
        tracker.fulfill(cid)
        due = tracker.check_due_tasks("agent-1")
        assert len(due) == 0  # Fulfilled tasks shouldn't show as due

    def test_summary(self, tracker):
        past = datetime.now() - timedelta(hours=1)
        future = datetime.now() + timedelta(hours=1)
        cid1 = tracker.pledge("agent-1", "user-1", "Done task", past.timestamp())
        cid2 = tracker.pledge("agent-1", "user-1", "Pending task", future.timestamp())
        tracker.fulfill(cid1)
        summary = tracker.get_summary("agent-1")
        assert summary.get("completed", 0) == 1
        assert summary.get("pending", 0) == 1


# --- Dream Tests ---

class TestDream:
    def test_dream_promotes_expired(self, tmp_db_path):
        db = NeuralDB(tmp_db_path)
        # Insert a short-term memory from 3 hours ago
        past_ts = datetime.now().timestamp() - (3 * 3600)
        db.store("agent-1", "old memory", "u1")
        # Manually update timestamp to simulate old memory
        db.conn.execute("UPDATE memories SET timestamp = ? WHERE uuid = ?", (past_ts, "u1"))
        db.conn.commit()
        
        result = dream("agent-1")
        assert "1 memories promoted" in result
        
        # Verify it's now long-term
        results = db.search("agent-1", "old")
        assert results[0]["mem_type"] == "long"
