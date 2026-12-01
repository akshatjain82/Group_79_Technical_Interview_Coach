# Group 79 -- Technical Interview Practice Coach

**Course:** BITS Pilani WILP -- M.Tech AI/ML\
**Assignment:** Conversational AI -- Assignment 1, Phase I\
**Project ID:** P08 -- Technical Interview Practice Coach\
**Selected capabilities:** L4 -- Tool/Function Calling; L5 --
Conversation Memory\
**Application stack:** Python 3.11, Streamlit, SQLite\
**Project status:** Phase I academic prototype

------------------------------------------------------------------------

## 1. Project purpose

The Technical Interview Practice Coach is a prototype conversational
application that helps a candidate practise technical interview
questions across selected domains and difficulty levels.

The application supports:

-   Starting an interview for a selected technical category and
    difficulty.
-   Presenting an eligible question from a small synthetic question
    bank.
-   Accepting an answer and confidence rating.
-   Evaluating the answer with a callable, rubric-oriented evaluation
    function (L4).
-   Showing a score, matched concepts, missing concepts and improvement
    feedback.
-   Asking a contextual clarification based on concepts missing from the
    previous evaluation.
-   Saving submitted question/answer/evaluation turns in SQLite and
    retrieving them when a session is resumed (L5).

The current evaluator and clarification logic are deterministic,
rule-based prototype components. The application does not currently use
an LLM for answer evaluation or follow-up generation. This is an
academic demonstration, not a production hiring or candidate-screening
system.

## 2. Architecture

### 2.1 Logical architecture

``` text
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

  -----------------------------------------------------------------------
  Component                           Responsibility
  ----------------------------------- -----------------------------------
  Streamlit UI (`app.py`)             Collects interview settings and
                                      candidate answers; displays
                                      questions, evaluation feedback,
                                      clarification prompts and saved
                                      history.

  Domain model and question bank      Defines interview categories,
                                      difficulty levels,
                                      question/session/answer records and
                                      question-selection rules.

  Evaluation function (L4)            Evaluates an answer and returns
                                      structured feedback including
                                      score, component scores, matched
                                      concepts, missing concepts,
                                      evaluation method and limitations.

  Conversation orchestrator           Coordinates session start, question
                                      selection, answer submission,
                                      evaluation, contextual
                                      clarification, continuation and
                                      session resumption.

  SQLite memory (L5)                  Persists session metadata and
                                      submitted turns; retrieves history
                                      and recent context when a session
                                      is resumed.
  -----------------------------------------------------------------------

### 2.3 Selected capability mapping

-   **L4 -- Tool/function calling:** The orchestrator invokes the
    answer-evaluation function as a callable component and consumes its
    structured result to produce feedback and a contextual
    clarification.
-   **L5 -- Conversation memory:** The application stores submitted
    turns and session information in SQLite and retrieves the saved
    history when a session is resumed.

## 3. Course lesson mapping

The course session titles used for the Phase I mapping are:

  -----------------------------------------------------------------------
  Mapping                 Official session title  Project relevance
  ----------------------- ----------------------- -----------------------
  L1 -- Session 1         Foundations of          Goal-directed interview
                          Conversational and      flow, user inputs,
                          Agentic AI              turn-taking, validation
                                                  and controlled
                                                  responses.

  L2 -- Session 2         LLM Foundations         Recorded as the
                                                  relevant course
                                                  session. The current
                                                  prototype does not call
                                                  an LLM; evaluation and
                                                  clarification are
                                                  deterministic and
                                                  rule-based.

  L3 -- Session 3         System Architecture for Modular Streamlit
                          Real-World              interface,
                          Conversational AI       orchestrator,
                                                  domain/question bank,
                                                  callable evaluator,
                                                  SQLite persistence and
                                                  error handling.

  L4                      Tool/Function Calling   Callable
                                                  answer-evaluation
                                                  function returning
                                                  structured evaluation
                                                  output.

  L5                      Conversation Memory     SQLite persistence and
                                                  retrieval of session
                                                  history and submitted
                                                  turns.
  -----------------------------------------------------------------------

## 4. Prerequisites

-   Windows 10 or Windows 11 (the documented development environment).
-   Anaconda or Miniconda installed.
-   Python 3.11 recommended.
-   Git, if cloning the project repository.
-   A modern web browser.
-   The project source files and question-bank data.

The application uses SQLite through Python's standard-library `sqlite3`
module. A separate SQLite server is not required.

## 5. Get the project

Clone the repository and move into the project directory:

``` bat
git clone https://github.com/akshatjain82/Group_79_Technical_Interview_Coach.git
cd Group_79_Technical_Interview_Coach
```

If you have already downloaded or cloned the repository, open Anaconda
Prompt in the project root.

## 6. Environment setup and installation

### 6.1 Create and activate the Conda environment

If the environment does not already exist:

``` bat
conda create -n group79-interview python=3.11 -y
conda activate group79-interview
```

If `group79-interview` is already configured and working, activate it
instead of creating another environment:

``` bat
conda activate group79-interview
```

### 6.2 Install project dependencies

From the project root, install the dependencies listed in the committed
`requirements.txt`:

``` bat
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

