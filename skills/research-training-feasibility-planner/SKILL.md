---
name: research-training-feasibility-planner
description: "Plan whether a research idea that may require training or fine-tuning is worth the compute before experiment decomposition. Use after idea exploration and before experiment planning to compare expected research value, data needs, compute cost, training risks, minimal training probes, proxy-only limits, and go/no-go criteria without replacing training-required ideas with cheap smoke tests."
---

# Research Training Feasibility Planner

## Goal

Decide whether a selected or refined research idea needs training, fine-tuning, adaptation, or other expensive optimization before it can be fairly evaluated, and define the cheapest evidence path that still tests the core mechanism.

This is a non-core readiness gate between `research-idea-explorer` and `research-experiment-decomposer`. It protects training-required ideas from being flattened into proxy scripts, smoke tests, or inference-only checks. It does not replace experiment decomposition or claim verification. A `pass` here means the training evidence path is well specified or correctly rejected; it is not a claim-support verdict.

## Reads And Writes

Read from the shared Research Context and prior stage outputs:

- Direction, Problem, Topic, Benchmark, Method Candidates, Hypothesis
- Evidence, Artifact Index, Open Questions, Stage Log
- `research-idea-explorer` report and mechanism probe decisions
- `research-formulation-reframer` report when present
- Any existing datasets, code, checkpoints, logs, budget notes, or result artifacts named by the context

Write only:

- this skill's report under its workspace,
- auxiliary planning or diagnostic artifacts under its workspace,
- Artifact Index, Evidence, Open Questions, and Stage Log entries owned by this skill.

Never rewrite Direction, Problem, Topic, Benchmark, Method Candidates, Hypothesis, Experiment Plan, Claim Verification, Qualitative Evidence, or Final Conclusion.

## Decisions

Return exactly one training decision:

- `train_now`: training/fine-tuning is necessary and feasible now; pass a minimal training plan to `research-experiment-decomposer`.
- `train_after_probe`: a cheaper diagnostic must run first; pass concrete probe targets and the training trigger condition.
- `proxy_only_debug`: only plumbing or feasibility debugging is justified now; clearly mark proxy evidence as insufficient for the trained-candidate claim.
- `do_not_train_pivot`: expected research value is too low or the mechanism is not training-worthy; route back to formulation, method, or hypothesis refinement as appropriate.
- `blocked_by_budget`: training is necessary but blocked by data, compute, storage, time, access, or implementation constraints after concrete checks.

## Workflow

1. Identify training necessity:
   - State whether the hypothesis can be tested inference-only, needs parameter updates, needs representation learning, needs data construction, needs simulator/environment interaction, or needs repeated optimization.
   - Explain which part of the claim cannot be supported without training evidence.

2. Build a cost-benefit matrix:

| Dimension | Required Judgment |
|---|---|
| Expected claim value | What stronger claim becomes possible if training succeeds? |
| Mechanism necessity | Is training essential to test the proposed mechanism, or only a performance amplifier? |
| Data availability | Are train/validation/test data present, constructible, or blocked? |
| Baseline pressure | What trained baselines or ablations are needed for a fair comparison? |
| Compute cost | Expected GPU/CPU hours, memory, storage, wall time, and retry cost. |
| Implementation complexity | New code, loss terms, loaders, adapters, configs, or infrastructure needed. |
| Evaluation latency | How soon a meaningful metric or diagnostic appears. |
| Failure diagnosability | Whether early failures reveal actionable mechanism information. |
| Opportunity cost | What alternative idea or smaller probe would be displaced. |

3. Define the minimal training probe when training is feasible:
   - dataset source and split,
   - training command or required command shape,
   - checkpoint/output path,
   - evaluation command or metric script,
   - strongest feasible baseline,
   - required ablations,
   - success threshold and statistical/repetition need,
   - required metric/control checklist with one row per required metric, cost check, baseline/control, safety/robustness check, and statistical/repetition requirement,
   - strict pass aggregation: the training probe can pass only when every required metric/control row is `pass` or `not_applicable`; any `fail`, `unknown`, missing, or unevaluated required row blocks claim support and routes to repair, more evidence, or pivot,
   - early-stop criteria,
   - resource budget and expected duration,
   - failure diagnostics and log artifacts.

