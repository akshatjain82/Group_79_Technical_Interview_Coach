# Group 79 – Technical Interview Practice Coach

**Course:** BITS Pilani WILP – M.Tech AI/ML  
**Assignment:** Conversational AI – Assignment 1, Phase I  
**Project ID:** P08 – Technical Interview Practice Coach  
**Selected capabilities:** L4 – Tool/Function Calling; L5 – Conversation Memory  
**Application:** Python + Streamlit + SQLite

---

## 1. Project purpose

The Technical Interview Practice Coach is a prototype conversational application that helps a candidate practise technical interview questions across selected domains and difficulty levels.

The application supports:
- Starting an interview for a selected technical category and difficulty.
- Presenting an eligible question from a small synthetic question bank.
- Accepting an answer and confidence rating.
- Evaluating the answer with a callable, rubric-oriented evaluation function (L4).
- Showing a score, matched concepts, missing concepts and improvement feedback.
- Asking a contextual clarification based on concepts missing from the previous evaluation.
- Saving submitted question/answer/evaluation turns in SQLite and retrieving them when a session is resumed (L5).

The current evaluator and clarification logic are deterministic, rule-based prototype components. This is an academic demonstration, not a production hiring or candidate-screening system.

## 2. Architecture

### 2.1 Logical architecture

```text
Candidate
   |
   v
Streamlit UI (app.py)
   |
   v
Conversation Orchestrator
   |-----------------------------|
   |                             |
   v                             v
Question Bank / Domain Model     L5 Conversation Memory
(category, difficulty,           SQLite database
question selection)              (sessions and submitted turns)
   |
   v
L4 Answer Evaluation Function
(structured score, matched concepts,
missing concepts and feedback)
   |
   v
Contextual clarification / next question
   |
   v
Streamlit response and saved session history
```

### 2.2 Component responsibilities

| Component | Responsibility |
|---|---|
| Streamlit UI (`app.py`) | Collects interview settings and candidate answers; displays questions, evaluation feedback, clarification prompts and saved history. |
| Domain model and question bank | Defines interview categories, difficulty levels, question/session/answer records and question-selection rules. |
| Evaluation function (L4) | Evaluates an answer and returns structured feedback including score, component scores, matched concepts, missing concepts, evaluation method and limitations. |
| Conversation orchestrator | Coordinates session start, question selection, answer submission, evaluation, contextual clarification, continuation and session resumption. |
| SQLite memory (L5) | Persists session metadata and submitted turns; retrieves history and recent context when a session is resumed. |

### 2.3 Selected capability mapping

- **L4 – Tool/function calling:** The orchestrator invokes the answer-evaluation function as a callable component and consumes its structured result to produce feedback and a contextual clarification.
- **L5 – Conversation memory:** The application stores submitted turns and session information in SQLite and retrieves the saved history when a session is resumed.

## 3. Prerequisites

- Windows 10 or Windows 11.
- Anaconda or Miniconda installed.
- Python 3.11 or newer recommended.
- Git, if cloning the project repository.
- A modern web browser.
- The project source files and question-bank data.

The application uses SQLite through Python's `sqlite3` library. A separate SQLite server is not required.

## 4. Environment setup

Open **Anaconda Prompt**.

Create and activate the environment if it does not already exist:

```bat
conda create -n group79-interview python=3.11 -y
conda activate group79-interview
```

If the team has committed an environment specification or dependency file, use that file as the authoritative environment definition. For example:

```bat
conda env create -f environment.yml
conda activate group79-interview
```

Do not create a second environment if `group79-interview` is already configured and working.

## 5. Installation

### 5.1 Move to the project directory

For the current Windows development setup:

```bat
cd /d "C:\Users\akshat.j\Conversational AI\Assignment 1\Group_79_Technical_Interview_Coach"
```

### 5.2 Install the application dependency

Activate the project environment, then install Streamlit:

```bat
conda activate group79-interview
python -m pip install streamlit
```

If the repository contains a committed `requirements.txt`, install the complete pinned dependency set instead:

```bat
python -m pip install -r requirements.txt
```

The committed dependency file, when present, should be kept in sync with the environment used for the demonstration.

## 6. Run the application

From the project root, run:

```bat
conda activate group79-interview
streamlit run app.py
```

If the `streamlit` command is not found, use:

```bat
python -m streamlit run app.py
```

Streamlit prints a local URL in the terminal; it is normally:

```text
http://localhost:8501
```

Open that URL in a browser. Keep the terminal running while using the application. To stop the server, return to Anaconda Prompt and press `Ctrl+C`.

## 7. Expected input and output

### 7.1 Expected inputs

The candidate is expected to provide/select:
- Candidate label or display name (use synthetic/demo data).
- Target role, where the UI requests it.
- Interview category: Python, Data Structures & Algorithms, Machine Learning, Deep Learning, or SQL & Databases.
- Difficulty: Beginner, Intermediate, or Advanced.
- A non-empty answer to the displayed technical question.
- Confidence rating from 1 to 5, where requested.
- A session ID when resuming an existing session.

### 7.2 Expected outputs

