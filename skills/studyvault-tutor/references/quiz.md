# Quiz and review a StudyVault

Use the learner's language throughout. When resuming, first read the selected vault's `_studyvault/progress.json`. If available, run `python <skill-dir>/scripts/progress.py show <vault-dir>` for the validated totals and current statuses. Resolve each selected concept to its study note and evidence locator. If the saved file is malformed, ask for the latest valid copy before updating it. For a `progress.json` paired with loose notes, match their paths or declared concept IDs against the index and compare the vault ID if available. Ask which material to use if the match is ambiguous.

When the learner wants to quiz first from a new source, use the [setup reference](setup.md) to create a minimal vault with a study map, concept notes for the material sampled, evidence locators, and empty v1 state. Write it locally or prepare the note bodies in chat. Use real note paths in the concept index. Show the questions first and include these notes or their ZIP with the first graded checkpoint so the learner can resume from it.

## Choose the session

Honor a requested mode or area directly. If the learner only asks to start, offer relevant choices in plain chat with a short description of their targets. A request to inspect the dashboard needs only the progress summary.

| Mode value | When to offer | Selection and difficulty |
| --- | --- | --- |
| `diagnostic` | There are unmeasured concepts | Sample across unmeasured areas and give priority to untested concepts. A typical round uses two easy, one medium and one hard question. |
| `drill` | There are recent misses or weak areas | Prioritize unresolved concepts and use the saved mistake to test the same idea in a new situation. A typical round uses one medium and three hard questions. |
| `section` | Any time | Use the chosen area and the requested difficulty. If unspecified, mix recall, interpretation and application. |
| `hard-review` | All areas are measured and at least 🟩, or the learner explicitly requests a hard review | Combine related concepts across sections and probe boundary conditions. Assign one primary concept to each question for scoring. |

Grade area mastery using cumulative correct answers over attempts. The badges are ⬜ unmeasured, 🟥 0–39%, 🟨 40–69%, 🟩 70–89%, and 🟦 90–100%. A concept is unresolved when its latest answer was wrong and resolved when its latest answer was right. An earlier mistake can still guide review after a concept is resolved.

## Present the round

1. Create exactly four questions with four options, A–D, and one defensible correct answer each. Use a single concept ID per question. Spread the correct positions and avoid a predictable pattern. Keep all options similar in specificity, length and tone. Use plausible distractors, neutral headings and no hints or suggested answers.
2. Take each item from an inspected note and its evidence. Vary recall, comparison, behavior prediction and diagnosis. For drill questions, change the scenario or reasoning step while testing the original confusion. If the evidence cannot support four fair questions, explain the gap and ask for the missing material before starting a tracked round.
3. Before posting, determine each answer, area, concept ID and evidence locator. Use a fresh round ID (for example, a UUID) for this set of questions. Keep the answer key out of the message, vault and public attachments. Send questions as numbered text and ask for one choice per number, for example `1B 2D 3A 4C`. A learner may submit in multiple messages. If a response is ambiguous, incomplete, duplicated or out of range, ask for the affected choices without grading or saving any portion.

## Grade and save

Show the learner's answer, the correct option and correctness for each question. Explain missed concepts briefly, linking to each relevant note or supplying its evidence locator. Describe the misconception implied by the option without assuming the learner's reasoning. If a question proves ambiguous or unsupported, replace it and wait for the replacement answer before recording a complete four-question round. If the learner requests the answer key before submitting, it can be discussed as an unscored practice round.

Prepare a round JSON payload after all four answers are valid. Use the date of grading and preserve question order. The optional `error` for a wrong answer briefly states the confusion and the correction.

```json
{
  "round_id": "113ae9ef-29bb-463d-b77a-04cfcad30b7f",
  "date": "2026-12-12",
  "mode": "section",
  "entries": [
    {"concept_id": "queue-delay", "correct": true},
    {"concept_id": "buffer-size", "correct": false, "error": "Confused buffering capacity with the service rate. The former limits how many items can wait."},
    {"concept_id": "queue-delay", "correct": true},
    {"concept_id": "buffer-size", "correct": true}
  ]
}
```

When available, use `python <skill-dir>/scripts/progress.py record <vault-dir> <round.json>`. A retry uses the same round ID and identical content. If a conflicting record already has this ID, investigate the selected snapshot before changing progress. If the state saved and dashboard generation was interrupted, use `python <skill-dir>/scripts/progress.py render <vault-dir>` to rebuild the dashboard from the saved state.

For a host without the helper, keep the complete v1 JSON document and append one round in memory after checking the vault ID, unique round IDs, known concept IDs, exact four entries and Boolean results. A matching ID with identical content is already recorded. If the same ID has different content, stop the update until the conflict is resolved. Preserve all previous rounds and concept metadata. Recalculate `00-Dashboard/Learning-Progress.md` from the resulting state:

- Initialize every indexed concept, including untested concepts. Group them by `area` or the note's parent folder. Walk entries in date order, breaking date ties by round order and then question order. Increase attempts for every entry and correct count for each correct entry. The last entry sets the latest date and resolved status. Keep the latest recorded mistake note even if the concept is now resolved.
- Show counts, percentage and badge for each area and for the vault total. Divide summed correct counts by summed attempts and round down to a whole percent. Leave the percentage blank for zero attempts. Show a linked row per concept with calls to its study note, counts, latest test date and status. Keep the latest mistake per concept in the notes below. If writing files, commit the canonical JSON before regenerating the dashboard. Confirm that counts equal the entries and the correct flags before offering the updated files.

Use the file handoff in the main skill. Show the round score and an optional next focus. Preserve the vault ID and untouched notes across sessions. When the workspace only allows text, give copyable updated file contents and label them with their vault-relative paths. Resume in a new chat from saved files or a user-provided snapshot.
