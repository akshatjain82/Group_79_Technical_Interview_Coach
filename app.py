from pathlib import Path
import sys
import streamlit as st

# Resolve the project root whether launched from the root or another directory.
APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR
if not (PROJECT_ROOT / "src" / "interview" / "orchestrator.py").exists():
    raise FileNotFoundError(
        "Could not locate src/interview/orchestrator.py. "
        "Save app.py in the Group_79_Technical_Interview_Coach project root."
    )

for path in (str(PROJECT_ROOT), str(PROJECT_ROOT / "src")):
    if path not in sys.path:
        sys.path.insert(0, path)

from interview.orchestrator import InterviewCoach
from src.memory.memory_manager import get_history, get_session

st.set_page_config(
    page_title="Group 79 | Technical Interview Coach",
    page_icon="🎯",
    layout="wide",
)

@st.cache_resource
def get_coach():
    return InterviewCoach()

coach = get_coach()

CATEGORIES = [
    "Python",
    "Data Structures & Algorithms",
    "Machine Learning",
    "Deep Learning",
    "SQL & Databases",
]
DIFFICULTIES = ["Beginner", "Intermediate", "Advanced"]

def reset_interview_state():
    for key in (
        "session_id", "current_question", "last_feedback",
        "interview_finished", "candidate_label", "target_role"
    ):
        st.session_state.pop(key, None)

st.title("🎯 Technical Interview Practice Coach")
st.caption("Group 79 | P08 | Phase I capabilities: L4 tool invocation and L5 conversation memory")

with st.sidebar:
    st.header("Start a mock interview")
    candidate_label = st.text_input(
        "Candidate label",
        value=st.session_state.get("candidate_label", "Demo Candidate"),
        help="Use a demo label; do not enter sensitive personal information."
    )
    target_role = st.text_input(
        "Target role",
        value=st.session_state.get("target_role", "Python Developer")
    )
    category = st.selectbox("Interview category", CATEGORIES)
    difficulty = st.selectbox("Difficulty", DIFFICULTIES)
    if st.button("Start new interview", type="primary", use_container_width=True):
        try:
            reset_interview_state()
            session = coach.start_session(
                candidate_label.strip(),
                target_role.strip(),
                category,
                difficulty,
            )
            st.session_state.session_id = session["session_id"]
            st.session_state.candidate_label = candidate_label.strip()
            st.session_state.target_role = target_role.strip()
            st.session_state.current_question = coach.next_question(session["session_id"])
            st.session_state.last_feedback = None
            st.session_state.interview_finished = st.session_state.current_question is None
            st.rerun()
        except Exception as exc:
            st.error(f"Could not start interview: {exc}")

    st.divider()
    st.subheader("Resume a saved interview")
    resume_id = st.text_input("Existing session ID", key="resume_session_id")
    if st.button("Resume session", use_container_width=True):
        try:
            resumed = coach.resume_session(resume_id.strip())
            st.session_state.session_id = resume_id.strip()
            st.session_state.candidate_label = resumed["session"]["candidate_label"]
            st.session_state.target_role = resumed["session"]["target_role"]
            st.session_state.current_question = resumed["next_question"]
            st.session_state.last_feedback = None
            st.session_state.interview_finished = resumed["next_question"] is None
            st.rerun()
        except Exception as exc:
            st.error(f"Could not resume session: {exc}")

session_id = st.session_state.get("session_id")

if not session_id:
    st.info(
        "Start a new interview from the sidebar, or enter a saved session ID "
        "to resume an earlier interview."
    )
    st.markdown(
        """
        **How this application works**
        - Select a role, technical category and difficulty.
        - Answer the question in your own words.
        - The L4 evaluation function returns a structured score and feedback.
        - The L5 SQLite memory stores questions, answers and evaluations.
        - If concepts are missing, the coach asks a contextual clarification.
        """
    )
