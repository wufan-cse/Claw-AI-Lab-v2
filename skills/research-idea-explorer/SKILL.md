---
name: research-idea-explorer
description: "Probe a research idea's essential mechanism before full experiment decomposition. Use after method/hypothesis selection or after failed claim verification when Codex must avoid premature benchmark smoke tests, define cheap diagnostic probes, test idea assumptions, and decide whether to proceed, repair, or pivot."
---

# Research Idea Explorer

## Goal

Run a lightweight idea-level mechanism gate between `research-hypothesis-formulator` and `research-experiment-decomposer`. The stage checks whether a proposed method has enough mechanistic evidence to justify expensive benchmark execution, rather than translating every idea directly into environment setup and smoke tests. It should also test whether the idea is the simplest plausible intervention for the stated bottleneck, or whether it is mostly decorative complexity.

This is a non-core research artifact stage. It does not own Direction, Problem, Topic, Benchmark, Method Candidates, Hypothesis, Experiment Plan, Claim Verification, or Final Conclusion.

## Reads & Writes

- Reads: Direction, Problem, Topic, Benchmark, Method Candidates, Hypothesis, Artifact Index, Evidence, Open Questions, and `research-formulation-reframer` output when present
- Writes: Artifact Index, Evidence, Open Questions, Stage Log, idea exploration report, probe scripts/configs/results under this skill workspace
- Never writes: Direction, Problem, Topic, Benchmark, Method Candidates, Hypothesis, Experiment Plan, Claim Verification, Final Conclusion

## Functions

- Extract the proposed idea's mechanism, required assumptions, and minimum evidence needed before full experiments.
- Reconstruct the essential problem-mechanism chain from upstream `Problem`, `Method Candidates`, and `Hypothesis`: structural bottleneck, minimal intervention, expected internal signal, and target metric effect.
- Stress-test whether the mechanism is irreducible, or whether a simpler loss, data transformation, normalization, adapter, sampling rule, protocol repair, or formulation reframing should be routed back before method refinement.
- Build a mechanism probe matrix that separates executability checks from research-signal checks.
- Run cheap local probes when existing artifacts/assets make them feasible; otherwise write concrete probe targets for `research-experiment-decomposer`.
- Decide whether the idea should proceed to experiment decomposition, needs mechanism repair/probes first, or should route back to method/hypothesis refinement.
- Prevent broad benchmark rollout, adapter training, or claim verification from starting on an idea whose only evidence is import success, action shape, or a single smoke rollout.
- Preserve training-required ideas when the pre-training mechanism is plausible but final evidence depends on learned parameters, data construction, or adaptation. The correct output is a concrete training/probe handoff, not a forced training-free replacement.

## Parameters

```yaml
research_context_path: Path to the shared Research Context markdown file
refine_mode: true | false, default false
reason: Required only when refine_mode is true
parameters: Free-form optional parameters. Infer useful fields such as candidate_name, failed_idea, failure_analysis_path, result_artifacts, codebase_path, dataset_path, model_path, benchmark, target_baselines, mechanism_probe_budget, max_probe_runtime_minutes, allow_probe_execution, output_dir, skill_workspace_path, and stage_output_path.
```

## Context Rules

Use `research_context_path` as the shared pipeline state. This stage owns no core section. It may only create or replace its own `Artifact Index` entry and append to shared `Evidence`, `Open Questions`, and `Stage Log` when appropriate.

Skill workspace path rule: use `skill_workspace_path` if provided; else use `<directory-of-research_context_path>/skill-workspaces/research-idea-explorer/`. Create it if needed.

Output file path rule: use `stage_output_path` if provided; else write `<skill_workspace_path>/research-idea-explorer.md`. Keep probe scripts, configs, logs, summaries, and scratch files inside `skill_workspace_path` unless explicit output paths are supplied.

Artifact Index entry shape:

