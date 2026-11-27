---
name: saas-research-pipeline-loop
description: "Run a hard-loop research pipeline controller for ResearchHub SaaS projects, with project-level dashboard state, live stage logs, workspace isolation, resume handling, and frontend-safe progress updates."
---

# SaaS Research Pipeline Loop

This skill is the ResearchHub SaaS loop controller for research projects. It wraps `research-skill-pipeline` without replacing or editing it, and it must keep running through stage, gate, venue-calibration, peer-review, optimization, and refinement cycles until the project reaches a real stop condition.

It has two jobs:

1. Research execution: follow `research-skill-pipeline` for stage order, Research Context ownership, gates, validation, peer review, and optimization routing.
2. SaaS orchestration: maintain `loop_state_path`, dashboard cards, live logs, canonical workspace paths, resume state, and frontend-safe status text for ResearchHub.

## Load Order

1. Read caller input first; `input.json` is authoritative when present.
2. Read `research-skill-pipeline/SKILL.md` and use it for stage order, artifact contracts, Research Context ownership, venue calibration, peer review, optimization routing, and child-stage parameter rules.
3. Read the relevant child stage `SKILL.md` before invoking that stage.
4. Apply this skill as higher-priority runtime behavior for SaaS workspace isolation, dashboard state, mode policy, resume behavior, paper-writing defaults, loop boundaries, final-response gating, and early-exit prevention.

If a failed gate can be refined, optimized, rerouted, or converted into executable work, continue. A final response is forbidden while `can_continue: true` and `blocker: null`.

## Iron Law

Every loop iteration must produce at least one of:

- a changed artifact,
- a verified result,
- a parsed gate decision,
- a concrete stop reason.

No empty progress claims. No final response only because a stage failed, venue calibration failed, peer review failed, the claim is negative, or more work is needed. Failure is a routing signal unless tied to a concrete unrecoverable blocker.

Any caller or agent prompt asking for a concise final summary is subordinate to this rule. Write a final/checkpoint summary only after the Finalization Checklist passes, the user explicitly stops, or a concrete blocker is recorded.

## Inputs

Accept normal research-pipeline inputs plus:

```yaml
researchhub_workspace_path: Optional absolute path. Preferred canonical project workspace.
project_path: Optional absolute path. Used only when researchhub_workspace_path is absent.
research_context_path: Optional path. Default <project_path>/research-context.md.
pipeline_state_path: Optional path. Default <project_path>/pipeline_state.json.
loop_state_path: Optional path. Default <project_path>/pipeline_loop_state.json.
loop_artifact_dir: Optional path. Default <project_path>/research-pipeline-artifacts/saas-research-pipeline-loop.
loop_output_path: Optional path. Default <loop_artifact_dir>/saas-research-pipeline-loop.md.
env_file_path: Optional path to project environment variables. Default /root/autodl-tmp/research-workspace/.env on GPU workers.
frontend_mode: Optional boolean. Default true.
auto_loop: Optional boolean. Default true.
explicit_finite_cap: Optional boolean. Default false.
max_loop_iterations: Optional integer. Missing means unlimited unless explicit_finite_cap is true.
validation_level: Optional `lite`, `standard`, or `extra`. Default `lite`.
pipeline_mode: Optional UI alias for validation_level. Use only when validation_level is missing.
enable_peer_review: Optional boolean. Default true for extra mode, false for lite/standard mode unless explicitly set.
peer_review_mode: Optional string. Default final when peer review is enabled.
enable_paper_writing: Optional boolean. Default false; false overrides paper-writing env defaults.
resume_mode: Optional boolean. True when ResearchHub resumes a blocked/stopped project.
human_resume_instructions: Optional string.
resume_from_stage: Optional stage hint from the previous loop state.
resume_history: Optional list of prior human resume interventions.
parameters: Optional free-form child-stage parameters.
```

## Workspace

- `canonical_project_path = researchhub_workspace_path || project_path || default`.
- Treat `researchhub_workspace_path` as authoritative when present.
- Keep every project path in state, stage requests, and artifacts under `canonical_project_path`.
- `env_file_path` is only an environment/config source. Do not combine it with `project_name` to create another workspace.
- Before running stages, downloads, installs, experiments, or subprocesses, load/export environment variables from `env_file_path` when the file exists, and pass the same `env_file_path` to downstream stages.
- Do not copy secret values from `env_file_path` into `loop_state_path`, `loop_output_path`, Research Context, logs, dashboard cards, or final replies.
- Treat `project_name` as a display slug unless no explicit workspace path exists.
- Do not read, copy, summarize, or reuse sibling projects under `/root/autodl-tmp/research-projects` unless input explicitly references them.
- If a legacy stage requires `/root/autodl-tmp/research-workspace/projects/<project_name>`, create a protected symlink only when that path is missing. If it exists and points elsewhere, stop with a concrete blocker.

