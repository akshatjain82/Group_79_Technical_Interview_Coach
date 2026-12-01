from dataclasses import dataclass, field
from enum import Enum
from typing import Optional
from datetime import datetime, timezone
import random

class InterviewCategory(str, Enum):
    PYTHON = "Python"
    DSA = "Data Structures & Algorithms"
    MACHINE_LEARNING = "Machine Learning"
    DEEP_LEARNING = "Deep Learning"
    SQL = "SQL & Databases"

class Difficulty(str, Enum):
    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"

@dataclass(frozen=True)
class InterviewQuestion:
    question_id: str
    prompt: str
    category: InterviewCategory
    difficulty: Difficulty
    expected_concepts: tuple[str, ...]
    time_limit_minutes: int = 3

    def validate(self) -> None:
        if not self.question_id.strip():
            raise ValueError("question_id cannot be empty")
        if not self.prompt.strip():
            raise ValueError("prompt cannot be empty")
        if not self.expected_concepts:
            raise ValueError("At least one expected concept is required")
        if any(not concept.strip() for concept in self.expected_concepts):
            raise ValueError("Expected concepts cannot contain empty values")
        if self.time_limit_minutes <= 0:
            raise ValueError("time_limit_minutes must be positive")

@dataclass
class AnswerRecord:
    question_id: str
    answer_text: str
    asked_at_utc: str
    self_reported_confidence: Optional[int] = None

@dataclass
class InterviewSession:
    session_id: str
    candidate_label: str
    target_role: str
    selected_category: InterviewCategory
    selected_difficulty: Difficulty
    question_history: list[str] = field(default_factory=list)
    answer_history: list[AnswerRecord] = field(default_factory=list)
    current_question_id: Optional[str] = None

    def record_answer(self, question_id: str, answer_text: str,
                      confidence: Optional[int] = None) -> None:
        if not answer_text.strip():
            raise ValueError("Answer cannot be empty")
        if confidence is not None and (
            isinstance(confidence, bool)
            or not isinstance(confidence, int)
            or not 1 <= confidence <= 5
        ):
            raise ValueError("Confidence must be an integer between 1 and 5")
        timestamp = datetime.now(timezone.utc).isoformat()
        self.answer_history.append(
            AnswerRecord(question_id, answer_text.strip(), timestamp, confidence)
        )

def select_question(question_bank, category, difficulty,
                    previously_asked=None, random_seed=None):
    previously_asked = previously_asked or []
    candidates = [
        q for q in question_bank
        if q.category == category and q.difficulty == difficulty
        and q.question_id not in previously_asked
    ]
    if not candidates:
        return None
    return random.Random(random_seed).choice(candidates)
