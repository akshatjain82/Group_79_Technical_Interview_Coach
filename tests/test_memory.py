import pytest

from src.memory.database import initialize_database
from src.memory.memory_manager import (
    create_session,
    get_history,
    get_recent_context,
    get_session,
    save_turn,
    update_session_status,
)


def test_session_and_turn_persist_in_sqlite(tmp_path):
    db = tmp_path / "test_memory.db"
    initialize_database(db)
    sid = create_session("Demo Candidate", "Python Engineer", "Python", "Beginner", db, "TEST-S1")
    save_turn(
        sid, "PY-001", "Explain lists", "Lists are mutable.",
        {"score_out_of_5": 4.2}, db,
    )
    history = get_history(sid, db)
    assert len(history) == 1
    assert history[0]["answer_text"] == "Lists are mutable."
    assert history[0]["evaluation"]["score_out_of_5"] == 4.2
    assert get_session(sid, db)["status"] == "active"


def test_recent_context_returns_latest_turns(tmp_path):
    db = tmp_path / "recent.db"
    sid = create_session("Demo", "Engineer", "Python", "Beginner", db, "TEST-S2")
    for i in range(1, 4):
        save_turn(sid, f"Q{i}", f"Question {i}", f"Answer {i}", db_path=db)
    assert [x["turn_number"] for x in get_recent_context(sid, limit=2, db_path=db)] == [2, 3]


def test_save_turn_rejects_unknown_session(tmp_path):
    db = tmp_path / "unknown.db"
    with pytest.raises(ValueError, match="Unknown session_id"):
        save_turn("NO-SUCH-SESSION", "Q1", "Question", "Answer", db_path=db)


def test_status_update_rejects_invalid_status(tmp_path):
    db = tmp_path / "status.db"
    sid = create_session("Demo", "Engineer", "Python", "Beginner", db, "TEST-S3")
    with pytest.raises(ValueError, match="status must be one of"):
        update_session_status(sid, "finished", db)
