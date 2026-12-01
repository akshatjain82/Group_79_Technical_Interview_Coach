import pytest

from src.interview.orchestrator import InterviewCoach


def test_start_evaluate_clarify_and_persist(one_question_bank, tmp_path):
    coach = InterviewCoach(tmp_path / "coach.db", one_question_bank)
    session = coach.start_session(
        "Demo Candidate", "Python Engineer", "Python", "Beginner"
    )
    question = coach.next_question(session["session_id"])
    assert question["question_id"] == "PY-TEST-001"

    first = coach.submit_answer(session["session_id"], "A list is a collection.")
    assert first["follow_up_prompt"] is not None
    assert first["attempts_for_question"] == 1

    second = coach.submit_answer(
        session["session_id"],
        "A list is mutable, an ordered collection, and uses square brackets.",
    )
    assert second["attempts_for_question"] == 2
    assert second["follow_up_prompt"] is None

    history = coach.resume_session(session["session_id"])
    assert history["total_saved_turns"] == 2
    assert len(history["recent_context"]) == 2
    assert history["session"]["status"] == "completed"
    assert history["next_question"] is None


def test_submit_answer_rejects_empty_answer(one_question_bank, tmp_path):
    coach = InterviewCoach(tmp_path / "empty.db", one_question_bank)
    sid = coach.start_session("Demo", "Engineer", "Python", "Beginner")["session_id"]
    coach.next_question(sid)
    with pytest.raises(ValueError, match="non-empty"):
        coach.submit_answer(sid, " ")


def test_submit_answer_rejects_boolean_confidence(one_question_bank, tmp_path):
    coach = InterviewCoach(tmp_path / "confidence.db", one_question_bank)
    sid = coach.start_session("Demo", "Engineer", "Python", "Beginner")["session_id"]
    coach.next_question(sid)
    with pytest.raises(ValueError, match="integer"):
        coach.submit_answer(sid, "A valid answer", True)


def test_unknown_session_is_rejected(one_question_bank, tmp_path):
    coach = InterviewCoach(tmp_path / "unknown.db", one_question_bank)
    with pytest.raises(ValueError, match="Unknown session"):
        coach.next_question("NOT-FOUND")