The `requirements.txt` file should be kept in sync with the packages
required by the application, notebooks and tests. Python
standard-library modules such as `sqlite3`, `json`, `datetime`,
`dataclasses` and `pathlib` do not need separate installation.

## 7. Run the application

From the project root, with the Conda environment activated:

``` bat
streamlit run app.py
```

If the `streamlit` command is not found, use:

``` bat
python -m streamlit run app.py
```

Streamlit prints a local URL in the terminal. It is normally:

``` text
http://localhost:8501
```

Open that URL in a browser. Keep the terminal running while using the
application. To stop the server, return to Anaconda Prompt and press
`Ctrl+C`.

## 8. Expected inputs and outputs

### 8.1 Expected inputs

The candidate is expected to provide or select:

-   Candidate label or display name (use synthetic/demo data).
-   Target role, where the UI requests it.
-   Interview category: Python, Data Structures & Algorithms, Machine
    Learning, Deep Learning, or SQL & Databases.
-   Difficulty: Beginner, Intermediate, or Advanced.
-   A non-empty answer to the displayed technical question.
-   Confidence rating from 1 to 5, where requested.
-   A session ID when resuming an existing session.

### 8.2 Expected outputs

For a valid answer, the application displays:

-   Evaluation score (out of 5).
-   Component scores, where available.
-   Matched concepts and missing concepts.
-   Feedback and evaluator-method/limitation information.
-   A clarification prompt based on missing concepts, where applicable.
-   Saved answer attempts and session history.

When a session is resumed, previously submitted turns should be
retrieved from SQLite. If no question is available for the selected
category/difficulty combination, the application should handle the
condition gracefully and complete the session rather than crash.

### 8.3 Example interaction

1.  Select **SQL & Databases** and **Beginner**.
2.  Start an interview.
3.  Answer the question about the difference between `WHERE` and
    `HAVING`.
4.  Review the evaluation score and identified/missing concepts.
5.  Respond to the clarification prompt.
6.  Review the second evaluation and confirm that both attempts appear
    in saved history.
7.  Restart Streamlit, resume using the same session ID and verify that
    the submitted attempts remain available.

## 9. Conversational use cases exercised

The Phase I scenarios represent five different user goals:

  -----------------------------------------------------------------------
  Use case                Distinct user goal      Executed scenario
  ----------------------- ----------------------- -----------------------
  UC-01 -- Python concept Explain and compare     Python Beginner -- list
  practice                Python data types.      versus tuple.

  UC-02 -- SQL query      Explain row-level       SQL Beginner -- `WHERE`
  reasoning               versus group-level      versus `HAVING`.
                          filtering.              

  UC-03 -- DSA            Explain an algorithm    DSA Advanced --
  problem-solving         and its complexity.     linked-list cycle
                                                  detection.

  UC-04 -- Machine        Explain overfitting and ML Intermediate --
  Learning concept        ways to mitigate it.    overfitting and
  diagnosis                                       mitigation.

  UC-05 -- Interview      Retrieve and review a   Resume and review a
  review and continuity   completed interview     saved ML interview
                          without submitting a    session.
                          new answer.             
  -----------------------------------------------------------------------

UC-01 to UC-04 exercise different technical problem types and
domain-specific concepts. UC-05 is a separate memory/review task that
retrieves previously submitted work. The corresponding screenshots and
transcripts are maintained in the project's evidence folders.

