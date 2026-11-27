---
name: research-claim-verifier
description: "Experimentally verify whether a research claim is supported by producing or loading traceable result artifacts, auditing the experiment code/protocol for leakage or unfairness, updating a shared Research Context file, and writing a Claim Verification report."
---

# Claim Verifier

## Goal

Experimentally verify whether a research claim is supported with claim-sufficient evidence. If traceable result artifacts already exist, audit them and the code/protocol that produced them. If they do not exist but runnable inputs are available, create and run the full verification experiments required by the claim scope, then audit the produced code/protocol and record a traceable verdict.

## Reads & Writes

- Reads: Hypothesis, Experiment Plan, Artifact Index, Evidence, Open Questions
- Writes: Claim Verification, Artifact Index, Evidence, Open Questions, Stage Log

## Functions

- Identify claim, candidate, baseline, benchmark, metric, and decision criterion.
- Resolve existing results from parameters, Artifact Index, or upstream output files.
- If results are missing and codebase/dataset/model paths or equivalent runnable inputs are available, implement the claim-sufficient verification suite in this skill workspace: candidate, baselines, planned splits, required sample counts/seeds, and the decisive metrics from the Experiment Plan.
- Save verification code, config, command, logs, raw predictions, metrics, and any plots/tables under this skill workspace.
- Audit the experiment code/protocol before any pass verdict: candidate, baselines, simulator/model wrapper, metric code, seed construction, data splits, and any method-specific branches that can affect the measured result.
- Compare candidate and baseline on the planned metric, then record verdict, metric summary, evidence paths, conclusion, caveats, and why any gate failed.

## Parameters