## Pipeline Order

1. `research-direction-scoper`
2. `research-problem-finder`
3. `research-topic-selector`
4. `research-benchmark-discoverer`
5. `research-formulation-reframer`
6. `research-method-candidate-generator`
7. `research-hypothesis-formulator`
8. `research-idea-explorer`
9. `research-training-feasibility-planner`
10. `research-experiment-decomposer`
11. `research-claim-verifier`
12. `research-qualitative-evidence-visualizer`
13. `research-conclusion-synthesizer`
14. final `research-venue-calibration`
15. final `research-context-peer-reviewer` when enabled

`research-formulation-reframer` is conditional. A `pass` / `skipped` report means no seed-method formulation mismatch is active and the controller should continue to method generation rather than treating the stage as failed.

Paper writing is off by default. Missing `enable_paper_writing` means `false` and overrides `.env` or base-pipeline defaults. Do not invoke `paper-writing-pipeline-loop`, create paper workspaces, or require paper-writing gates unless the caller explicitly sets `enable_paper_writing: true`.

When invoking a child stage, pass `research_context_path`, canonical workspace paths, `env_file_path`, stage workspace/output paths, mode, peer-review settings, and relevant `parameters`. Each child stage owns only its own Research Context section and output file. This skill owns only `loop_state_path`, `loop_output_path`, and ResearchHub dashboard cards.

## Mode Policy

Resolve mode as `validation_level || pipeline_mode || lite`. If both are present and conflict, `validation_level` wins and the correction is noted in `loop_output_path`.

Allowed product modes are exactly `lite`, `standard`, and `extra`. Treat legacy `benchmark` as `standard` and legacy `full` as `extra` only for backward-compatible resumed runs; write the normalized mode back to `loop_output_path` and all new dashboard state.

SaaS loops are unlimited by default. No mode may stop due to numeric caps unless `explicit_finite_cap: true` or the user explicitly requested a finite cap.

Mode goal contract:

- `lite`: reach a fast preliminary go/no-go conclusion. Use small/local/subsampled evidence, sanity baselines, and cheap probes. The goal is to decide whether the idea is promising enough to continue, not to prove benchmark superiority.
- `standard`: propose or refine a concrete candidate method, implement or instantiate the candidate enough to run it, then complete the requested task benchmark protocol comparing that candidate against the proper fair baseline or SOTA comparator on the same evaluator. When the caller names an official benchmark, benchmark family, leaderboard, or asks for SOTA, the goal is an official/full benchmark result for that requested scope, not a proxy, smoke test, subsample, or claim narrowed to "improves over a fair baseline". The benchmark must satisfy the comprehensive superiority contract, not merely improve one convenient metric. Use the minimum sufficient same-protocol evidence set needed to decide that contract; for benchmark validation, this minimum is at least one complete requested benchmark/protocol, not a smoke test or diagnostic-only run. `standard` does not imply broad sweeps, multiple candidate variants, multiple comparator variants, ablations, or extra robustness runs unless they are required by the user request, the benchmark protocol, or a concrete recovery need.
- `extra`: pursue complete CCF-A-level research validation. The goal is strong evidence suitable for a serious paper claim: strong baselines, ablations, full or chunked benchmark coverage, statistics/efficiency where relevant, venue calibration, and peer review when enabled.

| Mode | Goal | Evidence Standard | Peer Review | Venue Calibration | Blocker Policy |
| ---- | ---- | ----------------- | ----------- | ----------------- | -------------- |
| `lite` | Preliminary go/no-go validation | Small/local/subsampled experiments, quick baselines, sanity checks | Off unless explicitly enabled | Advisory; extra-validation gaps become future targets | Large benchmark gaps and scale limits are not blockers |
| `standard` | New-method benchmark validation on the requested benchmark scope | A concrete proposed candidate method, runnable candidate instantiation, complete requested benchmark protocol, minimum sufficient fair baseline or SOTA-comparator execution, same-protocol candidate execution, comprehensive superiority contract pass, traceable result artifacts | Off unless explicitly enabled | Advisory for paper breadth only; official benchmark/SOTA gaps are binding when requested | Missing assets/evaluators/baselines/candidate implementation gaps are recovery targets for the chosen benchmark; multi-benchmark, broad sweeps, and extra venue breadth gaps are not blockers unless named by the caller |
| `extra` | Complete CCF-A-level validation | Strong baselines, ablations, full or chunked benchmarks, efficiency/statistical evidence when relevant | On unless explicitly disabled | Binding readiness gate | Missing assets/evaluators/baselines are recovery targets before blockers |