else:
    session = get_session(session_id)
    history = get_history(session_id)
    left, right = st.columns([2, 1])
    with left:
        st.subheader("Current interview")
        st.write(f"**Session:** `{session_id}`")
        st.write(
            f"**Candidate:** {session['candidate_label']}  |  "
            f"**Role:** {session['target_role']}"
        )
        st.write(
            f"**Category:** {session['category']}  |  "
            f"**Difficulty:** {session['difficulty']}"
        )
    with right:
        st.metric("Saved answer attempts", len(history))
        st.metric("Session status", session["status"].title())

    st.divider()

    feedback = st.session_state.get("last_feedback")
    if feedback:
        st.subheader("Latest evaluation")
        st.metric("Score", f"{feedback['score_out_of_5']:.2f} / 5")
        st.write("**Feedback:**", feedback["feedback"])
        if feedback.get("matched_concepts"):
            st.write("**Concepts identified:**", ", ".join(feedback["matched_concepts"]))
        if feedback.get("missing_concepts"):
            st.write("**Concepts to strengthen:**", ", ".join(feedback["missing_concepts"]))
        st.caption(
            "Evaluation method: " + str(feedback.get("evaluation_method", ""))
        )
        st.caption(
            "This is a deterministic keyword/phrase baseline. "
            "It is not a semantic or human assessment."
        )

    question = st.session_state.get("current_question")
    if question:
        st.subheader("Interview question")
        st.markdown(f"**Question ID:** `{question['question_id']}`")
        st.write(question["prompt"])
        st.caption(
            f"Category: {question.get('category', session['category'])} | "
            f"Difficulty: {question.get('difficulty', session['difficulty'])} | "
            f"Suggested time: {question.get('time_limit_minutes', '—')} minute(s)"
        )

        with st.form("answer_form", clear_on_submit=True):
            answer_text = st.text_area(
                "Your answer",
                height=180,
                placeholder="Explain your approach clearly and include examples where useful."
            )
            confidence = st.slider(
                "How confident are you in this answer?",
                min_value=1,
                max_value=5,
                value=3,
            )
            submitted = st.form_submit_button("Submit answer", type="primary")

        if submitted:
            try:
                result = coach.submit_answer(
                    session_id,
                    answer_text,
                    confidence=confidence,
                )
                st.session_state.last_feedback = result
                if result.get("follow_up_prompt"):
                    st.session_state.current_question = {
                        **question,
                        "prompt": result["follow_up_prompt"],
                        "question_type": "contextual_follow_up",
                    }
                else:
                    st.session_state.current_question = None
                st.rerun()
            except Exception as exc:
                st.error(f"Answer could not be submitted: {exc}")

    elif not st.session_state.get("interview_finished", False) and session["status"] == "active":
        st.success("Your answer has been saved.")
        if st.button("Continue to next question", type="primary"):
            try:
                st.session_state.current_question = coach.next_question(session_id)
                st.session_state.last_feedback = None
                st.session_state.interview_finished = st.session_state.current_question is None
                st.rerun()
            except Exception as exc:
                st.error(f"Could not load the next question: {exc}")
    else:
        st.success("This interview session has no further unanswered questions.")
        st.session_state.interview_finished = True

    st.divider()
    st.subheader("Saved interview history (L5)")
    if history:
        for turn in reversed(history):
            evaluation = turn.get("evaluation") or {}
            with st.expander(
                f"Attempt {turn['turn_number']} · {turn['question_id']} · "
                f"Score: {evaluation.get('score_out_of_5', 'N/A')}/5"
            ):
                st.write("**Question:**", turn["question_text"])
                st.write("**Your answer:**", turn["answer_text"])
                if evaluation:
                    st.write("**Feedback:**", evaluation.get("feedback", ""))
                    st.write(
                        "**Missing concepts:**",
                        ", ".join(evaluation.get("missing_concepts", [])) or "None recorded"
                    )
    else:
        st.caption("No answers have been saved in this session yet.")

    st.caption(
        "Privacy note: use synthetic/demo candidate labels and answers for this assignment. "
        "The SQLite database is stored locally in the project's data folder."
    )
