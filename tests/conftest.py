import pytest

from src.interview.domain import Difficulty, InterviewCategory, InterviewQuestion


@pytest.fixture
def one_question_bank():
    return [
        InterviewQuestion(
            question_id="PY-TEST-001",
            prompt="Explain Python list mutability.",
            category=InterviewCategory.PYTHON,
            difficulty=Difficulty.BEGINNER,
            expected_concepts=("mutable", "ordered collection", "square brackets"),
            time_limit_minutes=3,
        )
    ]