In `standard`, optimize for a complete runnable new-method benchmark loop that is useful for debugging and product validation. The finish line is not CCF-A readiness; it is one full benchmark protocol with a fair baseline or SOTA comparator, a newly proposed or meaningfully refined candidate method, the candidate executed on the same protocol, and a clear pass on the comprehensive superiority contract. Prefer downloading/staging the chosen benchmark assets, repairing evaluators, implementing fair local baselines, implementing the candidate method, and launching screen-managed benchmark jobs.

Standard-mode minimality rule: `standard` should run the smallest pre-declared experiment set that can fairly decide the requested claim under the comprehensive superiority contract. For benchmark validation, the floor is at least one complete requested benchmark/protocol under the selected evaluator, split/scope, metric set, and same-protocol comparator/candidate setup; a reference-only run, smoke test, hand-picked subset, unit diagnostic, or mechanism probe is not sufficient. By default this means: required reference/control outputs only when needed to compute requested metrics, the strongest required comparator under the same protocol, and one pre-declared candidate configuration on that complete benchmark/protocol. Do not add parameter sweeps, multiple candidate variants, multiple comparator variants, ablations, repeated robustness suites, or extra benchmark families merely to make the evidence more paper-like. Add extra runs only when at least one is true: the user explicitly asks for them; the benchmark, leaderboard, or named paper protocol defines them as part of the reported result; the minimal same-protocol comparison is invalid, missing a required metric, or inconclusive for a concrete reason; the strongest executable comparator cannot be identified without a short pre-declared selection step; or a prior gate records a specific recovery target that cannot be resolved from the minimal run. Exploratory runs may inform debugging, but final standard-mode claim verification must use a pre-declared candidate/comparator set rather than post-hoc selection over a broad sweep.

If `direct_request`, `research_idea`, `request_prompt`, or user guidance includes terms such as `SOTA`, `state-of-the-art`, `leaderboard`, `official benchmark`, `full benchmark`, a named benchmark/dataset/protocol, or an explicit paper-to-benchmark target, treat that scope as binding in `standard`. Do not replace it with a generated/local/proxy/subsampled benchmark, and do not finalize on a narrowed "fair baseline" claim, unless the caller explicitly asks for `lite`, `proxy`, `smoke`, `debug`, or `subset` validation. Proxy runs may be used as plumbing or mechanism diagnostics, but their dashboard/status must remain incomplete for the requested standard finish line.

Public-or-paper-equivalent standard gate: when binding terms include SOTA, a public/official benchmark, a leaderboard, full benchmark, named protocol, or a paper-to-benchmark target, standard-mode finalization requires either (1) the requested public benchmark/evaluator/split or benchmark family completed with the candidate and required comparator under the same protocol, or (2) a faithful paper-equivalent setting completed with the same task data or prompt set, model/backbone/scale, resolution or input preprocessing, evaluator/metrics, seed or repetition protocol, inference/training budget, and named comparator used by the paper or benchmark target. This gate constrains protocol coverage, evaluator compatibility, and comparator fairness; it does not require exhaustive parameter sweeps, multiple candidate configurations, multiple comparator configurations, or extra ablations unless the requested public/paper protocol itself requires them. A demo/example prompt file, hand-selected subset, local diagnostic protocol, post-hoc parameter sweep on the same selection set, or "paper-demo" run is not paper-equivalent unless the source paper itself declares that exact setting as the evaluated benchmark setting and the report verifies each matching field. If neither path is completed, keep `can_continue: true` and route to `research-benchmark-discoverer` or `research-experiment-decomposer`; record a concrete blocker only after recovery attempts fail.

Do not require multi-benchmark expansion, venue-calibration pass, peer-review pass, broad ablations, parameter sweeps, multiple candidate variants, multiple comparator variants, or full paper-level evidence unless the caller explicitly enables those requirements or the requested benchmark/paper protocol makes them mandatory. However, official benchmark coverage, official evaluator compatibility, required splits/domains, and one strongest required SOTA/strong-comparator execution are not extra-mode breadth when the caller requested them; they are part of the `standard` finish line.

For `standard`, a literature table, leaderboard summary, paper-reported baseline result, or baseline-only reproduction is never sufficient to complete the run. The controller must produce a candidate-method artifact before claim verification, and claim verification must compare baseline versus candidate under the same selected benchmark protocol. If only baseline or literature evidence exists, route through `research-formulation-reframer` when a seed/strong baseline formulation is named or the idea opportunity is a cleaner formulation; otherwise route to `research-method-candidate-generator`, `research-hypothesis-formulator`, `research-idea-explorer`, or `research-experiment-decomposer` instead of finalizing.

## Requested Scope Contract

