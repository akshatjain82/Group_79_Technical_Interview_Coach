import re
from typing import Any

STOP_WORDS = {"a", "an", "and", "are", "as", "at", "be", "by", "for",
              "in", "is", "of", "on", "or", "the", "to", "with"}

def normalize_text(text: str) -> str:
    return re.sub(r"[^a-z0-9+#.]+", " ", text.lower()).strip()

def concept_is_present(concept: str, answer: str) -> bool:
    normalized_concept = normalize_text(concept)
    normalized_answer = normalize_text(answer)
    if not normalized_concept:
        return False
    if normalized_concept in normalized_answer:
        return True
    tokens = [t for t in normalized_concept.split()
              if t not in STOP_WORDS and len(t) > 1]
    if not tokens:
        tokens = normalized_concept.split()
    return bool(tokens) and all(t in normalized_answer for t in tokens)

def evaluate_answer(question: dict[str, Any], answer_text: str) -> dict[str, Any]:
    if not isinstance(answer_text, str) or not answer_text.strip():
        raise ValueError("answer_text must be a non-empty string")
    required = {"question_id", "prompt", "expected_concepts"}
    missing_fields = required - set(question)
    if missing_fields:
        raise ValueError(f"Question is missing required fields: {sorted(missing_fields)}")
    concepts = question["expected_concepts"]
    if not isinstance(concepts, list) or not concepts:
        raise ValueError("expected_concepts must be a non-empty list")

    matched = [c for c in concepts if concept_is_present(c, answer_text)]
    missing = [c for c in concepts if c not in matched]
    coverage = len(matched) / len(concepts)
    word_count = len(answer_text.split())
    completeness = min(word_count / 25, 1.0)
    sentence_count = len([s for s in re.split(r"[.!?]+", answer_text) if s.strip()])
    structure = min(sentence_count / 3, 1.0)
    score = round(5 * (0.70 * coverage + 0.20 * completeness + 0.10 * structure), 2)

    if coverage >= 0.8:
        feedback = "Most expected concepts were identified by the baseline matcher."
    elif coverage >= 0.4:
        feedback = "Some expected concepts were identified; review the missing concepts."
    else:
        feedback = "Few expected concepts were identified; revisit the core ideas."

    return {
        "question_id": question["question_id"],
        "score_out_of_5": score,
        "component_scores": {
            "concept_coverage": round(coverage, 3),
            "answer_completeness_heuristic": round(completeness, 3),
            "structure_heuristic": round(structure, 3),
        },
        "matched_concepts": matched,
        "missing_concepts": missing,
        "word_count": word_count,
        "sentence_count": sentence_count,
        "feedback": feedback,
        "evaluation_method": "deterministic_keyword_phrase_baseline",
        "limitations": [
            "Keyword matching may miss valid synonyms and paraphrases.",
            "A matched keyword does not prove the concept is explained correctly.",
            "Length and sentence-count heuristics are not measures of technical quality.",
            "Human review is required before treating this score as a final assessment."
        ],
    }
