---
name: research-formulation-reframer
description: "Discover first-principles research ideas by reframing a strong seed method or baseline. Use when the user asks for He/Kaiming-style idea discovery, first-principles reformulation, mechanism reinterpretation, formulation mismatch analysis, or a minimal reparameterization of an existing method before generating method candidates."
---

# Research Formulation Reframer

## Goal

Find a clean research idea by analyzing a strong existing method's formulation, not by adding modules. The skill identifies where the method's stated mechanism differs from the proxy/objective/interface it actually optimizes, then produces a minimal reformulation handoff for `research-method-candidate-generator`.

This is a conditional non-core support stage. It must not rewrite Direction, Problem, Topic, Benchmark, Method Candidates, Hypothesis, Experiment Plan, Claim Verification, Qualitative Evidence, or Final Conclusion.

## Reads And Writes

Reads:
- Direction, Problem, Topic, Benchmark, Artifact Index, Evidence, Open Questions
- upstream output files for problem/topic/benchmark when indexed
- seed method papers, project pages, code, ablations, benchmark reports, or user-provided notes

Writes:
- its own report under `skill_workspace_path`
- its own Artifact Index entry
- research-level Evidence/Open Questions/Stage Log entries only when appropriate

Never writes:
- Direction, Problem, Topic, Benchmark, Method Candidates, Hypothesis, Experiment Plan, Claim Verification, Qualitative Evidence, or Final Conclusion

## Parameters

```yaml
research_context_path: Path to the shared Research Context markdown file
refine_mode: true | false, default false
reason: Required only when refine_mode is true; explains why this stage is being refined
parameters: Free-form optional parameters. Infer useful fields such as seed_method, seed_paper_path, seed_code_path, seed_project_page, baseline_report_path, benchmark, target_metric, method_lineage_constraints, required_preserved_anchors, skill_workspace_path, and stage_output_path.
```

## Context Rules

Use `research_context_path` as the shared pipeline state. This stage owns no core section. It may only create or replace its own `Artifact Index` entry and append to shared `Evidence`, `Open Questions`, and `Stage Log` when appropriate.

Skill workspace path rule: use `skill_workspace_path` if provided; else use `<directory-of-research_context_path>/skill-workspaces/research-formulation-reframer/`. Create it if needed.

Output file path rule: use `stage_output_path` if provided; else write `<skill_workspace_path>/research-formulation-reframer.md`. Keep source notes, search logs, diagrams, and scratch artifacts inside `skill_workspace_path` unless explicit output paths are supplied.

Artifact Index entry shape:

```markdown
- research-formulation-reframer:
  - output_file: <absolute path>
  - workspace: <absolute path>
  - gate: pass | fail
  - reframing_status: active | skipped
  - key_handoff: <2-4 compact bullets about the formulation mismatch and recommended reframing, or skipped rationale>
  - read_for: stated mechanism vs optimized proxy, minimal reformulation, method-generator handoff
  - auxiliary_files: <source notes/search logs or TBD>
```

Context-first execution:

- Before making a stage decision, read the relevant shared core sections and open upstream `output_file` entries in `Artifact Index` when present.
- If a seed method or strong baseline is named only in an upstream output file, recover it from that file rather than asking the user.
- Do not ask for information already present in the shared context, upstream output files, auxiliary files, research-level Evidence, or Stage Log.
- If a later stage needs to correct this skill's handoff, it should request a rerun of this support stage; this skill must not patch downstream core sections.

## Applicability And Skip Rule

Run in one of two modes:

- `active`: the request, topic, benchmark, failed evidence, or upstream context names a seed method/strong baseline to reinterpret, asks for first-principles reformulation, asks for He/Kaiming-style idea discovery, or suggests that the strongest idea may come from a cleaner formulation rather than module additions.
- `skipped`: no seed method, strong baseline, or formulation-reframing request is present. Write a short report with `Gate Status: pass`, `Reframing Status: skipped`, and a handoff saying that `research-method-candidate-generator` should proceed normally from Problem/Topic/Benchmark.

Do not fail merely because no formulation mismatch exists in an ordinary project. Fail only when active reframing is required but the seed formulation cannot be identified from available evidence, or when the active report cannot state a specific formulation mismatch and minimal reformulation.

## Core Principle

Do not start from "what module can we add?" Start from "what is the cleanest formulation of the mechanism that already seems to work?"

Seek ideas shaped like:

```text
Strong method claims mechanism X,
but actually optimizes proxy/interface Y.
Y is overcomplete, misaligned, unstable, or harder than necessary.
Reformulate Y into minimal target Z while preserving the method lineage.
```

For example, in a DIAL-like project:

```text
claimed mechanism: latent intent bottleneck
actual target: dense future visual latent
formulation mismatch: full future state is an overcomplete proxy for intent
minimal reformulation: predict minimal actionable state change
```

## Workflow

1. **Decide active vs skipped**
   - If no seed method, strong baseline, or explicit formulation question exists, emit a pass/skipped report and stop.
   - If active, name the seed method and the evidence sources used.

