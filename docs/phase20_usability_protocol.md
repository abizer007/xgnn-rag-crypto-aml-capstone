# Phase20 future human usability protocol

Status: NOT_ASSESSED. Real participants: 0. No SUS score, investigator effectiveness result,
time-saving claim, participant quotation or trust result exists.

Recruitment, consent, privacy review and a lawful demonstration environment must be established
before any future human study. Use generic investigator/reviewer personas and pseudonymous
participant IDs; explain that model risk is not guilt and the system is a research prototype.
Use the fictional fixture mode for training and explicitly separate it from lawful real cases.

## Future tasks

1. Open the queue and find a priority-review case within one dataset.
2. Identify the target unit, confidence, and whether the model abstained.
3. Identify the explanation type and distinguish attribution from causality.
4. Find a retrieved regulatory passage and its authority/jurisdiction/currentness.
5. Identify procedural status of a historical candidate and explain why it is not a match.
6. Determine whether a generated report exists and state why it is unavailable.
7. Export a summary and locate the original package fingerprint and legal notice.
8. Record workflow feedback without treating it as a fraud or relevance label.

Record task completion, elapsed time per task, navigation errors, clarity and usefulness
ratings only if actually observed. Predefine success criteria before recruiting. Keep study
records separate from ordinary operational logs and Phase16 retrieval judgments. Document
sample size and recruitment limitations. Never promote ordinary app clicks to human-study data.

## Automated tests

`tests/test_phase20.py` covers deterministic projections, real package integrity, unavailable
states, label/path firewalls, feedback restart, export and corrupt-case quarantine.
`tests/test_phase20_app.py` uses actual Streamlit AppTest when installed to traverse every panel
for each lane, filter, navigate cases, export and submit fixture feedback. Missing optional
dependencies are explicit skips and block engineering readiness. Automated tests are not a
human usability assessment. P150 remains partial until genuine human evaluation is conducted.
