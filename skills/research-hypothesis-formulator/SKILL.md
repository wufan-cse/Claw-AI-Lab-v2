---
name: research-hypothesis-formulator
description: "Turn a method candidate into a testable hypothesis by updating a shared Research Context file and writing a Hypothesis output file."
---

# Hypothesis Formulator

## Goal

Turn a method candidate into a falsifiable research hypothesis.

## Reads & Writes

- Reads: Topic, Benchmark, Method Candidates, Artifact Index, Evidence, Open Questions, and `research-formulation-reframer` output when present
- Writes: Hypothesis, Artifact Index, Evidence, Open Questions, Stage Log

## Functions

- Define candidate, baseline, benchmark, metric, scope, and expected outcome.
- Record mechanism and decision criteria.
- When the selected method came from `research-formulation-reframer`, express the hypothesis as a test of the reframed assumption: the old broad mechanism, the narrower mechanism, the minimal formulation, and the controls that would falsify it.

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
- In refine mode after experimental or baseline failure, read the upstream method-candidate report's `Targeted Failure Literature Diagnosis` and the claim-verifier's `Failure Analysis For Refinement` when available. The revised hypothesis must make a falsifiable claim whose mechanism and decision criteria address both the local failure evidence and the literature/prior-work diagnosis.
- Do not write a hypothesis that converts an evidence-backed failure diagnosis into an unsupported causal claim. Mark uncertain failure explanations as testable mechanisms or open questions.

Gate bookkeeping:

- If the gate passes, write the independent output file, update this skill's owned core section, update this skill's `Artifact Index` entry, and append only research-level Evidence when there is new research evidence.
- If the gate fails, write the independent output file if useful, append blocking questions to `Open Questions` and `Stage Log`, and do not mark the stage complete.

Return only the short reply template below.

## Gate

Pass only if the hypothesis is falsifiable and has a clear candidate, baseline, benchmark, metric, and scope. If a formulation-reframer handoff is active, pass only if the hypothesis preserves its stated mechanism-vs-proxy mismatch, minimal reformulation, and required controls.

In refine mode after experimental failure, pass only if the hypothesis records the failure-driven mechanism change and ties it to the available failure analysis/literature diagnosis, or explicitly records why those inputs are unavailable.

If the gate fails, follow Gate bookkeeping and record blocking questions. If it passes, update the owned core section, independent output file, and Artifact Index entry without duplicating detailed content in shared context.

## Request Template

```markdown
# Hypothesis Formulator Request

## Shared Context
- research_context_path: /path/to/research_context.md
- refine_mode: false
- reason:

## Direct Request
[Method candidate and intended hypothesis]

## Parameters
[Optional free-form parameters or overrides. Leave blank to use existing Research Context.]
```

## Output File Template

```markdown
# Hypothesis Report

## Gate Status
pass | fail

## Hypothesis
[Precise testable hypothesis]

## Mechanism
[Why this should work]

## Formulation-Reframing Basis
- used: true | false
- reframer_output:
- prior_broad_claim:
- narrower_mechanism:
- minimal_formulation:
- controls_preserved:

## Failure-Grounded Revision
- local_failure_evidence_used: [claim-verifier failure analysis, ablations, baselines, qualitative cases, or none]
- literature_diagnosis_used: [targeted failure literature diagnosis, source paths/citations, or unavailable]
- mechanism_change_from_prior_hypothesis: [what changed and why]

## Verification Setup
- candidate:
- baseline:
- benchmark:
- metric:
- metric_direction:
- scope:

## Decision Criteria
- supported:
- partially_supported:
- unsupported:
- inconclusive:

## Open Questions
- [question]
```

## Reply Template

```markdown
# Hypothesis Formulator Update Summary

- context_file: [path]
- output_file: [independent output file path]
- artifact_index_entry: [skill-name]
- gate_status: pass | fail
- updated_sections: [Hypothesis, Artifact Index, Evidence/Open Questions/Stage Log if changed]
- summary: [brief update]
- blocking_questions: [only if gate fails]
```
