---
name: research-method-candidate-generator
description: "Generate literature-grounded method or representation candidates, including simple essential mechanisms when appropriate, by updating a shared Research Context file and writing a Method Candidate output file."
---

# Method Candidate Generator

## Goal

Generate promising, literature-grounded method or representation candidates for the selected topic. Candidates must remain implementable and testable, and the recommended method should identify the simplest mechanism that directly addresses the core research bottleneck. In SOTA-chasing or strong-baseline-refinement settings, the search should start from the current competitive landscape and research opportunities rather than from the smallest local code change, but every proposed complexity must still be justified by a specific failure mode, missing invariant, or benchmark gap. If the topic is framed as an extension, adaptation, fine-tuning, or variant of a seed/base method, preserve that method lineage unless the user or upstream context explicitly permits replacing it.

## Reads & Writes

- Reads: Direction, Problem, Topic, Benchmark, Artifact Index, Evidence, Open Questions, and `research-formulation-reframer` output when present
- Writes: Method Candidates, Artifact Index, Evidence, Open Questions, Stage Log

## Functions

- Generate implementable candidates and expected mechanisms.
- In ordinary exploratory mode, rank candidates by novelty, feasibility, testability, and expected claim relevance.
- In SOTA-chasing or strong-baseline-refinement mode, rank candidates by expected claim strength, literature-grounded upside, and ability to close the measured gap to strong baselines; simplicity is secondary.
- Extract candidate ideas from current SOTA/near-SOTA methods, their gain-driving ingredients, unresolved weaknesses, benchmark gaps, and under-tested combinations.
- Convert promising ideas into an essential problem-mechanism pair: the structural problem being solved and the minimal intervention that should solve it.
- When a `research-formulation-reframer` artifact exists, read it before generating candidates. If it says `Reframing Status: active`, preserve its recommended formulation mismatch, minimal reformulation, required controls, and forbidden shortcuts unless later evidence directly contradicts it. If it says `Reframing Status: skipped`, record that no active reframing was used and proceed normally from Problem/Topic/Benchmark.
- Prefer methods that are simple, cheap to ablate, and efficient at inference when they can plausibly address the evidence-backed bottleneck.
- Do not prefer training-free, inference-only, or local-patch candidates solely because they are easier to probe. Classify each serious candidate's evidence path as `training_free`, `training_required`, or `mixed`; rank by mechanism fit to the baseline bottleneck, expected claim strength, and feasible validation path, not by cheapness alone.
- Keep training-required candidates active when the baseline bottleneck plausibly requires learned representations, parameter updates, data construction, or adaptation. Route their uncertainty to `research-training-feasibility-planner` instead of replacing them with a weaker training-free idea merely to pass a cheap mechanism probe.
- Penalize decorative module stacking. Extra modules, controllers, memory banks, routing layers, or multi-loss recipes must be justified by an irreducible role that a simpler loss, normalization, sampling rule, constraint, adapter, or data transformation cannot play.
- Treat user-provided core ideas as seeds rather than constraints only when they are not also method-lineage anchors. A named base method, model family, algorithm, dataset construction, or system that the Direction/Problem/Topic asks to extend, adapt, fine-tune, or keep as the method subject is a hard scope constraint unless explicitly relaxed.
- Prefer deepening a promising in-scope method over pivoting after shallow negative evidence. A tiny/proxy/offline failure rejects that instantiation, not the method family, unless the evidence directly falsifies the core mechanism under adequate data scale, controls, and implementation depth.

## Parameters

