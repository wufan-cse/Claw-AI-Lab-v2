---
name: research-problem-finder
description: "Find meaningful open research problems, including the essential structural bottleneck behind the problem, by defaulting to literature search, then updating a shared Research Context file and writing a Research Problem output file."
---

# Research Problem Finder

## Goal

Identify concrete, meaningful, and still-open research problems within the scoped direction. Prefer problem statements that expose a structural bottleneck rather than only naming a weak metric, missing feature, or generic performance gap.

## Reads & Writes

- Reads: Direction, Artifact Index, Evidence, Open Questions
- Writes: Problem, Artifact Index, Evidence, Open Questions, Stage Log

## Functions

- Search recent literature by default unless sufficient literature evidence already exists in the shared context or `literature_path`.
- Extract limitations, unmet needs, and practical bottlenecks from papers, surveys, benchmarks, and context evidence.
- Convert observed symptoms into essential problem statements: what invariant is missing, what shortcut is being exploited, what information is unavailable or discarded, what objective is misaligned, what resource bottleneck exists, or what protocol assumption breaks.
- If the structural bottleneck specifically concerns a successful seed method's stated mechanism versus its optimized proxy/interface, record the problem-level bottleneck here but leave detailed mechanism-vs-proxy reframing to `research-formulation-reframer`.
- Reject problems that are only "improve performance", "add robustness", "beat baseline", or "combine methods" unless they are grounded in a specific structural failure mode.
- Rank problems by importance, novelty potential, feasibility, and evidence.

## Parameters

```yaml
research_context_path: Path to the shared Research Context markdown file
refine_mode: true | false, default false
reason: Required only when refine_mode is true; explains why this stage is being refined
parameters: Free-form optional parameters. The agent should infer useful fields such as paths, names, metrics, constraints, budget, run settings, output_dir, skill_workspace_path, and stage_output_path from this text.
```

## Literature Search Default

Default behavior: run literature search before proposing problems.

Use available local tools under `<project-root>/tools`:

```bash
python3 tools/arxiv_fetch.py search "<query>" --max 10
python3 tools/semantic_scholar_fetch.py search "<query>" --max 10 --year 2020-
python3 tools/openalex_fetch.py search "<query>" --max 10 --sort date
python3 tools/deepxiv_fetch.py search "<query>"
python3 tools/exa_search.py search "<query>"
```

Search with 2-4 query variants derived from `Direction`, existing `Evidence`, and `Open Questions`. Prefer recent papers, surveys, benchmarks, and papers with code. Store only research-level literature findings under `Evidence` using a `research-problem-finder` prefix/subsection. Put query strings, raw search outputs, tool failures, and operational notes in `<skill_workspace_path>/literature-search/` or `Stage Log`.

Also save literature search records under `<skill_workspace_path>/literature-search/`. At minimum write `queries.md`, `search-results.md` or `search-results.json`, and `search-summary.md`. If a tool prints useful raw output, save it as a timestamped file in the same folder.

If a tool is unavailable or network/API access fails, record the failure in `Open Questions` and in `<skill_workspace_path>/literature-search/search-summary.md`, then continue with any available `literature_path` or context evidence. If no literature/context evidence is available, the gate should fail rather than inventing problems.

## Essential Problem Framing

For each serious candidate problem, separate the surface symptom from the essential bottleneck.

- `surface_symptom`: the measured or literature-reported failure, such as poor generalization, high compute, instability, data inefficiency, calibration error, brittleness, or weak transfer.
- `essential_bottleneck`: the structural reason the symptom is scientifically interesting, such as missing invariance, shortcut reliance, information bottleneck, objective mismatch, optimization conflict, distribution shift, causal ambiguity, representation collapse, protocol leakage, or system constraint.
- `why_existing_solutions_miss_it`: the specific gap in current methods, not just that they score lower.
- `minimal_evidence_needed`: the smallest evidence that would prove the problem is real enough to motivate a method.
- `non_goals`: tempting but non-essential variants that would dilute the problem into broad performance chasing.

The recommended problem should be phrased so the next stage can design a simple targeted mechanism. If the problem is a seed-method formulation mismatch, name the seed method and mismatch type but do not design the full minimal reformulation here; that is owned by `research-formulation-reframer`. If the problem cannot suggest what kind of minimal intervention might address it, refine the framing before passing the gate.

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

Pass only if at least one problem is specific, important, feasible, and supported by literature or benchmark/context evidence gathered or read during this stage.

Pass only if the recommended problem includes an essential bottleneck, why existing solutions miss it, minimal evidence needed, and non-goals. Fail if the report only lists benchmark gaps or broad improvement goals without a structural failure mode.

If the gate fails, follow Gate bookkeeping and record blocking questions. If it passes, update the owned core section, independent output file, and Artifact Index entry without duplicating detailed content in shared context.

## Request Template

```markdown
# Research Problem Finder Request

## Shared Context
- research_context_path: /path/to/research_context.md
- refine_mode: false
- reason:

## Direct Request
[Research direction and any literature/context notes]

## Parameters
[Optional free-form parameters or overrides. Leave blank to use existing Research Context.]
```

## Output File Template

```markdown
# Research Problem Report

## Gate Status
pass | fail

## Candidate Problems
| Problem | Surface Symptom | Essential Bottleneck | Why It Matters | Evidence | Feasibility | Risk |
|---|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... | ... |

## Recommended Problem
[Best problem to pursue]

## Essential Problem Framing
- surface_symptom:
- essential_bottleneck:
- why_existing_solutions_miss_it:
- minimal_evidence_needed:
- non_goals:

## Rationale
[Why this problem is worth pursuing]

## Literature Search Records
- queries: [path]
- search_results: [path]
- search_summary: [path]

## Open Questions
- [question]
```

## Reply Template

```markdown
# Research Problem Finder Update Summary

- context_file: [path]
- output_file: [independent output file path]
- artifact_index_entry: [skill-name]
- gate_status: pass | fail
- updated_sections: [Problem, Artifact Index, Evidence/Open Questions/Stage Log if changed]
- summary: [brief update]
- blocking_questions: [only if gate fails]
```