2. **Identify the seed formulation**
   - Name the seed method, its core claim, and the exact objective/interface/representation it uses.
   - Separate what the paper says the mechanism is from what the implementation or loss actually trains.

3. **Find the formulation mismatch**
   - Look for mismatch types:
     - overcomplete proxy: target contains nuisance information beyond the claimed mechanism.
     - indirect proxy: objective rewards a correlate rather than the causal mechanism.
     - hard default path: the model must learn a difficult mapping before it can preserve the baseline behavior.
     - optional interface: the claimed bottleneck can be bypassed.
     - representation mismatch: reasoning, supervision, and control live on incompatible manifolds.
     - optimization conflict: the proxy damages the representation needed for transfer.
     - evaluation mismatch: the metric rewards behavior different from the claimed mechanism.

4. **Reframe as a minimal sufficient formulation**
   - Propose the smallest objective/interface/representation change that makes the mechanism explicit.
   - Prefer reformulations that preserve the seed method lineage and change the essential learning problem.
   - Avoid decorative module stacks. Extra components are allowed only if each has an irreducible role in the reframing.

5. **State the new assumption**
   - Write a falsifiable assumption in this form:

```text
The seed method works not because of broad claim X,
but because of narrower mechanism Y.
If Y is isolated as minimal formulation Z,
then optimization/generalization/stability should improve.
```

6. **Define falsification and handoff**
   - Specify controls that distinguish the reframing from capacity, data, or training tricks.
   - Hand off one recommended reframing plus backup reframings to `research-method-candidate-generator`.

## Required Analysis Checks

- **Lineage preservation:** The active reframing must keep hard anchors from the request and upstream context unless explicit abandonment is allowed.
- **Minimality:** The new formulation removes or compresses information, paths, objectives, or interfaces that are not necessary for the claimed mechanism.
- **Sufficiency:** The removed information must be testably unnecessary; the retained signal must be enough for the downstream task.
- **Default path:** The reformulation should make the desired behavior easier, such as identity, zero change, no-op, sparse change, frozen baseline compatibility, or a simple alignment target.
- **Causal use:** Include at least one perturbation, shuffle, removal, counterfactual, or bypass test proving the downstream model uses the retained signal.
- **Baseline dignity:** Compare against the strongest faithful seed method, not a weakened straw baseline.

## Gate

A skipped report passes when it records why the stage is not applicable and gives a clean `research-method-candidate-generator` handoff.

An active report passes only if it includes:
- the seed method's stated mechanism and actual optimized proxy/interface;
- a specific formulation mismatch, not just a performance gap;
- one recommended minimal reformulation that preserves required method lineage;
- a falsifiable new assumption;
- a clean handoff to `research-method-candidate-generator`;
- controls that can prove the reformulation, not extra capacity or implementation tricks, drives any gain.

Fail if active reframing is required but the output mainly proposes modules, vague improvements, benchmark chasing, or a method family pivot without identifying a formulation mismatch.

## Output File Template

```markdown
# Research Formulation Reframing Report

## Gate Status
pass | fail

## Reframing Status
active | skipped

## Why Skipped
[Only when Reframing Status is skipped: why no seed formulation is active and how method generation should proceed.]

## Seed Method
- method:
- source_artifacts:
- preserved_lineage:

## Stated Mechanism Vs Optimized Proxy
| Item | Description | Evidence |
|---|---|---|
| stated_mechanism | ... | ... |
| optimized_proxy_or_interface | ... | ... |
| actual_information_path | ... | ... |

## Formulation Mismatch
- mismatch_type:
- why_it_matters:
- why_existing_framing_misses_it:
- minimal_evidence_that_mismatch_is_real:

## Reframing Candidates
| Candidate | Minimal Reformulation | New Assumption | Expected Benefit | Main Risk | Falsification |
|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... |

## Recommended Reframing
[One clean formulation to hand off, or `none` when skipped.]

## Minimality And Sufficiency Checks
| Check | Planned Control | Pass Criterion |
|---|---|---|
| minimality | ... | ... |
| sufficiency | ... | ... |
| causal_use | ... | ... |
| baseline_dignity | ... | ... |

## Method-Generator Handoff
- recommended_direction:
- mechanism_claim:
- required_controls:
- forbidden_shortcuts:
- implementation_boundary:

## Evidence Update
[Research-level evidence to append, or none.]

## Why Fail
[Only when gate fails.]

## Open Questions
- [question or none]
```

## Reply Template

```markdown
# Research Formulation Reframer Update Summary

- context_file: [path]
- output_file: [independent output file path]
- artifact_index_entry: research-formulation-reframer
- gate_status: pass | fail
- reframing_status: active | skipped
- recommended_reframing: [brief or none]
- next_owner: research-method-candidate-generator | research-problem-finder | none
- updated_sections: [Artifact Index, Evidence/Open Questions/Stage Log if changed]
- blocking_questions: [only if gate fails]
```