```yaml
research_context_path: Path to the shared Research Context markdown file
refine_mode: true | false, default false
reason: Required only when refine_mode is true; explains why this stage is being refined
idea_search_mode: Optional default | sota_chasing. Infer `sota_chasing` when the request asks to beat SOTA, exceed strong baselines, find a promising idea from literature, or stop doing local patches.
target_baselines: Optional strong baselines/SOTA references to beat.
parameters: Free-form optional parameters. The agent should infer useful fields such as paths, names, metrics, constraints, budget, run settings, output_dir, skill_workspace_path, stage_output_path, idea_search_mode, and target_baselines. Infer method-family abandonment only from explicit wording, not from generic SOTA-chasing or baseline-refinement language.
method_lineage_constraints: Optional explicit anchors that candidate methods must preserve, such as a base model, algorithm family, training objective, system architecture, data source, or protocol. If omitted, infer them from Direction, Problem, Topic, Direct Request, and upstream handoffs.
allow_method_family_abandonment: Optional true | false. Default false when a hard lineage anchor is inferred; true only when the user/upstream context clearly asks for a replacement, external fallback, or non-lineage pivot.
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

Essential method design gate:

- Before ranking candidates, restate the essential bottleneck as a non-metric structural problem: missing invariance, shortcut learning, credit assignment, distribution mismatch, information loss, optimization conflict, representation collapse, data inefficiency, evaluation mismatch, system bottleneck, or another evidence-backed failure mode. Do not accept "improve accuracy/performance" as the problem.
- For every serious candidate, identify the baseline behavior, information path, objective, data use, or system constraint it changes. A candidate is not acceptable if it only says it may improve a metric without naming the baseline bottleneck it repairs. For training-required candidates, state what must be learned that the baseline does not already encode and why a non-learning alternative is insufficient or only a control.
- For every serious candidate, write a one-sentence mechanism claim in the form: "If <structural problem>, then <minimal intervention> should help because <testable mechanism>."
- Identify the minimal intervention class: objective/loss, normalization, sampling/data construction, architecture change, adapter/head, inference rule, memory/retrieval, optimization schedule, or evaluation/protocol repair.
- Prefer the least invasive intervention that can plausibly alter the failure mode. Inference-free or near-zero-inference-cost changes are preferred when they can solve the same problem.
- If a candidate uses multiple ingredients, assign each ingredient an irreducible role. Drop ingredients whose role is only "more capacity", "more dynamics", "more context", "more robustness", or "inspired by prior work" without a direct mechanism.
- Distinguish mechanism novelty from implementation novelty. A small method can be strong only if it changes the solution space, invariant, objective, or information flow in a way that the baseline does not already enforce.
- Require a clean falsification plan: at least one baseline-preserving ablation, one negative/control variant, and one measurement that can show the mechanism worked internally or failed for a specific reason.
- Simplicity is a design pressure, not a ban on complexity. A complex method can still pass if the report explains why simpler alternatives are insufficient under the evidence and how each extra component is tested.

Method lineage and scope guard:

- Before generating candidates, extract method-lineage constraints from the Direct Request and from the shared Direction, Problem, Topic, Benchmark, any `research-formulation-reframer` handoff, Artifact Index handoffs, and upstream outputs.
- Treat an anchor as hard when the context says the method should be "based on", "extend", "adapt", "fine-tune", "improve", "preserve", "build on", "variant of", or is named in the selected topic/title as the method subject. Treat "compare against", "baseline", "reference result", and "strong public baseline" as comparator language, not permission to replace the method.
- If hard lineage constraints exist, every recommended candidate must keep the anchored method, representation, model family, data construction, or system architecture as the primary method substrate. Candidate changes may add objectives, adapters, heads, training data, regularizers, routing, inference logic, or borrowed ingredients, but must not replace the anchored method with an external model or unrelated method family.
- External SOTA or near-SOTA methods may be used as literature inspiration, ablation targets, comparators, acquisition gates, or optional baselines. They may become active method candidates only when `allow_method_family_abandonment: true` is explicit or when no hard lineage anchor is present.
- If the strongest literature-backed opportunity violates a hard lineage constraint, record it as an external comparator or future out-of-scope pivot, then choose the strongest in-scope candidate. If no in-scope candidate is implementable and testable, fail the gate with a scope-clarification or feasibility question instead of silently pivoting out of scope.
- In the independent output file, include a short lineage/scope note identifying preserved anchors, whether method-family abandonment is allowed, and how each recommended candidate preserves the anchor.

Depth-before-pivot guard:

- Before abandoning the current active method family, classify the negative evidence as one of: `implementation_failed`, `mechanism_falsified`, `control_failed`, `data_scale_too_small`, `training_underpowered`, `objective_mismatch`, `representation_mismatch`, `integration_failed`, or `validation_failed`.
- Treat failures from tiny cached tables, proxy-only metrics, short training runs, missing controls, simulator-only privileged inputs, incomplete action contracts, or unintegrated offline heads as instantiation-level failures by default. They justify repair or deepening, not method-family abandonment.
- A method family may be abandoned only if at least one is true:
  - the core mechanism is falsified by direct controlled evidence at the intended evidence level;
  - the same method family has already completed a predeclared depth budget, including adequate data scale, train/validation split, strong baselines, negative controls, and integration/action-contract checks;
  - repair would violate hard scope, leakage, compute, storage, or benchmark constraints;
  - the user or upstream context explicitly requests a pivot.
- If evidence is shallow but the method remains plausible, recommend a deepening step first: scale data, repair objective, add missing controls, strengthen training, improve representation, or integrate the method before proposing a new family.
- When a pivot is allowed, explain why deepening the current family is weaker than the new candidate. When a pivot is not allowed, list out-of-family or substantially new-family ideas only as future options, not the active recommendation.
- In the independent output file, include a short depth note with: failure_level, completed_depth, missing_depth, deepen_or_pivot_decision, and the next deepening action when applicable.

Refine mode:

- `refine_mode` defaults to `false`. Only enter refine mode when `refine_mode: true` is provided alongside `research_context_path`.
- In refine mode, edit only this skill's owned core section, independent output file, and own `Artifact Index` entry.
- Do not edit other skills' core sections, artifact entries, or output files. Do not append to shared `Evidence`, `Open Questions`, or `Stage Log` in refine mode unless the gate fails and a blocking question must be recorded.
- If the refinement reason says the current idea failed to beat SOTA/strong baselines, failed claim verification, was dominated by a simpler ablation, or includes `core_idea_is_seed_not_constraint: true`, perform idea-level refinement rather than surface tuning:
  - identify which assumption in the old mechanism failed;
  - run a targeted failure-literature pass before proposing the replacement: search or inspect recent/nearby papers, prior-code issues, benchmark analyses, and known failure modes that could explain the observed negative evidence;
  - separate evidence-backed failure causes from hypotheses that are only speculative; do not present a failure explanation as established unless it is supported by the local results, cited literature, or both;
  - cite or record the literature anchors, search queries, source paths, or prior-work artifacts used for the failure diagnosis in the independent output file;
  - generate at least three candidates, including at least one substantive pivot or replacement mechanism that may abandon the failed mechanism, but not a hard lineage anchor unless method-family abandonment is explicitly allowed;
  - make each candidate's mechanism respond to both the local failure evidence and the targeted literature diagnosis, not only to intuition about the failed run;
  - preserve hard lineage/scope constraints inferred from the Direct Request and shared Direction/Problem/Topic, plus explicitly stated non-negotiable constraints, the research goal, and the venue bar;
  - apply the depth-before-pivot guard before marking the old idea abandoned; if evidence is shallow, mark the old idea `modified` and recommend a deeper instantiation unless a pivot condition is met;
  - reject candidates that merely rephrase the failed idea without a new evidence path;
  - mark the old idea as retained, modified, or abandoned.

Promising-idea search:

- Enter this mode when `idea_search_mode: sota_chasing` is provided or inferred, when the user asks for promising ideas from literature, or when the reason says the current path is too incremental/local-patch-like.
- Do not constrain candidates to predefined mechanism categories. Let the literature and benchmark evidence determine the mechanism space.
- Before proposing candidates, build a compact competitive landscape:
  - identify the current SOTA and strongest near-SOTA methods for the benchmark or task family;
  - extract the ingredients that appear responsible for their gains, such as data use, objective, model family, adaptation protocol, inference strategy, scaling law, or system recipe;
  - identify unresolved weaknesses, missing ablations, compute bottlenecks, protocol gaps, robustness gaps, or under-tested combinations in those methods;
  - compare those opportunities against local positive and negative evidence from the project.
- Generate candidates as literature-grounded opportunities, not as patches to the last failed implementation. Include at least three candidates and at least one feasible near-term path that can be falsified locally. Include a high-upside idea that may abandon the current method family only when no hard lineage anchor exists or abandonment is explicitly allowed; otherwise include a high-upside in-family adaptation and list the out-of-family idea only as a comparator or future pivot.
- For each candidate, state why it could plausibly close the measured gap to the target baselines and what result would falsify it.
- The recommended candidate should maximize expected claim strength under the available compute, data, and protocol constraints. Do not choose the smallest code change unless the literature review gives strong evidence that such a change can close the SOTA or strong-baseline gap.
- Router-only, postprocess-only, calibration-only, or light-augmentation-only candidates may be proposed, but they must not be recommended in SOTA-chasing mode unless the competitive landscape provides direct evidence that this class of change can close the measured gap.

Gate bookkeeping:

- If the gate passes, write the independent output file, update this skill's owned core section, update this skill's `Artifact Index` entry, and append only research-level Evidence when there is new research evidence.
- If the gate fails, write the independent output file if useful, append blocking questions to `Open Questions` and `Stage Log`, and do not mark the stage complete.

Return only the short reply template below.

## Gate

Pass only if at least one candidate is implementable, claim-relevant, and testable on the chosen benchmark.

In refine mode after a SOTA/strong-baseline failure, pass only if at least one recommended candidate is a substantive idea-level change with a plausible path to beating the stronger baseline. A pure weight tweak, claim narrowing, or prose reframing is not enough unless the user explicitly requested text-only refinement.

In refine mode after experimental failure, pass only if the report contains a targeted failure-literature diagnosis or explicitly records why such literature search was unavailable. The refined idea must be dual-grounded in local negative evidence plus literature/prior-work context; ungrounded guesses about why a method failed are not enough.

In refine mode after shallow, proxy-only, tiny-data, undertrained, or non-integrated negative evidence, pass only if the recommendation either deepens the same method family or gives a concrete reason that deepening is invalid under the depth-before-pivot guard. Fail if the report abandons a method family based only on a shallow instantiation failure.

In SOTA-chasing or promising-idea mode, pass only if the report contains a competitive landscape, opportunity extraction from SOTA/near-SOTA work, at least three literature-derived candidates, and a recommended candidate selected for expected claim strength rather than implementation minimality. Fail if the recommendation is mainly a local router, postprocess, calibration tweak, or light augmentation chosen because it is easy to implement, unless the report gives strong literature and benchmark evidence that this exact class of change can close the target-baseline gap.

Fail if the recommended candidate does not state its essential bottleneck, baseline-bottleneck lineage, minimal intervention, complexity justification, evidence-path class (`training_free`, `training_required`, or `mixed`), and clean falsification plan. If the method is complex, fail unless each ingredient has an irreducible role tied to the bottleneck and at least one ablation/control can isolate that role. Fail if the report chooses a training-free/local-patch candidate mainly because it is cheap to probe while a stronger baseline-rooted training-required candidate remains plausible and has a feasible minimal training evidence path.

Fail if the recommended active method violates a hard method-lineage constraint or silently replaces the anchored base method/model/system with an external method. Out-of-scope external methods may be retained as baselines, comparators, acquisition gates, or future pivots, but they do not satisfy this skill's gate for an anchored-method project.

If the gate fails, follow Gate bookkeeping and record blocking questions. If it passes, update the owned core section, independent output file, and Artifact Index entry without duplicating detailed content in shared context.

## Request Template

```markdown
# Method Candidate Generator Request

