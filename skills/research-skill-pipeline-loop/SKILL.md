---
name: research-skill-pipeline-loop
description: "Run the research pipeline under a hard loop controller. Use when the research pipeline must continue through stage, gate, venue-calibration, peer-review, optimization, and refinement cycles until pass, explicit user stop, finite cap, or concrete unrecoverable blocker; prevents early exit after a single summary or failed gate."
---

# Research Skill Pipeline Loop

This skill wraps `research-skill-pipeline` without replacing or editing it. It is a hard outer controller for long-running research work that must not stop after one failed stage, one failed venue-calibration gate, one failed peer review, or a summary that still has executable next work.

## Load Order

1. Read the sibling `../research-skill-pipeline/SKILL.md` when this skill is running from a local skills checkout; otherwise read `$CODEX_HOME/skills/research-skill-pipeline/SKILL.md`, with `$CODEX_HOME` defaulting to `~/.codex`.
2. Apply this loop controller as higher-priority runtime behavior.
3. Use the original pipeline for stage order, shared-context ownership, artifact contracts, venue calibration, peer review, optimization routing, and paper-writing rules.
4. Use this skill for loop boundaries, state persistence, final-response gating, and early-exit prevention.

If the original pipeline says a failed gate can continue through refinement or research optimization, this skill must continue. A final response is forbidden while loop state says `can_continue: true` and `blocker: null`.

## Iron Law

Every loop iteration must produce at least one of:

- a changed artifact,
- a verified result,
- a parsed gate decision,
- a concrete stop reason.

No empty progress claims. No final response only because a stage failed, a review failed, venue calibration failed, or more work is needed. In this controller, failure is a routing signal unless it is tied to a concrete unrecoverable blocker.

## Inputs

Accept all inputs supported by `research-skill-pipeline`, plus these loop-specific inputs:

```yaml
loop_state_path: Optional path; default `<project_path>/pipeline_loop_state.json`
loop_artifact_dir: Optional path; default `<project_path>/research-pipeline-artifacts/research-skill-pipeline-loop/`
loop_output_path: Optional path; default `<loop_artifact_dir>/research-skill-pipeline-loop.md`
max_loop_iterations: Optional integer or unlimited; default unlimited. Use a finite value only when the caller explicitly requests a safety cap.
```

Do not change the original pipeline defaults except where this wrapper needs separate loop report/state files. The original `pipeline_state_path` may still be passed through to `research-skill-pipeline`; this skill additionally writes `loop_state_path`.

## Finish Line

Before executing or resuming, define the finish line:

- Requested research end stage, defaulting to the original pipeline's resolved `end_stage`.
- Required gates: final `research-venue-calibration`; final `research-context-peer-reviewer` when enabled; `paper-writing-pipeline-loop` when paper writing is enabled, including its final `paper-writing-venue-calibration` gate.
- Required proof: stage outputs and shared Research Context are updated, latest required gates pass, and loop state has `finalization_allowed: true`.
- Constraints: do not edit the original `research-skill-pipeline` skill; keep one-skill-one-section ownership in the shared Research Context; write only this wrapper's own loop report and loop state.

## Loop State

Write `loop_state_path` after every stage, gate, optimization attempt, paper-writing attempt, blocker decision, and before any user-visible final response.

Required JSON fields:

```json
{
  "project_path": "<absolute project path>",
  "research_context_path": "<absolute context path>",
  "loop_output_path": "<absolute loop report path>",
  "pipeline_output_path": "<absolute original pipeline report path when known>",
  "loop_iteration": 0,
  "latest_action": "<stage/gate/action just attempted>",
  "latest_verified_result": "<short concrete result>",
  "latest_gate": "<stage or gate name>",
  "gate_status": "pass|fail|unknown",
  "venue_calibration": "pass|fail|missing|skipped",
  "peer_review": "disabled|pass|fail|missing",
  "paper_writing": "disabled|pass|fail|missing",
  "earliest_refine_stage": "<stage or null>",
  "remaining_optimization_targets": [],
  "attempt_counters": {
    "loop": 0,
    "stage_refine": {},
    "venue_calibration": 0,
    "peer_review": 0,
    "paper_writing": 0
  },
  "can_continue": true,
  "next_stage": "<stage/gate/action or null>",
  "blocker": null,
  "stop_reason": null,
  "finalization_allowed": false,
  "updated_at": "ISO-8601 timestamp"
}
```

