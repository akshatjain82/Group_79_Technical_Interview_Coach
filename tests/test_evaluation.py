import pytest

from src.interview.evaluation import evaluate_answer, normalize_text

QUESTION = {
    "question_id": "PY-TEST-001",
    "prompt": "Explain Python list mutability.",
    "expected_concepts": ["mutable", "ordered collection", "square brackets"],
}


def test_evaluator_returns_required_structured_fields():
    result = evaluate_answer(
        QUESTION,
        "A list is mutable and is an ordered collection. It uses square brackets.",
    )
    assert result["question_id"] == "PY-TEST-001"
    assert 0 <= result["score_out_of_5"] <= 5
    assert set(result["matched_concepts"]) == set(QUESTION["expected_concepts"])
    assert result["missing_concepts"] == []
    assert result["evaluation_method"] == "deterministic_keyword_phrase_baseline"
    assert "limitations" in result


def test_evaluator_rejects_empty_answer():
    with pytest.raises(ValueError, match="non-empty"):
        evaluate_answer(QUESTION, "  ")


def test_evaluator_rejects_question_missing_required_fields():
    with pytest.raises(ValueError, match="required"):
        evaluate_answer({"question_id": "Q1"}, "Some answer")


def test_normalize_text_removes_punctuation_consistently():
    assert normalize_text("List, Tuple & Mutability!") == "list tuple mutability"