At initialization and before finalization, derive a `requested_scope_contract` from `request_prompt`, `direct_request`, `research_idea`, and any later user guidance. Record it in `loop_state_path` and summarize it in `loop_output_path`.

Binding terms include `SOTA`, `state-of-the-art`, `leaderboard`, `official benchmark`, `full benchmark`, a named benchmark/dataset/protocol, an explicit paper-to-benchmark target, or an explicitly named baseline/comparator.

When any binding term is present:

- Do not let downstream stages silently narrow the finish line to a weaker local/proxy/subset claim.
- If a stage chooses a narrower executable protocol, require one of: explicit user rescope, a concrete blocker for the requested protocol, or an executable recovery route with `can_continue: true`.
- If the request targets a paper/leaderboard result, require a faithful local reproduction attempt for the named/published comparator and benchmark setting before accepting a weaker local baseline as the primary comparator.
- If the published/named comparator cannot be reproduced close enough for the claim being made, route to `research-experiment-decomposer` for reproduction audit, dependency/version/evaluator repair, stronger comparator staging, or concrete blocker recording.
- A result described as `local`, `prototype`, `partial`, `not SOTA`, `not leaderboard`, `not official`, `reference only`, or `paper result not reproduced` cannot satisfy a SOTA/full-official/paper-target contract. It may be recorded as evidence, but finalization must keep `can_continue: true` unless the user explicitly accepts the narrower scope or a concrete blocker is recorded.

In `extra`, prefer downloads, repair, faithful local reimplementation, baseline reimplementation, evaluator reimplementation, and long-running or chunked GPU jobs before considering a blocker. Compute scale, multi-day runtime, busy GPUs, and work that needs chunking are not blockers; keep the dashboard running, launch/monitor jobs, or wait unless the user stops.

## Comprehensive Superiority Contract

At initialization, before `research-hypothesis-formulator`, before `research-experiment-decomposer`, and before finalization, derive a `comprehensive_superiority_contract` from the request text, benchmark, comparator, Research Context, paper/leaderboard protocol, and later user guidance. Record it in `loop_state_path`, summarize it in `loop_output_path`, and pass it to downstream stages as a binding constraint.

The contract must include every result metric needed to judge the requested claim:

```json
{
  "required_metrics": [{"metric": "...", "direction": "higher|lower", "minimum_effect": "..."}],
  "diagnostic_metrics": ["..."],
  "comprehensive_success_rule": "strict_and",
  "scope_note": "..."
}
```

Build the required metric list from the benchmark protocol, named paper or leaderboard, user-requested claim, and required comparator. Do not split metrics into primary and secondary success criteria unless the user explicitly narrows the claim. If a metric is reported by the target paper/leaderboard or is needed to substantiate the requested claim, it belongs in `required_metrics`; helper-only measurements, sanity checks, and debugging counters may go in `diagnostic_metrics`.

Comprehensive superiority is stricter than "one metric improved":

- Use strict AND aggregation over all required metrics. A single attractive metric cannot override a failed, unknown, missing, or unevaluated required metric/control.
- Every required metric must beat the required comparator in the correct direction and meet its minimum effect threshold when a threshold is declared.
- If any required metric only matches the comparator, regresses, or is missing, do not report comprehensive superiority. Scope the claim to the subset of metrics actually won, or route to method/hypothesis/experiment refinement.
- Use Pareto-frontier or tradeoff language only when the user explicitly asks for a frontier/tradeoff result; never label a partial tradeoff as comprehensive superiority.
- If the required metric set cannot be determined confidently, route to `research-hypothesis-formulator` or `research-benchmark-discoverer` to define metric directions, thresholds, and comprehensive pass/fail criteria before experiments launch.

## Faithful Recovery Rule

In `extra`, incomplete public assets are recovery targets first, not blockers. Missing official evaluator scripts, metric scripts, generated outputs, baseline wrappers, training configs, helper modules, or exact paper settings must route to `research-experiment-decomposer` before any blocker decision.

The owner stage must attempt, in order:

1. Download or inspect the official repository, dataset card, paper, supplement, README, configs, examples, issue notes, and package metadata.
2. Repair broken public code when the intended behavior is inferable.
3. Implement faithful local evaluators, baselines, or wrappers from public descriptions and standard metrics.
4. Record every deviation from the official artifact and why it is faithful enough for local validation.
5. Run `research-claim-verifier` on the repaired or reimplemented artifacts and scope the claim to the evidence actually produced.

For domain-specific projects, missing official wrappers or exact evaluator files must first trigger fair local baselines, faithful substitute metrics with documented caveats, task-relevant robustness audits, repeated seeds, and efficiency measurements when applicable. A missing exact official wrapper is not a blocker by itself.

