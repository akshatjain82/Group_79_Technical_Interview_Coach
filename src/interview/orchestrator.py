import json
from pathlib import Path

from .domain import (
    InterviewCategory,
    Difficulty,
    InterviewQuestion,
    select_question,
)
from .evaluation import evaluate_answer
from src.memory.database import initialize_database
from src.memory.memory_manager import (
    create_session,
    get_session,
    save_turn,
    get_history,
    get_recent_context,
    update_session_status,
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
QUESTION_BANK_PATH = PROJECT_ROOT / "data" / "question_bank.json"
DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "interview_memory.db"

def load_question_bank(path=QUESTION_BANK_PATH):
    records = json.loads(Path(path).read_text(encoding="utf-8"))
    return [
        InterviewQuestion(
            question_id=q["question_id"],
            prompt=q["prompt"],
            category=InterviewCategory(q["category"]),
            difficulty=Difficulty(q["difficulty"]),
            expected_concepts=tuple(q["expected_concepts"]),
            time_limit_minutes=q["time_limit_minutes"],
        )
        for q in records
    ]

class InterviewCoach:
    def __init__(self, db_path=DEFAULT_DB_PATH, question_bank=None):
        self.db_path = Path(db_path)
        self.question_bank = question_bank or load_question_bank()
        self.questions_by_id = {
            q.question_id: {
                "question_id": q.question_id,
                "prompt": q.prompt,
                "category": q.category.value,
                "difficulty": q.difficulty.value,
                "expected_concepts": list(q.expected_concepts),
                "time_limit_minutes": q.time_limit_minutes,
            }
            for q in self.question_bank
        }
        self.pending_questions = {}
        initialize_database(self.db_path)

    def start_session(self, candidate_label, target_role, category, difficulty):
        category_enum = InterviewCategory(category)
        difficulty_enum = Difficulty(difficulty)
        session_id = create_session(
            candidate_label, target_role, category_enum.value,
            difficulty_enum.value, db_path=self.db_path
        )
        return {
            "session_id": session_id,
            "candidate_label": candidate_label,
            "target_role": target_role,
            "category": category_enum.value,
            "difficulty": difficulty_enum.value,
            "status": "active",
        }

    def next_question(self, session_id):
        session = get_session(session_id, self.db_path)
        if session is None:
            raise ValueError(f"Unknown session: {session_id}")
        if session["status"] != "active":
            return None
        history = get_history(session_id, self.db_path)
        previously_asked = sorted({t["question_id"] for t in history})
        selected = select_question(
            self.question_bank,
            InterviewCategory(session["category"]),
            Difficulty(session["difficulty"]),
            previously_asked=previously_asked,
            random_seed=79 + len(history),
        )
        if selected is None:
            update_session_status(session_id, "completed", self.db_path)
            self.pending_questions.pop(session_id, None)
            return None
        pending = self.questions_by_id[selected.question_id]
        self.pending_questions[session_id] = dict(pending)
        return {
            "session_id": session_id,
            "question_id": pending["question_id"],
            "prompt": pending["prompt"],
            "category": pending["category"],
            "difficulty": pending["difficulty"],
            "time_limit_minutes": pending["time_limit_minutes"],
            "question_type": "bank_question",
        }

    def submit_answer(self, session_id, answer_text, confidence=None):
        if not isinstance(answer_text, str) or not answer_text.strip():
            raise ValueError("Answer must be a non-empty string.")
        if confidence is not None and (
            isinstance(confidence, bool)
            or not isinstance(confidence, int)
            or not 1 <= confidence <= 5
        ):
            raise ValueError("Confidence must be an integer from 1 to 5.")
        pending = self.pending_questions.get(session_id)
        if pending is None:
            raise RuntimeError("There is no pending question. Call next_question() first.")

        evaluation = evaluate_answer(pending, answer_text.strip())
        if confidence is not None:
            evaluation = dict(evaluation)
            evaluation["self_reported_confidence"] = confidence

        save_turn(
            session_id, pending["question_id"], pending["prompt"],
            answer_text.strip(), evaluation=evaluation, db_path=self.db_path
        )
        history = get_history(session_id, self.db_path)
        attempts = sum(1 for t in history if t["question_id"] == pending["question_id"])

        follow_up_prompt = None
        if attempts == 1 and evaluation["missing_concepts"]:
            missing = ", ".join(evaluation["missing_concepts"])
            follow_up_prompt = (
                "Please clarify the following part(s) of your previous answer: "
                f"{missing}. Explain them in your own words."
            )
            follow_up = dict(pending)
            follow_up["prompt"] = follow_up_prompt
            self.pending_questions[session_id] = follow_up
        else:
            self.pending_questions.pop(session_id, None)

        return {
            "question_id": pending["question_id"],
            "score_out_of_5": evaluation["score_out_of_5"],
            "matched_concepts": evaluation["matched_concepts"],
            "missing_concepts": evaluation["missing_concepts"],
            "feedback": evaluation["feedback"],
            "evaluation_method": evaluation["evaluation_method"],
            "follow_up_prompt": follow_up_prompt,
            "attempts_for_question": attempts,
        }

    def resume_session(self, session_id):
        session = get_session(session_id, self.db_path)
        if session is None:
            raise ValueError(f"Unknown session: {session_id}")
        history = get_history(session_id, self.db_path)
        recent = get_recent_context(session_id, limit=3, db_path=self.db_path)
        next_item = self.next_question(session_id)
        # next_question() may complete the session when no eligible question remains.
        # Re-read metadata so the caller receives the current persisted status.
        session = get_session(session_id, self.db_path)
        return {
            "session": session,
            "total_saved_turns": len(history),
            "recent_context": recent,
            "next_question": next_item,
        }