## 10. Tests and recorded results

The following executions were recorded during Phase I development. Test
results are prototype evidence, not a claim of exhaustive testing.

### 10.1 Functional and UI scenarios

  -----------------------------------------------------------------------
  Test / scenario         Observed result         Recorded status
  ----------------------- ----------------------- -----------------------
  Start Python Beginner   Session created and     PASS
  interview               question `PY-B-001`     
                          selected.               

  Submit Python answer    Browser run: first      PASS
  and evaluate            answer scored 1.09/5;   
                          missing concepts were   
                          displayed.              

  Contextual              Clarification prompt    PASS
  clarification           was based on concepts   
                          missing from the first  
                          evaluation.             

  Submit clarification    Second answer scored    PASS
  answer                  5.00/5; two attempts    
                          appeared in history.    

  Resume Python session   Saved attempts were     PASS
                          retrieved.              

  Restart persistence     Submitted attempts      PASS
                          remained after          
                          stopping/restarting     
                          Streamlit and resuming  
                          the session.            

  SQL Beginner interview  First answer scored     PASS
                          2.67/5; clarification   
                          attempt scored 5.00/5.  

  SQL history and restart Both SQL attempts       PASS
                          remained visible after  
                          restart and session     
                          resumption.             

  DSA Advanced interview  Linked-list             PASS -- workflow;
                          cycle-detection         evaluator limitation
                          question was evaluated; observed
                          two attempts were       
                          saved. Both attempts    
                          scored 2.92/5,          
                          illustrating evaluator  
                          limitations.            

  ML Intermediate         Overfitting question    PASS -- workflow;
  interview               was evaluated; first    evaluator limitation
                          answer scored 1.17/5    observed
                          and second answer       
                          scored 3.83/5. Both     
                          attempts were saved.    

  Resume and review saved Both previous ML        PASS
  ML session              attempts and            
                          evaluations were        
                          retrieved; no new       
                          answer turn was         
                          created.                

  No eligible question    Deep Learning /         PASS
                          Advanced returned no    
                          question and the        
                          session completed       
                          gracefully.             
  -----------------------------------------------------------------------

### 10.2 Negative and edge tests

  --------------------------------------------------------------------------------------
  Test                    Expected/observed result               Recorded status
  ----------------------- -------------------------------------- -----------------------
  Empty answer            Rejected with                          PASS
                          `Answer must be a non-empty string.`   

  Confidence outside 1--5 Notebook/orchestrator-level test       PASS
                          rejected confidence value `6` with a   
                          `ValueError`. This was not a browser   
                          UI test.                               

  No eligible question    The application completed the session  PASS
                          gracefully without crashing.           
  --------------------------------------------------------------------------------------

### 10.3 Automated test suite

The recorded automated test run on 1 December 2026 used Windows, Python
3.11.18 and pytest 9.2.0.

Command:

``` bash
python -m pytest -v
```

Recorded result: **18 passed in 0.54 seconds**.

  ---------------------------------------------------------------------------------------------
  Test module                                    Tests passed Coverage
  ------------------------------ ---------------------------- ---------------------------------
  `tests/test_domain.py`                                  6/6 Question validation, selection
                                                              filters, prior-question
                                                              exclusion, answer validation and
                                                              boolean confidence rejection.

  `tests/test_evaluation.py`                              4/4 Structured evaluator output,
                                                              empty-answer rejection,
                                                              required-field validation and
                                                              text normalization.

  `tests/test_memory.py`                                  4/4 SQLite session/turn persistence,
                                                              recent-context retrieval,
                                                              unknown-session and
                                                              invalid-status handling.

  `tests/test_orchestrator.py`                            4/4 Start/evaluate/clarify/persist,
                                                              empty answer, boolean confidence
                                                              and unknown-session rejection.

  **Total**                                         **18/18** **All recorded automated tests
                                                              passed.**
  ---------------------------------------------------------------------------------------------

### 10.4 Important test interpretation

-   The notebook/orchestrator Python score of **0.45/5** belongs to a
    separate execution from the Streamlit browser Python score of
    **1.09/5**. They are not the same interview run.