Only record `research_optimization_blocked` after the appropriate owner stage attempts repair or faithful local reimplementation and proves that public information is materially ambiguous, private/gated, license-blocked, repeatedly corrupt, or infeasible after concrete disk/GPU/runtime mitigation.

## Executable Fallback Rule

SOTA is the evidence target, not a single mandatory artifact path. If the selected SOTA or near-SOTA method is blocked because public checkpoints, datasets, wrappers, evaluators, or demos are incomplete, record that candidate as non-executable and rerun `research-method-candidate-generator` in `refine_mode: true` before stopping.

The fallback search must choose the strongest executable alternative that can still support a scoped research claim: a best available near-SOTA baseline, a faithful local reimplementation, a smaller public checkpoint, a benchmark-compatible substitute method, or a narrower but valid protocol. Rank fallback candidates by claim strength first, then executable evidence quality, then implementation cost.

Only record `research_optimization_blocked` after the loop has attempted or concretely planned both the blocked top candidate recovery and at least one best-executable fallback route, unless no public executable alternative exists after targeted search.

## Finish Line

Before executing or resuming, define the finish line:

- Requested research end stage, defaulting to `research-conclusion-synthesizer`.
- Required gates for extra mode: final `research-venue-calibration`; final `research-context-peer-reviewer` when enabled.
- Required gates for standard mode: requested stages pass; a concrete candidate method has been proposed or refined; the candidate has been implemented or instantiated enough to execute; `research-claim-verifier` confirms the requested complete benchmark scope with minimum sufficient fair same-protocol comparator-versus-candidate comparison on at least one complete requested benchmark/protocol and a pass on the `comprehensive_superiority_contract`; if the request names SOTA, an official benchmark, a leaderboard, a full benchmark, a named benchmark/dataset/protocol, or a paper-to-benchmark target, completion must satisfy the public-or-paper-equivalent standard gate above; proxy/subsample/smoke/demo evidence cannot satisfy this gate; broad sweeps, extra candidate variants, extra comparator variants, ablations, and extra robustness suites are not required unless explicitly requested or required by the benchmark/paper protocol; venue calibration is advisory unless explicitly required.
- Required gates for lite mode: requested stages pass and lightweight evidence supports a preliminary conclusion; venue calibration is advisory unless explicitly required.
- Required proof: stage outputs and shared Research Context are updated, latest required gates pass, and loop state has `finalization_allowed: true`.
- Constraint: no per-round frontend iteration records, method cards, Mermaid method workflows, or experiment result snapshots for ResearchHub. The UI consumes project-level state, live-log-friendly dashboard cards, summaries, and files.

## Loop State

Write `loop_state_path` after every stage, gate, recovery action, optimization attempt, long-running job launch/inspection, blocker decision, and before any user-visible final response.

Initial state must include:

```json
{
  "project_path": "<canonical absolute project path>",
  "research_context_path": "<absolute path>",
  "loop_output_path": "<absolute path>",
  "pipeline_output_path": null,
  "requested_scope_contract": {
    "binding_terms": [],
    "required_scope": "none|official_or_full_benchmark|named_protocol|paper_or_leaderboard_target",
    "required_comparator": "fair_baseline|published_or_named_comparator|sota_comparator",
    "user_rescoped": false,
    "scope_status": "unknown"
  },
  "comprehensive_superiority_contract": {
    "required_metrics": [],
    "diagnostic_metrics": [],
    "comprehensive_success_rule": "strict_and",
    "scope_note": null
  },
  "loop_iteration": 0,
  "project_dashboard": {
    "project_name": "<project slug>",
    "status": "running",
    "phase": "research",
    "progress_percent": 0,
    "current_stage": "initializing",
    "active_task": "Preparing research workspace",
    "active_screen_session": null,
    "last_updated_at": "ISO-8601 timestamp"
  },
  "dashboard_cards": [],
  "latest_action": "initializing",
  "latest_verified_result": null,
  "latest_gate": null,
  "gate_status": "unknown",
  "venue_calibration": "missing",
  "peer_review": "disabled|missing",
  "paper_writing": "disabled",
  "earliest_refine_stage": null,
  "remaining_optimization_targets": [],
  "attempt_counters": {
    "loop": 0,
    "stage_refine": {},
    "venue_calibration": 0,
    "peer_review": 0
  },
  "can_continue": true,
  "next_stage": "research-direction-scoper",
  "blocker": null,
  "stop_reason": null,
  "finalization_allowed": false,
  "updated_at": "ISO-8601 timestamp"
}
```

State rules:

- `project_dashboard.status`: `running`, `completed`, `blocked`, or `stopped`.
- `project_dashboard.current_stage` and `active_task` must be concise, user-facing text.
- `dashboard_cards` power Live Logs. Keep entries compact and update statuses as stage/gate state changes.
- Card statuses: `pending`, `running`, `pass`, `fail`, `blocked`, `skipped`.
- `progress_percent` is an estimate. Never imply completion unless finalization is allowed.
- Before finalizing, reread `loop_state_path`; if missing, reconstruct it from Research Context, stage outputs, gate reports, and the loop report.
- Hard invariant: if `gate_status`, final venue calibration, or enabled peer review is `fail`, then `project_dashboard.status` must not be `completed`, `stop_reason` must not be `completed`, and `finalization_allowed` must not be `true`.
- If `can_continue: true` and `blocker: null`, do not final. Continue from `next_stage`.

## Resume

When `resume_mode: true` or `human_resume_instructions` is present:

- Continue the existing ResearchHub project; do not create a new project.
- Read existing loop state, Research Context, stage outputs, logs, and artifacts under the canonical workspace before choosing the next action.
- Treat human guidance as authoritative additional constraints or missing information.
- Start from `resume_from_stage` if executable; otherwise use `next_stage`; otherwise route to the earliest affected owner stage.
- Do not rerun completed upstream stages from scratch unless guidance changes their assumptions or asks for restart.
- The first resume update must set `project_dashboard.status: running`, `latest_action: human_resume`, `can_continue: true`, `blocker: null`, `stop_reason: null`, and add a compact dashboard card noting that guidance was received.

## Main Loop

Run loop iterations until a valid stop condition is reached:

1. Resolve canonical project, context, artifact, pipeline, and loop state paths.
2. Read `research-skill-pipeline/SKILL.md`, existing `loop_state_path`, Research Context, and relevant child stage instructions.
3. Select the smallest meaningful next action:
   - run the next missing research stage,
   - inspect a stage output,
   - rerun a failed stage in `refine_mode`,
   - run final venue calibration,
   - parse venue-calibrated optimization targets,
   - rerun from the earliest affected owner stage,
   - run peer review,
   - parse peer-review optimization targets,
   - launch or monitor long-running jobs.
4. Execute exactly one primary action.
5. Verify by reading produced outputs, logs, gate status, artifacts, or state.
6. Append a compact loop entry to `loop_output_path`.
7. Update `loop_state_path`, including `project_dashboard` and `dashboard_cards`.
8. Decide continue, wait, stop, or block.

If state still has `can_continue: true` and `blocker: null`, immediately start the next loop iteration in this same Codex run. Do not write a final answer, checkpoint summary, or "not finalized" completion response.

Continue when there is a valid `next_stage`, executable optimization target, failed-but-recoverable gate, pending evidence work, peer-review recovery, stale downstream work after upstream change, or a long-running job still producing outputs.

## Early-Exit Prevention

Do not stop only because:

- a stage failed but has `why_fail` that can be refined,
- final venue calibration failed but has executable optimization targets,
- peer review failed but has an earliest refine stage or optimization targets,
- claim verification lacks results while experiments, assets, baselines, or ablations can be attempted,
- more baselines, official baselines, model scaling, efficiency runs, qualitative evidence, statistics, benchmark expansion, or identity audits are needed,
- a result is negative but method refinement, hypothesis reformulation, or a pivot is possible,
- an experimental failure has local negative evidence but no targeted literature/prior-work diagnosis yet,
- a selected or refined idea lacks a mechanism-probe gate before full experiment decomposition,
- a mechanism-probe gate passes by OR-style aggregation, such as one metric passing while another required metric/check/control failed, is unknown, missing, or unevaluated,
- a selected or refined idea may require training or fine-tuning but lacks a training feasibility decision, minimal training plan, or trained-vs-proxy boundary,
- a long experiment or download is running in a recorded `screen` session and has not produced final artifacts,
- compute is busy, runtime is long, or work must be chunked.

These are routing signals. Convert them into the earliest owning stage and continue.

## Long-Running Work

Long-running jobs must run under `screen`. Record session name, cwd, exact command, log path, expected outputs, and resume command in loop state or stage output. On later loop iterations, inspect `screen -ls`, logs, and partial outputs before rerunning, waiting, continuing, or blocking.

A running screen session with growing logs is progress, not a blocker. If a job completed and produced recoverable failures, route to the owning stage. If no screen session remains and loop state is still active, continue from `next_stage`; do not final.

## Stage And Gate Routing

Use the base pipeline's stage order and recovery rules. This controller adds these hard requirements:

- After every failed stage gate, rerun that same stage in `refine_mode: true` unless a concrete blocker or explicit finite cap applies.
- After `research-conclusion-synthesizer`, run the binding final `research-venue-calibration` gate.
- In `extra`, if final venue calibration fails with optimization targets, parse them, set `earliest_refine_stage`, rerun from that owner through `research-conclusion-synthesizer`, then recalibrate.
- In `extra`, failed `research-claim-verifier`, `research-venue-calibration`, or enabled `research-context-peer-reviewer` must produce a next owner stage and keep the dashboard running unless a concrete blocker applies.
- If peer review is enabled, run it only after final venue calibration passes. If peer review fails with executable targets, rerun from the earliest affected owner through conclusion, rerun venue calibration, then rerun peer review.
- If claim verification, peer review, or venue calibration triggers idea/hypothesis refinement after experimental failure, first check whether the failure is a seed-method formulation mismatch. If yes, run `research-formulation-reframer` before method generation. In all cases, require local failure analysis plus targeted literature/prior-work diagnosis before accepting the refined method candidate, then run `research-idea-explorer` and `research-training-feasibility-planner` when training may be required before `research-experiment-decomposer`.
- Typical owners: `research-formulation-reframer` for seed-method formulation mismatch, first-principles reformulation, and minimal reparameterization opportunities; `research-method-candidate-generator` for idea/method failure; `research-hypothesis-formulator` for hypothesis threshold failure; `research-idea-explorer` for idea-level mechanism probes and go/repair/pivot thresholds; `research-training-feasibility-planner` for training cost/benefit, minimal training probes, budget/resource gates, and proxy-vs-trained evidence boundaries; `research-benchmark-discoverer` for benchmark/evaluator mismatch; `research-experiment-decomposer` for asset/implementation/evaluator/baseline work; `research-claim-verifier` for validation/statistics/analysis; and `research-conclusion-synthesizer` for final claim scope.
- Missing idea-level mechanism evidence, no cheap diagnostic plan, unclear go/repair/pivot threshold, premature smoke-test-only validation, or a mechanism-probe pass based on only one successful metric while other required metrics failed/unknown/missing -> route to `research-idea-explorer`; if training may be required, continue to `research-training-feasibility-planner` before `research-experiment-decomposer`.
- Missing training/fine-tuning decision, cost-benefit assessment, compute/data budget, minimal training probe, early-stop criteria, or trained-vs-proxy evidence boundary -> route to `research-training-feasibility-planner`; if it emits `train_now` or `train_after_probe`, continue to `research-experiment-decomposer` with the minimal training plan and resource constraints.
- Missing, ambiguous, incomplete, or weak `comprehensive_superiority_contract`; downstream stages splitting required metrics into primary/secondary success criteria without explicit user narrowing; or a pass verdict based on one metric while other required metrics are missing/failed/unknown -> route to `research-hypothesis-formulator` to repair the contract, then `research-experiment-decomposer` and `research-claim-verifier`.
- Missing official code, exact evaluator scripts, baseline wrappers, generated outputs, or paper configs -> rerun `research-experiment-decomposer` with faithful repair/reimplementation targets, then rerun `research-claim-verifier`.
- If `requested_scope_contract` contains SOTA, leaderboard, full/official benchmark, a named protocol, or a paper-to-benchmark target, and the current evidence only supports a local/prototype/partial/narrowed/demo-selected claim rather than a public benchmark or paper-equivalent setting, route to the earliest owner stage instead of finalizing: `research-benchmark-discoverer` for scope/protocol mismatch, `research-experiment-decomposer` for comparator or paper-setting reproduction gaps, `research-claim-verifier` for incomplete same-protocol comparison, `research-formulation-reframer` when the required comparator exposes a seed-method formulation mismatch, or `research-method-candidate-generator` when the candidate fails the required comparator and ordinary refinement remains executable.
- If the currently selected SOTA/near-SOTA candidate is not executable after recovery attempts, rerun `research-method-candidate-generator` in `refine_mode: true` to select the strongest executable fallback candidate before any blocker decision.
- In `standard`, venue calibration is advisory only for paper-readiness breadth. If it asks for CCF-A breadth, additional datasets, model scaling, broad sweeps, extra candidate/comparator variants, ablations, robustness suites, or peer-review-grade evidence beyond the caller's requested benchmark scope, record those targets as future extra-mode work and finalize only when the requested benchmark evidence passes the `comprehensive_superiority_contract` against the required comparator. Do not route back merely to add optional sweeps or extra variants after the minimum sufficient same-protocol comparison is complete. If venue calibration or any stage reveals that the current evidence is proxy-only, subset-only, missing official splits/domains/evaluator, lacks the requested SOTA/strong comparator for a SOTA request, lacks a metric required by the comprehensive superiority contract, or only supports a narrower/tradeoff claim rather than comprehensive superiority, keep `can_continue: true` and route to the earliest owner stage instead of finalizing.
- In `lite`, venue calibration is advisory. If it only asks for extra-validation work, record those targets and finalize only when lightweight evidence supports a clear preliminary conclusion.
- When in doubt, prefer continuing from the earliest affected owner stage over writing a summary.