4. Draw the proxy boundary:
   - Do not reject a training-required idea merely because cheap pre-training probes cannot establish final metrics. Reject or pivot only when the minimal training evidence path is infeasible, underpowered, misaligned with the mechanism, dominated by a simpler control, or not worth the stated resources.
   - Label any smoke test, subset run, synthetic run, frozen-model analysis, or toy experiment as `proxy_only` unless it directly trains the candidate under the claimed setting.
   - State which claims proxy evidence may support and which claims remain unsupported until training finishes.

5. Route the next owner:
   - `research-experiment-decomposer` for feasible training plans, data construction, code/assets, commands, or probe implementation.
   - `research-formulation-reframer` when training is not worthwhile because the active seed-method formulation is overcomplete, misframed, or too indirect.
   - `research-method-candidate-generator` and `research-hypothesis-formulator` for ordinary pivots or revised mechanisms.
   - `research-claim-verifier` only when existing trained artifacts already satisfy the minimal evidence requirements and need audit.

## Gate Criteria

Pass only if the report:

- states whether training/fine-tuning is required for the hypothesis,
- gives a concrete data/compute/storage/time/resource estimate or a concrete reason it cannot be estimated,
- returns one of the required training decisions,
- defines minimal training evidence, a proxy-only boundary, or a pivot/blocker,
- lists required training metrics/controls and states that training-probe success is strict AND over those rows,
- names the next owner stage and the exact information to pass downstream.

Fail if it:

- silently replaces required training with a smoke test, subset check, or inference-only proxy,
- lacks resource estimates, thresholds, required metric/control rows, strict AND aggregation, or early-stop criteria for a training-required idea,
- does not distinguish trained-candidate evidence from debugging evidence,
- cannot decide and does not name the missing information needed to decide.

## Output File Template

```markdown
# Research Training Feasibility Planner

## Gate Status
pass | fail

## Training Decision
train_now | train_after_probe | proxy_only_debug | do_not_train_pivot | blocked_by_budget

## Idea And Mechanism Under Review
[hypothesis or method candidate, with links to prior outputs]

## Training Necessity
[why training/fine-tuning is or is not needed for the claim]

## Cost-Benefit Matrix
| Dimension | Assessment | Evidence/Source | Risk | Mitigation |
|---|---|---|---|---|
| Expected claim value | ... | ... | ... | ... |
| Mechanism necessity | ... | ... | ... | ... |
| Data availability | ... | ... | ... | ... |
| Baseline pressure | ... | ... | ... | ... |
| Compute cost | ... | ... | ... | ... |
| Implementation complexity | ... | ... | ... | ... |
| Evaluation latency | ... | ... | ... | ... |
| Failure diagnosability | ... | ... | ... | ... |
| Opportunity cost | ... | ... | ... | ... |

## Minimal Training Probe
| Field | Plan |
|---|---|
| Dataset and split | ... |
| Train command | ... |
| Checkpoint/output path | ... |
| Evaluation command | ... |
| Baseline | ... |
| Ablations | ... |
| Success threshold | ... |
| Required metric/control audit | one row per required metric/control; pass only if all required rows pass or are not_applicable |
| Early-stop criteria | ... |
| Resource budget | ... |
| Failure diagnostics | ... |

## Proxy Evidence Boundary
[what proxy/debug evidence can and cannot support]

## Resource Plan
[compute, memory, storage, wall time, monitoring, screen/log requirements]

## Go/Repair/Pivot Criteria
[conditions for proceed, repair, pivot, or block]

## Next Owner
[research-experiment-decomposer | research-formulation-reframer | research-method-candidate-generator | research-hypothesis-formulator | research-claim-verifier | none, plus exact downstream inputs]

## Evidence Update
[Artifact Index/Evidence/Open Questions updates made]

## Why Fail
[required if Gate Status is fail]

## Open Questions
- [question or none]
```

## Reply Template

```markdown
# Training Feasibility Summary

- gate_status: pass | fail
- training_decision: train_now | train_after_probe | proxy_only_debug | do_not_train_pivot | blocked_by_budget
- next_owner: [stage]
- report_path: [path]
- minimal_training_probe: [one-line summary]
- proxy_boundary: [one-line summary]
- blocker: [none or concrete blocker]
```