-   The SQL first-answer score of **2.67/5** illustrates a limitation of
    deterministic phrase matching: the submitted answer included
    relevant explanations, but the evaluator did not match all expected
    phrases. The score should not be interpreted as a definitive measure
    of candidate knowledge.
-   The DSA and ML runs also exposed phrase-matching limitations. A
    workflow test passing does not mean the evaluator's semantic
    judgement is accurate.
-   The confidence value `6` negative test was executed at
    notebook/orchestrator level; it is not represented as a browser UI
    test.
-   Retain the original screenshots, notebook output JSON and
    application test report in the team's evidence folder/repository.

## 11. Limitations and known issues

1.  **Deterministic evaluation:** The evaluator uses keyword/phrase
    matching and simple rules. It is not a semantic evaluator and may
    miss valid synonyms or paraphrases.
2.  **Score interpretation:** Presence of a keyword does not prove that
    a concept is correctly understood. Scores are indicative prototype
    feedback only.
3.  **Rule-based clarification:** Follow-up prompts are generated from
    missing concepts using rules; they are not generated by an LLM.
4.  **Small question bank:** The current question bank contains a
    limited set of synthetic questions. Some category/difficulty
    combinations have no eligible question.
5.  **Pending question state:** A selected but unanswered pending
    question is held in process memory. It may be lost if the Streamlit
    process restarts before the candidate submits an answer.
6.  **Prototype security:** Authentication, authorization,
    production-grade privacy controls and deployment hardening are
    outside the current Phase I scope.
7.  **Human review:** The evaluation output should not be used as the
    sole basis for hiring, candidate ranking or employment decisions.

## 12. Team ownership

The following is the **proposed Phase I module ownership split**. Each
member should confirm that the allocation matches the code they actually
implemented and tested. This proposed allocation is not, by itself,
evidence of an individual contribution. Add verified member-authored Git
commit IDs and demonstration timestamps to the final submission.

  -----------------------------------------------------------------------
  Member                  BITS registration       Proposed ownership
                          number                  
  ----------------------- ----------------------- -----------------------
  Akshat Jain             2025AA05010             Conversation
  (Coordinator)                                   orchestration and
                                                  Streamlit integration

  Sathish Kumar R         2025AA05083             Question bank and
                                                  domain model

  Sridhar S               2025AA05040             L4 rubric-based answer
                                                  evaluation

  Amit Kumar              2023AC05224             L5 SQLite conversation
                                                  memory
  -----------------------------------------------------------------------

Each member should be able to explain their owned module, demonstrate a
relevant execution, describe one actual technical challenge and its
resolution, and point to the corresponding Git commit or pull request.

## 13. Repository, release and evidence

**GitHub repository:**\
https://github.com/akshatjain82/Group_79_Technical_Interview_Coach

**Phase I release:**\
https://github.com/akshatjain82/Group_79_Technical_Interview_Coach/releases/tag/assignment-1-phase1

**Release tag:** `assignment-1-phase1`\
**Release title:** Assignment 1 -- Phase I Submission

The Phase I release is a repository snapshot. If additional code changes
are made after the release, verify that the final submission points to
the intended commit/tag.

### 13.1 Repository contents to verify

Before submission, verify that the repository includes:

-   `README.md` (this document).
-   `app.py` and reusable Python source modules.
-   The question-bank data file.
-   Notebooks used to develop and integrate the modules.
-   `requirements.txt` or the committed environment specification.
-   Test logs and original screenshots/transcripts.
-   Git history and the Phase I tag/release.
-   The final report and permitted demonstration link, if the group
    chooses to keep them in the repository.

### 13.2 Evidence folders

The project evidence is organized under:

-   `evidence/screenshots/` -- application screenshots.
-   `evidence/transcripts/` -- use-case and negative/edge-test
    transcripts.
-   `evidence/test_results/` -- notebook JSON outputs, test summaries
    and automated test evidence.

Check that every evidence filename referenced in the final report exists
in the repository and is accessible.

Use only synthetic/demo candidate data. Do not commit passwords, API
keys, personal data, private database contents or other secrets.

------------------------------------------------------------------------

**Project:** Group 79 -- P08 Technical Interview Practice Coach\
**Status:** Phase I academic prototype\
**Course:** BITS Pilani WILP -- Conversational AI