## Shared Context
- research_context_path: /path/to/research_context.md
- refine_mode: false
- reason:

## Direct Request
[Topic, benchmark, and desired method search space]

## Parameters
[Optional free-form parameters or overrides. Leave blank to use existing Research Context.]
```

## Output File Template

```markdown
# Method Candidate Report

## Gate Status
pass | fail

## Formulation Reframer Handoff
- used: true | false
- reframing_status: active | skipped | missing
- reframer_output:
- formulation_mismatch:
- minimal_reformulation_preserved:
- required_controls:

## Original Idea Status
retained | modified | abandoned

## Lineage / Scope Constraints
- preserved_anchors: [base methods, model families, objectives, datasets, systems, or protocols that must remain part of the active method]
- method_family_abandonment_allowed: true | false
- external_methods_role: [baseline/comparator/acquisition gate/future pivot/active candidate, with rationale]

## Depth / Pivot Decision
- failure_level: implementation_failed | mechanism_falsified | control_failed | data_scale_too_small | training_underpowered | objective_mismatch | representation_mismatch | integration_failed | validation_failed | mixed
- completed_depth: [what evidence level has actually been run]
- missing_depth: [data scale, controls, training depth, integration, action contract, validation, or other gaps]
- deepen_or_pivot_decision: deepen | pivot | fail_for_clarification
- next_deepening_action: [required if decision is deepen]

