---
name: research-benchmark-discoverer
description: "Find benchmarks, datasets, codebases, and evaluation protocols by updating a shared Research Context file and writing a Benchmark Discovery output file."
---

# Benchmark Discoverer

## Goal

Find evaluation resources relevant to the selected topic.

## Reads & Writes

- Reads: Direction, Problem, Topic, Artifact Index, Evidence, Open Questions
- Writes: Benchmark, Artifact Index, Evidence, Open Questions, Stage Log

## Functions

- Find or inspect benchmarks, datasets, leaderboards, and official code.
- Record recommended benchmark, metrics, evaluator, and supported claim scope.

## Constraints

- If benchmark discovery touches HF datasets, first check whether the local copy is complete and readable; if not, resume with `hfd.sh` in the same directory via the `screen` CLI, e.g. `screen -dmS <session_name> bash -lc '<hfd...>'`. Do not fail only because the download is slow or still running; only concrete non-time failures are blockers.

## Parameters

```yaml
research_context_path: Path to the shared Research Context markdown file
refine_mode: true | false, default false
reason: Required only when refine_mode is true; explains why this stage is being refined
parameters: Free-form optional parameters. The agent should infer useful fields such as paths, names, metrics, constraints, budget, run settings, output_dir, skill_workspace_path, and stage_output_path from this text.
```

## Context Rules

Use `research_context_path` as the shared pipeline state. Keep the original one-skill-one-core-section ownership model: each stage writes a concise, downstream-useful summary into its owned shared section, while detailed content lives in that stage's independent output file.

Skill workspace path rule: use `skill_workspace_path` if provided; else use `<directory-of-research_context_path>/skill-workspaces/<skill-name>/`. Create the folder if needed.

Output file path rule: use `stage_output_path` if provided; else write `<skill_workspace_path>/<skill-name>.md`. Even if `stage_output_path` points elsewhere, keep auxiliary artifacts, logs, search records, and temporary files inside `skill_workspace_path`.

If the shared context file is missing or empty, initialize it with exactly this format and preserve this section order:

```markdown
# Research Context

### Direction
TBD

### Problem
TBD

### Topic
TBD

### Benchmark
TBD

### Method Candidates
TBD

### Hypothesis
TBD

### Experiment Plan
TBD

### Claim Verification
TBD

### Final Conclusion
TBD

### Artifact Index
- TBD

### Evidence
#### Literature Evidence
- TBD

#### Benchmark Evidence
- TBD

#### Experimental Evidence
- TBD

#### Negative Evidence
- TBD

### Open Questions
- TBD

### Stage Log
- TBD
```

Ownership rules:

- Core sections are single-writer: `Direction` -> `research-direction-scoper`; `Problem` -> `research-problem-finder`; `Topic` -> `research-topic-selector`; `Benchmark` -> `research-benchmark-discoverer`; `Method Candidates` -> `research-method-candidate-generator`; `Hypothesis` -> `research-hypothesis-formulator`; `Experiment Plan` -> `research-experiment-decomposer`; `Claim Verification` -> `research-claim-verifier`; `Final Conclusion` -> `research-conclusion-synthesizer`.
- A skill may rewrite only its owned core section and its own `Artifact Index` entry.
- The owned core section should be a decision-grade handoff summary: selected decision, key constraints, metrics/baselines/resources needed by downstream stages, important rejected alternatives, and unresolved risks. Do not duplicate exhaustive tables, raw notes, or long derivations there; put those in the independent output file.
- `Artifact Index` is shared handoff metadata. Each skill owns only its own entry and should create or replace it after every successful run or refinement. It may contain output paths and workspace paths because it is an index, not research evidence.
- `Evidence`, `Open Questions`, and `Stage Log` are shared append-only sections in normal mode. Append entries under a skill-labeled prefix/subsection; do not rewrite other skills' entries.
- `Evidence` is research-level only: paper findings tied to citations, benchmark/protocol findings, validated experimental comparisons, negative/null results, and caveats that directly affect a research claim. Do not put routine file paths, commands, logs, API/tool failures, workspace notes, model/dataset/codebase paths, or generic stage rationale in `Evidence` unless the item itself directly supports or weakens a research claim.
- Put operational artifacts in the skill workspace, the independent output file, `Artifact Index`, or `Stage Log`, depending on whether they are detailed content, accepted handoff metadata, or execution history.
- If a later skill needs to correct an earlier core section, append a correction request to `Open Questions` and mention it in `Stage Log`; do not silently overwrite the earlier section.

