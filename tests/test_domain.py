import pytest

from src.interview.domain import (
    AnswerRecord,
    Difficulty,
    InterviewCategory,
    InterviewQuestion,
    InterviewSession,
    select_question,
)


def test_question_validation_accepts_valid_question(one_question_bank):
    one_question_bank[0].validate()


def test_question_validation_rejects_empty_expected_concepts():
    q = InterviewQuestion(
        "X", "Prompt", InterviewCategory.PYTHON, Difficulty.BEGINNER, ()
    )
    with pytest.raises(ValueError, match="At least one expected concept"):
        q.validate()


def test_select_question_filters_by_category_and_difficulty(one_question_bank):
    selected = select_question(
        one_question_bank, InterviewCategory.PYTHON, Difficulty.BEGINNER,
        random_seed=79,
    )
    assert selected.question_id == "PY-TEST-001"


def test_select_question_excludes_previously_asked_question(one_question_bank):
    selected = select_question(
        one_question_bank, InterviewCategory.PYTHON, Difficulty.BEGINNER,
        previously_asked=["PY-TEST-001"],
    )
    assert selected is None


def test_record_answer_rejects_empty_answer(one_question_bank):
    session = InterviewSession(
        "S1", "Demo", "Engineer", InterviewCategory.PYTHON, Difficulty.BEGINNER
    )
    with pytest.raises(ValueError, match="Answer cannot be empty"):
        session.record_answer("PY-TEST-001", "   ")


def test_record_answer_rejects_boolean_confidence(one_question_bank):
    session = InterviewSession(
        "S1", "Demo", "Engineer", InterviewCategory.PYTHON, Difficulty.BEGINNER
    )
    with pytest.raises(ValueError, match="integer"):
        session.record_answer("PY-TEST-001", "A valid answer", True)