```yaml
research_context_path: Path to the shared Research Context markdown file
refine_mode: true | false, default false
reason: Required only when refine_mode is true; explains why this stage is being refined
parameters: Free-form optional parameters. Infer useful fields such as result_artifacts, codebase_path, dataset_path, pretrained_model_path, python_path, allow_env_setup, allow_pip_install, benchmark, official split/sample counts/seeds, metrics, budget, run settings, output_dir, skill_workspace_path, and stage_output_path from this text. Use subset only when the claim is explicitly subset-scoped.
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

Experiment execution:

- Prefer existing result artifacts when they are complete enough to verify the claim.
- If result artifacts are absent, inspect the Experiment Plan and upstream outputs, then determine the experiment set required for a solid conclusion at the current claim scope.
- When runnable, write any new verification scripts/configs inside `skill_workspace_path` and run them from the relevant `codebase_path` or project directory without modifying unrelated source files.
- If claim-sufficient verification needs a HF dataset/model, first check whether the local copy is complete and readable; if not, resume with `hfd.sh` via the `screen` CLI or hand off the exact `screen -dmS ... hfd.sh ...` resume command to `research-experiment-decomposer`. Do not treat slow or still-running downloads as unrecoverable blockers.
- If verification dependencies are missing and `allow_env_setup=true`, resolve `python_path` from explicit parameters, then `RESEARCH_PIPELINE_PYTHON_PATH`, then `SANDBOX_PYTHON`, then `PYTHON_PATH`, and install required packages with `<python_path> -m pip install ...` when `allow_pip_install=true`. Record install commands/logs and verify imports before running claim-sufficient experiments.
- Launch claim-sufficient long runs under `screen`: benchmark execution, model inference, baseline/ablation/model-scale validation, efficiency measurement, and any command expected to outlive the current interactive session must use `screen -dmS <safe_session_name> bash -lc 'cd <cwd> && <command> > <log_path> 2>&1'`. Record the session name, cwd, exact command, log path, expected result artifacts, and resume/inspect commands (`screen -ls`, `screen -r <session>`, `tail -f <log_path>`) in `Verification Execution` and `Traceability`.
- Before launching a new screen-backed verification run, check for an existing matching session and partially written metrics/raw outputs. Resume, inspect, or continue that run when possible instead of duplicating compute.
- Do not use smoke tests, tiny subsets, or debugging runs to support a broad research claim. Such runs may be recorded as preliminary or blocked evidence, but the gate must fail unless the claim is explicitly scoped to that subset and the subset protocol is fair.
- When a `research-training-feasibility-planner` report defines a minimal training probe, load its required metric/control checklist before judging the claim. Claim support requires strict AND over every required metric/control row: one passing metric cannot override a failed, unknown, missing, or unevaluated required quality, cost, robustness, safety, baseline/control, or statistical row.
- If resources are insufficient for the claim-sufficient suite, narrow the claim only if the request permits it; otherwise fail with `why_fail`, missing inputs/resources, and the exact next experiment needed.

Code/protocol integrity audit:

- Before marking a claim `supported` or `partially_supported`, inspect the relevant source files, configs, evaluation scripts, simulator/model wrappers, and metric implementations used to produce the result artifacts. Prefer static code review plus at least one reproducibility or sanity check when runnable.
- Treat the audit as part of evidence verification, not an optional review. Existing CSVs, plots, or logs cannot pass the gate if the producing code/protocol is unavailable or unaudited.
- Block the current verifier gate and route back to the earliest owning stage when the audit finds any of these issues. This is a recoverable research-optimization signal for the pipeline loop, not a terminal final verdict:
  - oracle access: the candidate method uses ground-truth future states, contact labels, critical-transition labels, simulator internals, evaluation labels/metrics, or post-hoc outcome information unavailable at inference time;
  - method-specific advantage: the simulator, predictor, loss, repair rule, noise model, sampling path, metric, or evaluator gives the proposed method special behavior not available to baselines, unless it is the explicitly tested algorithmic component and is fairly ablated;
  - unfair baseline or budget: baselines use weaker inputs, worse compute, different data, different randomization, fewer retries, missing known strong alternatives, or unmatched NFE/latency when the claim requires matched compute;
  - non-reproducibility: random seeds depend on process-randomized values such as Python `hash()`, unrecorded nondeterminism changes the verdict, or repeated runs with the same recorded config materially disagree;
  - synthetic-only overreach: synthetic or simulator evidence is used to support a real-model, real-robot, SOTA, or broad deployment claim without real-model validation;
  - metric leakage or metric shaping: metric definitions directly reward privileged signals, duplicate the scheduler's oracle inputs, ignore known failure modes, or favor the candidate's hardcoded behavior;
  - post-hoc tuning on the test set: thresholds, weights, or repair rules were adjusted using the same held-out results claimed as final without a new independent evaluation.
- When an issue is found, set the current iteration to `Verdict: unsupported` or `inconclusive`, `Gate Status: fail`, and write `why_fail` plus concrete optimization targets with file paths/line references where possible. Add a `Code Integrity Audit` section describing the failure and the owner to rerun. Do not final-stop the pipeline while an executable reroute exists:
  - benchmark/protocol mismatch or synthetic-only overreach -> `research-benchmark-discoverer` then `research-experiment-decomposer`;
  - implementation leakage, method-specific advantage, unfair baselines, or bad seeds -> `research-experiment-decomposer`;
  - unsupported mechanism, dominated candidate, or post-hoc method changes -> `research-formulation-reframer` first when the failure indicates a seed-method mechanism-vs-proxy/interface mismatch; otherwise `research-method-candidate-generator` then `research-experiment-decomposer`;
  - metric/evaluator leakage -> `research-experiment-decomposer` and then this verifier.
- If the audit passes but residual risks remain, record them as caveats and keep the claim scope no broader than the audited evidence.

Failure analysis for refinement:

- When the verdict is `unsupported`, `partially_supported` due to a failed mechanism, or a stronger baseline/ablation dominates the candidate, write a concrete `Failure Analysis For Refinement` section.
- Base this analysis on result contrasts, per-task/per-split errors, ablations, confidence intervals, qualitative cases, and cost/latency traces when available. Distinguish disproved assumptions from merely plausible explanations.
- Add `Targeted Formulation Reframing Needed` when the failure suggests the method's stated mechanism, optimized proxy/interface, or actual information path is misframed. Route that case to `research-formulation-reframer` before method generation.
- Add `Targeted Literature Repair Needed` with search queries, paper families, benchmark analyses, or prior-code artifacts that the next `research-formulation-reframer` or `research-method-candidate-generator` pass should inspect to explain the failure. This is mandatory when the failure will trigger formulation, idea, or hypothesis refinement.
- Do not invent the next method solely from local intuition. The claim-verifier handoff should make the next refine cycle dual-driven: local failure evidence plus targeted literature/prior-work diagnosis.

Gate bookkeeping:

- If the gate passes, write the independent output file, update this skill's owned core section, update this skill's `Artifact Index` entry, and append only research-level Evidence when there is new research evidence.
- If the gate fails, write the independent output file with `why_fail` and executable reroute targets, append blocking questions to `Open Questions` and `Stage Log`, and do not mark the stage complete. In loop-controlled runs, this failed gate is a routing signal: continue from the earliest owner unless the controller records a concrete unrecoverable blocker, explicit finite cap, or user stop.

Return only the short reply template below.

## Gate

Pass only if results are traceable, the producing code/protocol has been audited, candidate and baseline are fairly compared, every required metric/control from the hypothesis, experiment plan, and minimal training probe is satisfied under strict AND aggregation, and the verdict follows from the full decision criterion without overclaiming beyond scope.

If the request, hypothesis, or benchmark plan asks for SOTA/state-of-the-art, an official benchmark, a leaderboard, a full benchmark, a named benchmark/dataset/protocol, or a paper-to-benchmark target, do not pass by narrowing the claim to a proxy, synthetic, smoke, demo/example prompt file, hand-selected subset, local diagnostic protocol, or "improves over fair baseline" result unless the caller explicitly approved that narrowed scope. For standard mode, claim verification must show either a completed public benchmark/evaluator/split with the required comparator or a paper-equivalent setting verified field-by-field against the target paper/benchmark. Treat missing public/paper-equivalent evidence as benchmark/protocol mismatch and route to `research-benchmark-discoverer` plus `research-experiment-decomposer` with the missing official assets, evaluator, splits/domains, paper-setting fields, and comparator runs.

Do not block the verifier gate merely because result artifacts were absent at the start. Do block or fail the gate when a claim depends on a required metric/control row that is failed, unknown, missing, or unevaluated, even if another attractive metric improves. First try to create or run claim-sufficient verification experiments when runnable inputs and resources are available. Block the current gate and emit reroute targets if only smoke/debug/subset evidence exists for a broader claim, if usable results are missing, if runnable inputs/resources are insufficient, if the attempted verification run fails and the failure is recorded with logs, or if the code/protocol integrity audit finds leakage, method-specific advantages, unfair baselines, non-reproducibility, metric leakage, post-hoc test tuning, or synthetic-only overreach.

If the gate fails, follow Gate bookkeeping and record blocking questions plus executable optimization targets for the loop controller. If it passes, update the owned core section, independent output file, and Artifact Index entry without duplicating detailed content in shared context.

## Request Template

```markdown
# Claim Verifier Request