```markdown
- research-idea-explorer:
  - output_file: <absolute path>
  - workspace: <absolute path>
  - gate: pass | fail
  - key_handoff: <2-4 compact bullets about mechanism readiness and next owner>
  - read_for: idea assumptions, mechanism probes, go/no-go thresholds, exploration handoff targets
  - auxiliary_files: <probe scripts/results/manifests or TBD>
```

## Mechanism Probe Matrix

For each idea, produce probes that test why it could work, not only whether code runs. Choose the relevant rows and add project-specific probes.

| Probe Type | Purpose | Examples | Minimum Useful Evidence |
|---|---|---|---|
| action-space contract | Check that the method can emit the benchmark's action semantics, not just the right shape | 14D-to-7D mapping audit, gripper convention check, action normalization stats | documented mapping or a falsifying mismatch |
| policy sensitivity | Check that outputs respond to task-relevant inputs | prompt swap, object/camera swap, history length, black/white image controls | nonconstant, directionally plausible changes with negative controls |
| representation informativeness | Check that latent/action tokens encode controllable motion | latent token vs action cluster correlation, nearest-neighbor motion retrieval, object displacement alignment | signal above random/control baseline |
| baseline faithfulness | Check wrapper/checkpoint/protocol match official or strong baselines | official wrapper diff, checkpoint family check, image resize/history/cadence audit | specific mismatches repaired or scoped |
| offline predictive value | Check whether an adapter could plausibly improve actions before closed-loop rollout | tiny residual/action-head fit on trace data, action MSE delta, cross-scene holdout | improvement over simple residual/control baseline |
| failure localization | Distinguish method failure from runtime/protocol artifact | per-step action trace, camera/history ablation, seed/variant smoke, metric sanity check | a plausible owner: method, wrapper, benchmark, asset, or resource |

Import success, model loading, action shape, and one fixed rollout are sanity checks. They do not satisfy this gate unless paired with mechanism-specific probes and decision thresholds.

## Essential Mechanism Stress Test

Before approving expensive experiments, test the idea as a minimal scientific mechanism:

- State the chain: `essential bottleneck -> intervention -> internal mechanism signal -> metric change`.
- Require a one-sentence mechanism claim: "If <bottleneck>, then <intervention> should help because <observable mechanism>."
- Identify the cheapest simpler alternative that could explain the same expected gain. Examples include stronger augmentation, a consistency loss, a normalization change, a sampling rule, a frozen baseline head, a calibration rule, or a protocol fix. The idea should proceed only if it improves on or explicitly tests against this simpler alternative.
- Define at least one negative or null control that should not help if the claimed mechanism is real.
- When applicable, define a label-preserving counterfactual, perturbation, invariance, or sensitivity probe that changes the suspected nuisance factor while preserving task semantics.
- Separate capacity effects from mechanism effects. If the idea adds parameters or compute, include a size-matched, random, frozen, or simpler-capacity control where feasible.
- Record expected inference cost and whether the mechanism is train-time-only, inference-time, or both. If inference-time complexity is nontrivial, the report must justify why train-time-only alternatives are insufficient.

## Evidence Threshold Semantics

Mechanism-readiness thresholds are conjunctive by default. Treat every threshold in the probe matrix and every critical assumption marked high risk or required as a blocking condition unless the report explicitly labels it nonblocking and justifies why it is not needed before the next owner.