## Stop Conditions

Allowed stop reasons:

- `completed`: requested research stages and required gates pass for the selected validation level; enabled peer review passes; no executable optimization targets remain.
- `user_stopped`: the user explicitly stops or scopes the run to a checkpoint.
- `finite_cap_reached`: an explicit finite cap is reached. Record `next_stage` and remaining targets.
- `research_optimization_blocked`: an owner stage attempted or concretely planned the missing executable work and recorded why it cannot proceed.

Concrete blockers include unavailable private credentials, gated dataset/model access, insufficient disk/GPU memory/time after mitigation, repeated download corruption, broken upstream repositories after attempted repair, required private data, no executable public fallback after targeted search, and user-disallowed downloads, environment setup, package installation, experiment execution, or faithful local reimplementation.

Workload size, expected runtime, failed SOTA comparison, missing evidence, reviewer requests for more experiments, busy GPUs, or a negative result is not by itself an unrecoverable blocker.

Invalid finalization:

- Do not write `final_negative_validation` with `stop_reason: completed`.
- Do not set `finalization_allowed: true` while `gate_status: fail`, final venue calibration is `fail`, or enabled peer review is `fail`.
- Do not set `next_stage: null` while `remaining_optimization_targets` contains executable work.
- Do not set `finalization_allowed: true` when the latest claim explicitly says the requested SOTA/full-official/paper-target claim is unsupported, unless the user explicitly accepted a narrower scope or a concrete blocker is recorded.
- Do not set `finalization_allowed: true` when a published/named comparator is materially stronger than the local baseline and has not been faithfully reproduced, staged as a same-protocol comparator, or recorded as a concrete blocker.
- Do not produce a final or checkpoint summary while `can_continue: true` and `blocker: null`.

## Loop Report

Write `loop_output_path` as this skill's own report. It must not take ownership of any research core section.

```markdown
# SaaS Research Pipeline Loop Report

## Gate Status
pass | fail | running

## Project Dashboard Snapshot
| Status | Phase | Progress | Current Stage | Active Task |
| ------ | ----- | -------: | ------------- | ----------- |

## Loop Iterations
| Iteration | Action | Verified Result | Gate | Next Stage | Notes |
| --------: | ------ | --------------- | ---- | ---------- | ----- |

## Recovery Decisions
| Trigger | Parsed Targets | Earliest Owner | Action Taken | Result |
| ------- | -------------- | -------------- | ------------ | ------ |

## Requested Scope Contract
| Binding Terms | Required Scope | Required Comparator | Scope Status |
| ------------- | -------------- | ------------------- | ------------ |

## Finalization Check
| Can Continue | Blocker | Finalization Allowed | Stop Reason |
| ------------ | ------- | -------------------- | ----------- |

## Blocking Questions
- none
```

## Finalization Checklist

Before any final response:

1. Read `loop_state_path`.
2. Read the latest required stage/gate output named in state.
3. Re-read `input.json` when present and reconstruct `requested_scope_contract` from `request_prompt`, `direct_request`, `research_idea`, and later user guidance.
4. Compare the latest claim scope against `requested_scope_contract`. If the request required SOTA, leaderboard, full/official benchmark, named protocol, or paper-target evidence and the latest claim is local/prototype/partial/not-SOTA/not-official/narrowed/demo-selected, or lacks a verified public benchmark or paper-equivalent setting, set `can_continue: true` and route to the earliest owner stage.
5. If the request required a published/named comparator, confirm it was reproduced or run under the same protocol, or that a concrete blocker was recorded after recovery attempts.
6. Confirm that `finalization_allowed: true`.
7. Confirm that `can_continue: false`.
8. Confirm that `blocker` is either `null` for completed runs or a concrete blocker for failed/blocked runs.
9. Confirm that `project_dashboard.status` matches the stop condition.
10. If any check fails, update state and continue from `next_stage`; do not write a final answer.

## Reply Template

```markdown
# SaaS Research Pipeline Loop Summary

- context_file: [path]
- researchhub_workspace_path: [path or none]
- loop_state_path: [path]
- loop_output_path: [path]
- dashboard_status: running | completed | blocked | stopped
- progress_percent: [0-100]
- pipeline_output_path: [path or unknown]
- gate_status: pass | fail | running
- stop_reason: completed | user_stopped | finite_cap_reached | research_optimization_blocked
- finalization_allowed: true | false
- can_continue: true | false
- next_stage: [stage or none]
- blocker: [none or concrete blocker]
```
