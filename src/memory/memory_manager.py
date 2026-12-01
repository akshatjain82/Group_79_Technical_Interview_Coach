import json
from datetime import datetime, timezone
from .database import DEFAULT_DB_PATH, get_connection, initialize_database

def utc_now():
    return datetime.now(timezone.utc).isoformat()

def create_session(candidate_label, target_role, category, difficulty,
                   db_path=DEFAULT_DB_PATH, session_id=None):
    if not candidate_label.strip():
        raise ValueError("candidate_label cannot be empty")
    if not target_role.strip():
        raise ValueError("target_role cannot be empty")
    created_id = session_id or f"G79-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')}"
    now = utc_now()
    initialize_database(db_path)
    with get_connection(db_path) as connection:
        connection.execute(
            """INSERT INTO interview_sessions
            (session_id, candidate_label, target_role, category, difficulty,
             status, created_at_utc, updated_at_utc)
            VALUES (?, ?, ?, ?, ?, 'active', ?, ?)""",
            (created_id, candidate_label.strip(), target_role.strip(),
             category, difficulty, now, now),
        )
    return created_id

def get_session(session_id, db_path=DEFAULT_DB_PATH):
    initialize_database(db_path)
    with get_connection(db_path) as connection:
        row = connection.execute(
            "SELECT * FROM interview_sessions WHERE session_id = ?",
            (session_id,),
        ).fetchone()
    return dict(row) if row else None

def save_turn(session_id, question_id, question_text, answer_text,
              evaluation=None, db_path=DEFAULT_DB_PATH):
    if not isinstance(answer_text, str) or not answer_text.strip():
        raise ValueError("answer_text cannot be empty")
    if not question_id.strip() or not question_text.strip():
        raise ValueError("question_id and question_text are required")
    now = utc_now()
    evaluation_json = json.dumps(evaluation, ensure_ascii=False) if evaluation is not None else None
    initialize_database(db_path)
    with get_connection(db_path) as connection:
        exists = connection.execute(
            "SELECT 1 FROM interview_sessions WHERE session_id = ?", (session_id,)
        ).fetchone()
        if exists is None:
            raise ValueError(f"Unknown session_id: {session_id}")
        next_number = connection.execute(
            "SELECT COALESCE(MAX(turn_number), 0) + 1 AS n "
            "FROM conversation_turns WHERE session_id = ?", (session_id,)
        ).fetchone()["n"]
        cursor = connection.execute(
            """INSERT INTO conversation_turns
            (session_id, turn_number, question_id, question_text,
             answer_text, evaluation_json, created_at_utc)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (session_id, next_number, question_id, question_text.strip(),
             answer_text.strip(), evaluation_json, now),
        )
        connection.execute(
            "UPDATE interview_sessions SET updated_at_utc = ? WHERE session_id = ?",
            (now, session_id),
        )
        return int(cursor.lastrowid)

def get_history(session_id, db_path=DEFAULT_DB_PATH):
    initialize_database(db_path)
    with get_connection(db_path) as connection:
        rows = connection.execute(
            "SELECT * FROM conversation_turns WHERE session_id = ? ORDER BY turn_number ASC",
            (session_id,),
        ).fetchall()
    history = []
    for row in rows:
        item = dict(row)
        item["evaluation"] = json.loads(item["evaluation_json"]) if item["evaluation_json"] else None
        history.append(item)
    return history

def get_recent_context(session_id, limit=3, db_path=DEFAULT_DB_PATH):
    if limit <= 0:
        raise ValueError("limit must be a positive integer")
    return get_history(session_id, db_path)[-limit:]

def update_session_status(session_id, status, db_path=DEFAULT_DB_PATH):
    allowed = {"active", "completed", "paused"}
    if status not in allowed:
        raise ValueError(f"status must be one of {sorted(allowed)}")
    initialize_database(db_path)
    with get_connection(db_path) as connection:
        cursor = connection.execute(
            "UPDATE interview_sessions SET status = ?, updated_at_utc = ? WHERE session_id = ?",
            (status, utc_now(), session_id),
        )
        if cursor.rowcount == 0:
            raise ValueError(f"Unknown session_id: {session_id}")