- Metric aggregation is strict AND, never OR. A probe, metric bundle, or mechanism-readiness gate may be marked `pass` only when every required metric/check/control in that bundle is `pass` or `not_applicable`. One passing metric must never cause the probe or gate to pass while any other required metric is `fail`, `unknown`, missing, or unevaluated.
- Training-dependent metrics are allowed to be `unknown` at this stage, but they remain blocking for `ready/proceed_to_experiment`. If all pre-training checks pass and only training-dependent evidence is unknown, return `needs_mechanism_probe` with next owner `research-training-feasibility-planner` or `research-experiment-decomposer`; do not mark the idea `failed` solely because training has not run, and do not swap to a weaker training-free method solely to avoid the training gate.
- Do not pass an idea to `proceed_to_experiment` because one attractive metric improved while other required metrics, controls, cost checks, or simpler baselines failed or were not evaluated.
- Evidence closest to the target claim dominates cheap proxy evidence. If a pilot, subset, trace audit, ablation, or partial benchmark uses the real model/protocol/data more faithfully than the proxy and contradicts the proxy win, treat the closer evidence as blocking until explained by a protocol/runtime artifact.
- If a probe was executed or existing artifacts were audited, write a `Probe Decision Audit` that lists each required threshold and required metric as `pass`, `fail`, `unknown`, or `not_applicable`, with a `blocking: yes | no` column and a short rationale.
- `proceed_to_experiment` is allowed only with `Mechanism Readiness Verdict: ready` and only when all blocking thresholds are `pass` or `not_applicable`.
- If any required/blocking metric within a multi-metric probe is `fail`, `unknown`, missing, or unevaluated, the containing probe and overall mechanism readiness must not be marked `pass`; return `needs_mechanism_probe` for missing evidence or `revise_method` for contradicted evidence.
- If any blocking threshold is `unknown`, return `needs_mechanism_probe` and hand off the exact missing diagnostic, artifact, metric, or control.
- If any blocking threshold is `fail`, return `revise_method` unless the failure is clearly an execution/protocol issue owned by `research-experiment-decomposer`.
- A metric-only win is never enough for inference-time, efficiency, robustness, safety, or deployment-cost ideas. Include the relevant cost, latency, compute, quality, fairness, safety, or reliability threshold for the claimed mechanism.
- If the method is dominated by a simpler alternative or control on the relevant quality-cost frontier, the mechanism is not ready; route to method or formulation refinement even if it wins against a weaker baseline.
- If a method adds complexity or runtime cost and available evidence shows it is slower, less reliable, less robust, or lower quality than a simpler or stronger control at the relevant operating point, set readiness to `failed` and return `revise_method` unless the report gives evidence that the deficit is an execution/protocol artifact.

## Exploration Decision

Return exactly one primary decision:

- `proceed_to_experiment`: readiness is `ready`; all blocking thresholds pass; available closer-to-target evidence does not contradict the mechanism; pass concrete run criteria to `research-experiment-decomposer`.
- `needs_mechanism_probe`: readiness is `partial`; the idea is still plausible but one or more blocking thresholds are unknown, training-dependent, not locally executable, or require a targeted diagnostic before full benchmark execution. Pass concrete probe targets, assets, training-feasibility inputs when relevant, and acceptance conditions to the next owner.
- `revise_method`: readiness is `failed`; a core assumption is contradicted, the candidate is dominated by a simpler/stronger control on the relevant quality-cost frontier, or closer-to-target evidence contradicts the proxy mechanism. Route to `research-formulation-reframer` when the failure indicates a seed-method formulation mismatch or overcomplete proxy/interface, otherwise route to `research-method-candidate-generator` or `research-hypothesis-formulator` with the failed assumption and evidence.
- `blocked`: readiness is `blocked`; required public assets, result traces, or code are unavailable after inspection; record the exact missing input and next command/resource.

## Gate

Pass only if all are true:

- The report states the idea's core mechanism and at least three critical assumptions or preconditions.
- The report states the essential bottleneck, minimal intervention, one-sentence mechanism claim, simpler alternative/control, and expected cost profile.
- The mechanism probe matrix includes cheap diagnostics, controls, and failure interpretations relevant to the current benchmark and method.
- The report defines minimum evidence thresholds before expensive rollout/training as conjunctive blocking criteria by default, including what would cause repair or pivot.
- If probe execution or artifact audit was possible, the report includes a `Probe Decision Audit` that evaluates every required threshold and required metric individually; `proceed_to_experiment` appears only when no blocking threshold or required metric is `fail`, `unknown`, missing, or unevaluated.
- The `Mechanism Readiness Verdict` and `Exploration Decision` are consistent: `ready -> proceed_to_experiment`, `partial -> needs_mechanism_probe`, `failed -> revise_method`, and `blocked -> blocked`.
- The report audits any available closer-to-target evidence before relying on cheaper proxy evidence, and treats unexplained domination by a simpler/stronger control as a failed readiness signal.
- The next owner is explicit: `research-experiment-decomposer`, `research-formulation-reframer`, `research-method-candidate-generator`, `research-hypothesis-formulator`, `research-claim-verifier`, or `none`.
- If a formulation-reframer handoff is active, the probes include minimality, sufficiency, and causal-use checks for the retained signal.
- If probe execution was possible from existing local artifacts, at least one lightweight probe was run or existing trace artifacts were audited. If execution was not possible, the report records why and gives concrete executable probe targets.

