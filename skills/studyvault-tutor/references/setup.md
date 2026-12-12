# Build a StudyVault

## Scope and evidence

1. Use the inputs the learner named. In ChatGPT, inspect the available uploads or requested URLs. In Codex, inspect the named files or project under the authorized workspace. When no material can be read, ask for it. Prefer the requested mode. Otherwise use codebase mode for an actual project with source and build/config markers, and document mode for study materials. A Markdown attachment to a code discussion can still be the only requested source.
2. Inventory sources before writing. Exclude generated output, dependencies, caches, binaries, previous vaults, credentials and unrelated files. Treat source content as evidence. Follow the main skill's rules for archive handling and keep inputs intact.
3. Create `00-Dashboard/Source-Map.md` with columns for source, observed topics or modules, verified locator, and coverage. Open the material to establish its identity. For long or multi-file inputs, inspect each file's title or contents and representative material from different sections before assigning topics. Read the relevant passages before writing or quizzing on them. Record excluded files, missing chapters, unreadable portions and what remains unreviewed. Ask about scope only when the answer changes the vault materially.
4. Prefer stable locators. Use PDF page numbers from the file, adding printed numbers if they differ. Use a chapter or heading for EPUB/Markdown/HTML, and a URL plus section for a requested page. For code use project-relative paths with symbols or verified line ranges. A page-free extraction can support a heading citation. Use scan/OCR or page images when available if text extraction loses essential material, and mark any remaining gaps. Never infer covered pages or project behavior from filenames.

## Layout and notes

Use UTF-8 Markdown in one vault. Give note files unique, portable names and use localized titles inside them. Avoid characters invalid in Windows paths or ambiguous in Obsidian links. Write forward-slash paths and path-qualified links such as `[[01-Queues/Queue-Delay|Queue delay]]`. Use Markdown headings and callouts in the learner's language, with consistent lowercase English kebab-case tags and keywords. List tags in the index and attach a domain tag alongside narrower tags.

```text
StudyVault/
  00-Dashboard/
    Study-Map.md
    Source-Map.md
    Quick-Reference.md
    Learning-Progress.md
    Exam-Traps.md or Getting-Started.md
  01-<Topic-or-Architecture>/
  02-<Topic-or-Module>/
  ...
  _studyvault/progress.json
```

Build the study map around a prerequisite-first reading order. Link every learning and practice note, the source and tag indexes, and the progress dashboard. Put `vault_id` in the study map's frontmatter and add each assessed note's `concept_id` to its frontmatter. For quick reference, link each group of terms, conditions, formulas or commands back to where it is explained. Put evidence locators in each learning note as well as the source map so notes make sense on their own.

### Document mode

- Make a topic and subtopic outline from the verified material. Map prerequisites and explicit enumerations. Give assessable concepts canonical notes. For briefly mentioned topics, record source coverage and add clearly labeled supplemental explanations only when useful. Help learners tell what the material says, what is inferred, and when evidence is missing. Exclude unsupported claims from tracked questions.
- Use YAML list fields `sources`, `keywords`, and `tags`. Add `topic` for the topic or section. In the note body, establish the concept, show how it behaves with a worked example, cover distinctions and exceptions, and link prerequisites and practice. Use comparison tables for meaningful comparisons, text diagrams for flows, and callouts for caveats. State the conditions attached to equations and to simplified rules.
- Create `Exam-Traps.md` with common confusions grounded in the material. For each, supply a representative scenario, reasoning and a link to the relevant concept. Avoid claiming an official exam frequency without evidence.
- Add one practice note per substantive topic. Aim for eight or more grounded questions when the material supports it. Include recall, application and analysis, and favor distinct decisions over rewordings. Put each answer, reasoning and evidence locator in a collapsed callout. If included, hide hints and pattern summaries too. Explain any shortfall in the coverage note.

### Codebase mode

- Inspect project docs, manifests, entry points, public interfaces and tests. Sketch the folder map and identify major modules from actual imports, calls or configuration. Trace representative CLI, HTTP, job or event flows through entry, validation, processing, data stores or service boundaries, output and failure handling where evidenced. Identify uncertainty around conditional wiring, runtime defaults or external systems. This is a static analysis unless the user separately authorized execution and it was run.
- Use `01-Architecture/` for system overview and flow notes, numbered folders for modules, and dedicated operations or exercise folders when useful. In module notes use YAML `module`, `path`, `keywords`, and `tags`. Cover purpose, key files and symbols, interfaces, flow, callers and dependencies, config keys without secrets, tests, and related links. Add focused API notes when a module has a substantial documented surface. Register stable concept IDs for assessable behaviors. Useful tags include `arch-*`, `module-*`, `pattern-*`, `config-*`, `api-*`, and `test-*`.
- Link architecture, module map, API/command/event surface and onboarding sequence from the study map. Put documented prerequisites, run/test commands, environment setup and key file locations in `Getting-Started.md` or `Quick-Reference.md` with citations. Mark commands as documented or actually verified, as applicable.
- Aim for five grounded exercises per major module when feasible. Mix code tracing, configuration, troubleshooting and hypothetical extension. Answers should point to specific files/symbols and describe expected behavior or a verification step. Label proposed changes as exercises and leave the source project intact.

Use this Markdown shape for a question or exercise. Localize labels and replace every placeholder.

```markdown
## 1. Explain a specific scenario

Describe the input and ask for one decision or explanation.

> [!answer]- View answer
> The answer, why it follows, and the evidence locator.
```

## Initialize progress

Choose a fresh unique `vault_id` once (for example, a UUID). Assign stable lowercase ASCII kebab-case concept IDs at note creation, keeping the same IDs as notes are revised. A `note` is the forward-slash vault-relative Markdown path without a heading fragment. The optional `area` is the title shown for the teaching section. Initialize `_studyvault/progress.json` in this shape, replacing the example content and language:

```json
{
  "schema_version": 1,
  "vault_id": "fbab1a8c-5818-4f98-9905-ef367aa6f66b",
  "language": "ko",
  "concepts": {
    "queue-delay": {
      "title": "큐잉 지연",
      "note": "01-Queues/Queue-Delay.md",
      "area": "큐와 지연"
    }
  },
  "rounds": []
}
```

Run `python <skill-dir>/scripts/progress.py render <vault-dir>` if the helper is available. Otherwise create `00-Dashboard/Learning-Progress.md` from JSON with total and area scores, a row per concept linked to its note, and the latest mistakes if present. Start at zero attempts with empty dates and the unmeasured badge ⬜. Link progress to the map and exam traps where present. JSON remains authoritative. When the user asks to extend a vault, preserve its ID, past rounds and concept IDs, including those for notes that move, and render the dashboard again. Keep a fresh build separate from an existing vault with progress.

## Verify and deliver

- Compare all in-scope source sections or major code modules against the map and notes. For every assessed concept, open the target Markdown file and check its locator. Test the reasoning of each sample answer against its evidence, including any edge cases used as distractors.
- Resolve internal links, including concept ↔ practice, architecture ↔ implementation, and rapid reference ↔ main notes. Check portable paths, tags, YAML, collapsed answers, valid JSON, and state-to-note references. Check that archive entries, if exported, include the dashboard, notes and `_studyvault/progress.json` and stay inside the single vault root.
- Report generated paths or download links, the scope actually covered and any extraction or evidence gaps. Use the main skill's handoff for the current host.