Before finalizing, read `loop_state_path`. If the file is missing, reconstruct the state from the shared Research Context, stage outputs, gate reports, and loop report, then write it before deciding whether to stop.

Final response is allowed only when:

- `finalization_allowed` is `true`, and
- `can_continue` is `false`, and
- one of these is true:
  - all requested stages and required gates passed,
  - the user explicitly stopped the run,
  - an explicit finite loop/refine cap was reached,
  - a concrete unrecoverable blocker is recorded.

If `can_continue: true` and `blocker: null`, do not final. Continue from `next_stage`.

## Main Loop

Run one concrete loop iteration at a time:

1. Resolve project, context, artifact, original pipeline, and loop state paths.
2. Read the original `research-skill-pipeline` instructions.
3. Read existing `loop_state_path` if present.
4. Select the next smallest meaningful action:
   - run the next missing research stage,
   - inspect a stage output,
   - rerun a failed stage in `refine_mode`,
   - run final venue calibration,
   - parse venue-calibrated optimization targets,
   - rerun the earliest affected owner stage,
   - run peer review,
   - parse peer-review optimization targets,
   - run paper writing only after required research gates pass.
5. Execute exactly one primary action.
6. Verify the result by reading the produced output, gate status, artifacts, logs, or state.
7. Append a compact loop entry to `loop_output_path`.
8. Write `loop_state_path`.
9. Decide continue, stop, or escalate.

Continue when there is a valid `next_stage`, an executable optimization target, a failed-but-recoverable gate, or stale downstream work.

Stop only under the allowed stop conditions in this skill.

## Early-Exit Prevention

Do not stop only because:

- a research stage failed but has `why_fail` that can be refined,
- final venue calibration failed but has executable optimization targets,
- peer review failed but has an earliest refine stage or optimization targets,
- claim verification lacks results while experiments, assets, baselines, or ablations can be attempted,
- a long experiment or download is running in a recorded `screen` session and has not yet produced final artifacts,
- a selected or refined idea lacks a mechanism-probe gate before full experiment decomposition,
- a mechanism-probe gate passes by OR-style aggregation, such as one metric passing while another required metric/check/control failed, is unknown, missing, or unevaluated,
- a selected or refined idea may require training or fine-tuning but lacks a training feasibility decision, minimal training plan, or trained-vs-proxy boundary,
- more baselines, official baselines, model scaling, efficiency runs, qualitative evidence, statistics, or benchmark expansion are needed,
- the original idea or hypothesis failed but method refinement, hypothesis reformulation, or a pivot is possible,
- an experimental failure has local negative evidence but no targeted literature/prior-work diagnosis yet,
- paper writing is requested but research gates have not yet passed.

These are routing signals. Convert them into the earliest owning stage using the original pipeline's routing rules, then continue.

## Valid Stop Conditions

Stop with `completed` only when all requested research stages pass, latest final venue calibration passes, final peer review passes when enabled, and paper writing passes when enabled.

Stop with `user_stopped` only when the user explicitly asks to stop or scope the run to a non-final checkpoint.

Stop with `finite_cap_reached` only when the user explicitly set a finite cap and that cap is reached. Record the next stage and remaining targets.

Stop with `research_optimization_blocked` only after at least one appropriate owner stage attempted or concretely planned the missing executable work and recorded why it cannot proceed.

Concrete blockers include:

- unavailable private credentials or licensed data,
- gated dataset/model access,
- insufficient disk/GPU memory/time after attempted mitigation or a recorded resource check,
- repeated download corruption,
- broken upstream repository after attempted repair,
- required private data,
- user-disallowed downloads, environment setup, package installation, or experiment execution.

Workload size, expected runtime, failed SOTA comparison, missing evidence, or a reviewer saying "more experiments are needed" is not by itself an unrecoverable blocker.

Long-running execution must survive network disconnects. When the next action launches or resumes a benchmark, model inference, baseline, ablation, scaling run, efficiency run, large download, or other long experiment, require the owning stage to run it under `screen` and record the screen session name, cwd, exact command, log path, expected outputs, and resume command. In later loop iterations, inspect `screen -ls`, logs, and partial outputs before deciding whether to continue, wait, rerun, or mark a blocker.

## Stage And Gate Routing

Use the original pipeline's stage order and recovery rules. The wrapper adds these hard requirements:

- After every failed stage gate, rerun that same stage in `refine_mode: true` unless a concrete blocker or finite cap applies.
- After `research-conclusion-synthesizer`, always run the binding final `research-venue-calibration` gate.
- If final venue calibration fails with optimization targets, parse them, set `earliest_refine_stage`, rerun from that owner through `research-conclusion-synthesizer`, then recalibrate.
- If peer review is enabled, run it only after final venue calibration passes.
- If peer review fails with executable targets, parse them, rerun from the earliest affected owner through `research-conclusion-synthesizer`, rerun venue calibration, then rerun peer review.
- If claim verification, peer review, or venue calibration triggers idea/hypothesis refinement after experimental failure, enforce dual-grounded refinement: require `Failure Analysis For Refinement` from result artifacts and a targeted literature/prior-work search for the failure cause before accepting a new method candidate as refined, then require `research-idea-explorer` and `research-training-feasibility-planner` when training may be required before `research-experiment-decomposer`.
- If a selected or refined method has no idea-level mechanism exploration report, route to `research-idea-explorer` before any asset-heavy execution, benchmark smoke, or full experiment decomposition.
- If a selected or refined method may require training or fine-tuning but lacks a training feasibility decision, minimal training plan, resource estimate, or trained-vs-proxy boundary, route to `research-training-feasibility-planner` before experiment decomposition.
- If paper writing is enabled, run it only after all required research and review gates pass.

When in doubt, prefer continuing from the earliest affected owner stage over writing a final summary.

## Loop Report

Write `loop_output_path` as this wrapper's own report. It must not take ownership of any research core section.

Template:

```markdown
# Research Skill Pipeline Loop Report

## Gate Status
pass | fail | running

## Loop Iterations
| Iteration | Action | Verified Result | Gate | Next Stage | Notes |
|---:|---|---|---|---|---|

## Recovery Decisions
| Trigger | Parsed Targets | Earliest Owner | Action Taken | Result |
|---|---|---|---|---|

## Finalization Check
| Loop State | Can Continue | Blocker | Finalization Allowed | Stop Reason |
|---|---|---|---|---|

## Blocking Questions
- none
```

## Finalization Checklist

Before any final response:

1. Read `loop_state_path`.
2. Read the latest required stage/gate output named in state.
3. Confirm that `finalization_allowed: true`.
4. Confirm that `can_continue: false`.
5. Confirm that `blocker` is either `null` for completed runs or a concrete blocker for failed runs.
6. If any check fails, update the state and continue from `next_stage`.

## Reply Template

```markdown
# Research Skill Pipeline Loop Summary

- context_file: [path]
- loop_state_path: [path]
- loop_output_path: [path]
- original_pipeline_output_path: [path or unknown]
- gate_status: pass | fail | running
- stop_reason: completed | user_stopped | finite_cap_reached | research_optimization_blocked
- finalization_allowed: true | false
- can_continue: true | false
- next_stage: [stage or none]
- blocker: [none or concrete blocker]
```