Artifact Index entry shape:

```markdown
- <skill-name>:
  - output_file: <absolute path>
  - workspace: <absolute path>
  - gate: pass | fail
  - key_handoff: <2-4 compact bullets/sentences that downstream skills must preserve>
  - read_for: <what later skills should open this output file to learn>
  - auxiliary_files: <important non-raw files, or TBD>
```

Context-first execution:

- `Direct Request` is optional after the first stage. If it is empty or generic, infer the task from `research_context_path`, this skill's `Reads` sections, and indexed upstream outputs.
- Before making a stage decision, read the relevant shared core sections and open the `output_file` entries in `Artifact Index` for upstream stages when they exist. If an expected entry is missing, check the default path `<directory-of-research_context_path>/skill-workspaces/<upstream-skill>/<upstream-skill>.md`.
- If the shared core section is brief but an upstream output file exists, open that output file and continue; do not ask the user for context that is already recoverable from indexed artifacts.
- Do not ask for information that already exists in the shared context, upstream output files, auxiliary files, research-level `Evidence`, or `Stage Log` entries.
- This keeps shared context readable while preserving the original one-section-per-skill workflow.

Refine mode:

- `refine_mode` defaults to `false`. Only enter refine mode when `refine_mode: true` is provided alongside `research_context_path`.
- In refine mode, edit only this skill's owned core section, independent output file, and own `Artifact Index` entry.
- Do not edit other skills' core sections, artifact entries, or output files. Do not append to shared `Evidence`, `Open Questions`, or `Stage Log` in refine mode unless the gate fails and a blocking question must be recorded.

Gate bookkeeping:

- If the gate passes, write the independent output file, update this skill's owned core section, update this skill's `Artifact Index` entry, and append only research-level Evidence when there is new research evidence.
- If the gate fails, write the independent output file if useful, append blocking questions to `Open Questions` and `Stage Log`, and do not mark the stage complete.

Return only the short reply template below.

## Gate

Pass only if at least one benchmark or protocol is executable or inspectable and clearly tied to the intended claims.

When the direct request names an official benchmark, benchmark family, dataset/protocol, leaderboard, full benchmark, paper-to-benchmark target, or asks for SOTA/state-of-the-art, the recommended benchmark must preserve that requested scope. A generated proxy, synthetic local protocol, demo/example prompt file, hand-selected subset, smoke test, or diagnostic benchmark may be listed as auxiliary evidence, but it must not pass as the recommended benchmark for that standard/official claim unless the caller explicitly requested proxy/lite/smoke/subset validation or the controller records a narrowed user-approved scope.

For standard mode, if no public benchmark can be run, the fallback must be a paper-equivalent setting, not merely a paper demo: record a field-by-field match to the target paper or benchmark setting, including task data or prompt set, model/backbone/scale, resolution or preprocessing, evaluator/metrics, seed or repetition protocol, inference/training budget, and named comparator. If any required field differs or is unknown, mark the benchmark incomplete and emit concrete recovery targets. If official assets are missing or heavy, fail or mark the benchmark stage incomplete with concrete recovery targets such as dataset staging, evaluator repair, official split discovery, baseline wrapper setup, paper-setting reproduction, or benchmark-compatible fallback search.

If the gate fails, follow Gate bookkeeping and record blocking questions. If it passes, update the owned core section, independent output file, and Artifact Index entry without duplicating detailed content in shared context.

## Request Template

```markdown
# Benchmark Discoverer Request

## Shared Context
- research_context_path: /path/to/research_context.md
- refine_mode: false
- reason:

## Direct Request
[Research topic and benchmark requirements]

## Parameters
[Optional free-form parameters or overrides. Leave blank to use existing Research Context.]
```

## Output File Template

```markdown
# Benchmark Discovery Report

## Gate Status
pass | fail

## Candidate Benchmarks
| Benchmark | What It Tests | Data | Code/Evaluator | Metrics | Fit |
|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... |

## Recommended Benchmark
[Benchmark name]

## Evaluation Implication
[What claim this benchmark can and cannot support]

## Open Questions
- [question]
```

## Reply Template

```markdown
# Benchmark Discoverer Update Summary

- context_file: [path]
- output_file: [independent output file path]
- artifact_index_entry: [skill-name]
- gate_status: pass | fail
- updated_sections: [Benchmark, Artifact Index, Evidence/Open Questions/Stage Log if changed]
- summary: [brief update]
- blocking_questions: [only if gate fails]
```