## Shared Context
- research_context_path: /path/to/research_context.md
- refine_mode: false
- reason:

## Direct Request
[Claim Verification Request or experimental claim]

## Parameters
[Optional free-form parameters or overrides. Leave blank to use existing Research Context.]
```

## Output File Template

```markdown
# Claim Verification Report

## Verdict
[supported | partially_supported | unsupported | inconclusive]

## Gate Status
pass | fail

## Claim
[Original claim]

## Setup
| Field | Value |
|---|---|
| candidate | ... |
| baseline | ... |
| benchmark | ... |
| metric | ... |
| metric_direction | ... |
| split | ... |
| num_samples | ... |

## Results
| Metric | Candidate | Baseline | Delta | Relative Delta | Outcome |
|---|---:|---:|---:|---:|---|
| ... | ... | ... | ... | ... | win/loss/tie |

## Verification Execution
- mode: existing_results | generated_experiment | blocked
- evidence_scope: full_claim | explicitly_subset_scoped | preliminary_only
- required_experiments_completed: yes | no
- code_path:
- config_path:
- command:
- screen_session:
- screen_resume_command:
- log_path:
- raw_predictions_path:
- metrics_path:
- why_fail: [only if gate fails]

## Research Evidence
[Metric-level finding that supports, weakens, or refutes the claim.]

## Code Integrity Audit
- audited_code_paths: [source/config/evaluator paths reviewed]
- audit_status: pass | fail
- oracle_access: none | found | unknown
- method_specific_advantage: none | found | unknown
- baseline_budget_fairness: pass | fail | unknown
- reproducibility_check: pass | fail | not_run
- metric_integrity: pass | fail | unknown
- synthetic_scope_alignment: pass | fail | not_applicable
- post_hoc_tuning_risk: none | found | unknown
- findings: [file/line-grounded notes]
- reroute_owner_if_fail: [research-benchmark-discoverer | research-formulation-reframer | research-method-candidate-generator | research-experiment-decomposer | research-claim-verifier | none]

## Failure Analysis For Refinement
- failed_assumptions: [assumptions disproved by the results]
- observed_failure_modes: [task/split/sample-level or metric-level failure modes]
- stronger_baselines_or_ablations: [what dominated the candidate and why]
- evidence_strength: [strong | moderate | weak; explain scope]
- speculative_explanations: [clearly marked hypotheses only]

## Targeted Formulation Reframing Needed
- required: yes | no
- seed_method:
- suspected_mismatch_type:
- stated_mechanism:
- optimized_proxy_or_interface:
- evidence_for_reframer:
- recommended_next_owner: research-formulation-reframer | research-method-candidate-generator | none

## Targeted Literature Repair Needed
- required: yes | no
- search_queries: [queries for papers, benchmark analyses, prior-code issues, or theory explaining the failure]
- nearby_work_to_inspect: [paper families or known methods to revisit]
- questions_for_method_refinement: [what the next idea generator must answer]

## Traceability
- result_path:
- log_path:
- config_path:
- command:

## Conclusion
[1-2 paragraphs explaining exactly what is supported and what is not.]

## Caveats
- [limitation]
```

## Reply Template

```markdown
# Claim Verifier Update Summary

- context_file: [path]
- output_file: [independent output file path]
- artifact_index_entry: [skill-name]
- gate_status: pass | fail
- updated_sections: [Claim Verification, Artifact Index, Evidence/Open Questions/Stage Log if changed]
- summary: [brief update]
- why_fail: [only if gate fails]
- blocking_questions: [only if gate fails]
```