Fail if the output only says to run a benchmark smoke/full rollout, only checks import/model/action shape, lacks negative controls, lacks go/no-go thresholds, lacks a threshold-by-threshold and metric-by-metric audit for executed probes, marks a probe/gate `pass` because one metric passed while another required metric failed or was unknown, pairs `partial` readiness with `proceed_to_experiment`, rejects a plausible training-required idea solely because final metrics need training, replaces it with a training-free alternative solely to avoid training, ignores closer-to-target negative evidence, or cannot identify whether the next step is mechanism probing, training feasibility, experiment decomposition, or idea refinement. Fail if the idea adds substantial complexity but does not compare against a simpler alternative or control that could explain the same expected gain.

## Output File Template

```markdown
# Research Idea Exploration Report

## Gate Status
pass | fail

## Exploration Decision
proceed_to_experiment | needs_mechanism_probe | revise_method | blocked

## Mechanism Readiness Verdict
ready | partial | failed | blocked

## Idea Under Test
- candidate:
- source_method_report:
- source_hypothesis_report:
- formulation_reframer_report:
- benchmark:
- target_baselines:

## Core Mechanism
[What must be true for the idea to improve the target metric.]

## Essential Mechanism Check
- essential_bottleneck:
- minimal_intervention:
- minimal_formulation_under_test:
- one_sentence_mechanism:
- simpler_alternative_or_control:
- mechanism_signal:
- expected_cost_profile: train_time_only | inference_time | both, with rationale
- irreducibility_rationale:

## Critical Assumptions
| Assumption | Evidence Needed | Current Evidence | Risk | Owner If False |
|---|---|---|---|---|
| ... | ... | ... | low/medium/high | method/hypothesis/experiment/benchmark |

## Mechanism Probe Matrix
| Probe | Type | Input Artifacts | Command Or Analysis | Expected Signal | Negative Control | Decision Threshold | Owner |
|---|---|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... | ... | ... |

## Lightweight Probe Execution
- mode: executed | existing_artifacts_audited | not_executable_yet
- scripts_or_commands:
- result_paths:
- summary:

## Probe Decision Audit
| Threshold | Evidence Source | Status | Blocking | Rationale | Owner If Missing Or Failed |
|---|---|---|---|---|---|
| ... | ... | pass/fail/unknown/not_applicable | yes/no | ... | ... |

When a threshold contains multiple required metrics, add one row per metric/check/control. The threshold-level status is `pass` only if every required row is `pass` or `not_applicable`.

## Go / Repair / Pivot Criteria
- go_to_experiment_if:
- repair_first_if:
- pivot_if:

## Next Owner
- owner:
- reason:
- handoff_targets:

## Evidence Update
[Research-level evidence to append, or `none`.]

## Why Fail
[Only when gate fails.]

## Open Questions
- [question]
```

## Reply Template

```markdown
# Research Idea Explorer Update Summary

- context_file: [path]
- output_file: [independent output file path]
- artifact_index_entry: research-idea-explorer
- gate_status: pass | fail
- exploration_decision: [proceed_to_experiment | needs_mechanism_probe | revise_method | blocked]
- next_owner: [stage or none]
- updated_sections: [Artifact Index, Evidence/Open Questions/Stage Log if changed]
- blocking_questions: [only if gate fails]
```