## Failed Assumption In Prior Evidence
[Only required in refine mode; summarize what the negative evidence disproved.]

## Competitive Landscape
[Required in SOTA-chasing or promising-idea mode: current SOTA/near-SOTA methods, verification sources or local artifacts, and the gap this project must close.]

## Targeted Failure Literature Diagnosis
- search_queries_or_sources: [queries, local literature files, papers, issue trackers, or prior-code artifacts inspected]
- literature_supported_causes: [failure causes supported by cited/traceable sources]
- local_evidence_supported_causes: [failure causes supported by the project results]
- speculative_causes_to_test: [clearly marked hypotheses, not claims]

## Essential Method Design
- essential_bottleneck: [non-metric structural problem the method is meant to solve]
- minimal_intervention: [smallest objective/data/architecture/inference/protocol change that could address it]
- one_sentence_mechanism: [If X, then Y should help because Z.]
- complexity_justification: [why each non-minimal ingredient is necessary, or `none`]
- inference_cost_expectation: zero | near_zero | moderate | high, with rationale
- clean_falsification_plan: [baseline-preserving ablation, negative/control variant, and mechanism measurement]

## Opportunity Extraction
- gain_drivers_in_strong_methods: [ingredients that seem responsible for strong results]
- unresolved_gaps_or_weaknesses: [weaknesses, protocol gaps, compute bottlenecks, missing combinations, or robustness gaps]
- project_specific_opening: [why the local evidence suggests an opportunity rather than only a dead end]

## Candidates
| Candidate | Evidence Anchor | Essential Bottleneck | Minimal Intervention | Expected Mechanism | Gap To Target Baseline Addressed | Complexity Justification | Implementation Path | Falsification Test | Risk |
|---|---|---|---|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... | ... | ... | ... | ... |

## Recommended Candidate
[Candidate to test first]

## Why This Candidate
[Short rationale emphasizing expected claim strength, literature-grounded upside, feasibility, and why easier local patches were not selected if they are weaker.]

## Open Questions
- [question]
```

## Reply Template

```markdown
# Method Candidate Generator Update Summary

- context_file: [path]
- output_file: [independent output file path]
- artifact_index_entry: [skill-name]
- gate_status: pass | fail
- updated_sections: [Method Candidates, Artifact Index, Evidence/Open Questions/Stage Log if changed]
- summary: [brief update]
- blocking_questions: [only if gate fails]
```