For a valid answer, the application displays:
- Evaluation score (out of 5).
- Component scores, where available.
- Matched concepts and missing concepts.
- Feedback and evaluator-method/limitation information.
- A clarification prompt based on missing concepts, where applicable.
- Saved answer attempts and session history.

When a session is resumed, previously submitted turns should be retrieved from SQLite. If no question is available for the selected category/difficulty combination, the application should handle the condition gracefully and complete the session rather than crash.

### 7.3 Example interaction

1. Select **SQL & Databases** and **Beginner**.
2. Start an interview.
3. Answer the question about the difference between `WHERE` and `HAVING`.
4. Review the evaluation score and identified/missing concepts.
5. Respond to the clarification prompt.
6. Review the second evaluation and confirm that both attempts appear in saved history.
7. Restart Streamlit, resume using the same session ID and verify that the submitted attempts remain available.

## 8. Tests and recorded results

The following executions were recorded during Phase I development. Test results are prototype evidence, not a claim of exhaustive testing.

| Test / scenario | Observed result | Recorded status |
|---|---|---|
| Start Python Beginner interview | Session created and question `PY-B-001` selected. | PASS |
| Submit Python answer and evaluate | Browser run: first answer scored 1.09/5; missing concepts were displayed. | PASS |
| Contextual clarification | Clarification prompt was based on concepts missing from the first evaluation. | PASS |
| Submit clarification answer | Second answer scored 5.00/5; two attempts appeared in history. | PASS |
| Resume Python session | Saved attempts were retrieved. | PASS |
| Restart persistence | User confirmed submitted attempts remained after stopping/restarting Streamlit and resuming the session. | PASS |
| Empty answer | Rejected with `Answer must be a non-empty string.` | PASS |
| No eligible question | Deep Learning / Advanced returned no question and the session completed gracefully. | PASS |
| SQL Beginner interview | First answer scored 2.67/5; clarification attempt scored 5.00/5. | PASS |
| SQL history and restart | Both SQL attempts remained visible after restart and session resumption. | PASS |
| Orchestrator start/evaluate/clarify/resume/no-question scenarios | Five notebook-level functional scenarios passed. | PASS |
| Confidence outside 1–5 | Notebook-level test rejected confidence value 6 with a `ValueError`. | PASS |

### Important test interpretation

- The notebook/orchestrator Python score of **0.45/5** belongs to a separate execution from the Streamlit browser Python score of **1.09/5**. They are not the same interview run.
- The SQL first-answer score of **2.67/5** illustrates a limitation of deterministic phrase matching: the submitted answer included relevant explanations, but the evaluator did not match all expected phrases. The score should not be interpreted as a definitive measure of candidate knowledge.
- The confidence value `6` negative test was executed at notebook/orchestrator level; it is not represented as a browser UI test.
- Retain the original screenshots, notebook output JSON and application test report in the team's evidence folder/repository.

## 9. Limitations and known issues

1. **Deterministic evaluation:** The evaluator uses keyword/phrase matching and simple rules. It is not a semantic evaluator and may miss valid synonyms or paraphrases.
2. **Score interpretation:** Presence of a keyword does not prove that a concept is correctly understood. Scores are indicative prototype feedback only.
3. **Rule-based clarification:** Follow-up prompts are generated from missing concepts using rules; they are not generated by an LLM.
4. **Small question bank:** The current question bank contains a limited set of synthetic questions. Some category/difficulty combinations have no eligible question.
5. **Pending question state:** A selected but unanswered pending question is held in process memory. It may be lost if the Streamlit process restarts before the candidate submits an answer.
6. **Prototype security:** Authentication, authorization, production-grade privacy controls and deployment hardening are outside the current Phase I scope.
7. **Human review:** The evaluation output should not be used as the sole basis for hiring, candidate ranking or employment decisions.

## 10. Team ownership

The following is the **proposed Phase I module ownership split**. Each member should confirm that the allocation matches the code they actually implemented and tested. Add verified Git commit IDs and demonstration timestamps to the final submission; do not treat this plan as evidence of a commit or contribution by itself.

| Member | BITS registration number | Planned ownership |
|---|---|---|
| Akshat Jain (Coordinator) | 2025AA05010 | Conversation orchestration and Streamlit integration |
| Sathish Kumar R | 2025AA05083 | Question bank and domain model |
| Sridhar S | 2025AA05040 | L4 rubric-based answer evaluation |
| Amit Kumar | 2023AC05224 | L5 SQLite conversation memory |

Each member should be able to explain their owned module, demonstrate a relevant execution, describe one actual technical challenge and its resolution, and point to the corresponding Git commit or pull request.

## 11. Repository and evidence checklist

Before submitting the project, verify that the repository includes:
- `README.md` (this document).
- `app.py` and the reusable Python source modules.
- The question-bank data file.
- Notebooks used to develop and integrate the modules.
- A committed dependency/environment specification.
- Test logs and original screenshots/transcripts.
- Git history and a Phase I tag/snapshot.
- The final report and the permitted demonstration link, if the group chooses to keep them in the repository.

Use only synthetic/demo candidate data. Do not commit passwords, API keys, personal data, private database contents or other secrets.

---

**Project:** Group 79 – P08 Technical Interview Practice Coach  
**Status:** Phase I academic prototype  
