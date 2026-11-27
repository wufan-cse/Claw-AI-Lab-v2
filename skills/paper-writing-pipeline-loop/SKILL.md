---
name: paper-writing-pipeline-loop
description: "Run the paper-writing pipeline under a hard loop controller that keeps refining draft, figures, compile, review, audits, layout, venue alignment, and content review until the paper passes, the user stops, a finite cap is reached, or a concrete blocker is recorded."
---

# Paper Writing Pipeline Loop

This skill wraps `paper-writing-pipeline` without replacing it. It is a hard outer controller for producing a venue-ready paper instead of stopping after one compiled-but-weak draft.

## Load Order

1. Read `$CODEX_HOME/skills/paper-writing-pipeline/SKILL.md`, with `$CODEX_HOME` defaulting to `~/.codex`.
2. If missing, read sibling `../paper-writing-pipeline/SKILL.md`.
3. Read `paper-writing-table/SKILL.md`, `paper-writing-layout/SKILL.md`, `paper-writing-venue-calibration/SKILL.md`, and `paper-writing-content-review/SKILL.md` when present.
4. Apply this loop controller as higher-priority runtime behavior for loop boundaries, state persistence, layout repair, final venue alignment, content review, and early-exit prevention.

The wrapped pipeline still owns the paper-writing chain, source-artifact rules, and sub-skill contracts. This loop owns only the loop report and state.

## Iron Law

Every loop iteration must produce at least one of:

- a changed paper artifact,
- a changed paper-writing report,
- a compiled PDF/log result,
- a parsed gate decision,
- a concrete stop reason.

Do not final merely because the paper compiled, an audit ran, or a reviewer produced a list of fixes. A final response is forbidden while the loop state says `can_continue: true` and `blocker: null`.

## Inputs

Accept all inputs supported by `paper-writing-pipeline`, plus these loop-specific inputs:

```yaml
loop_state_path: Optional path; default `<paper_workspace_path>/paper-writing-pipeline-loop/paper-writing-loop-state.json`
loop_artifact_dir: Optional path; default `<paper_workspace_path>/paper-writing-pipeline-loop/`
loop_output_path: Optional path; default `<loop_artifact_dir>/paper-writing-pipeline-loop.md`
wrapped_pipeline_output_path: Optional path; default `<paper_workspace_path>/paper-writing-pipeline/paper-writing-pipeline.md`
venue_calibration_output_path: Optional path; default `<paper_workspace_path>/paper-writing-venue-calibration/paper-writing-venue-calibration.md`
layout_output_path: Optional path; default `<paper_workspace_path>/paper-writing-layout/paper-writing-layout.md`
content_review_output_path: Optional path; default `<paper_workspace_path>/paper-writing-content-review/paper-writing-content-review.md`
max_loop_iterations: Optional integer or unlimited; default unlimited. Use a finite value only when the caller explicitly requests a safety cap.
max_venue_alignment_refine_attempts: Optional integer or unlimited; default unlimited.
```

Do not change the wrapped pipeline defaults except where this wrapper needs separate loop report/state files.

## Finish Line

Before executing or resuming, define the finish line:

- Wrapped `paper-writing-pipeline` has produced a traceable output report.
- The latest plan, draft, review, venue-calibration report, and loop state match the currently requested paper scope. If the current request declares main-conference/full-paper scope, a prior workshop, technical-report, short-paper, arXiv-only, or scoped-report completion is stale.
- Latest compile step has a current PDF for the requested `tex_entry`.
- The current PDF satisfies the declared main-text page budget using the plan's reference/appendix counting convention; if references are outside the budget, total PDF pages are not enough.
- `paper-writing-review` has passed or returned only nonblocking minor revisions that were addressed by the loop.
- Claim audit and citation audit have passed when the wrapped pipeline requested them.
- `paper-writing-layout` has passed after the latest source/figure/table/bibliography edit.
- Final `paper-writing-venue-calibration` has `Gate Status: pass` and `Venue Alignment Verdict: pass`.
- Final `paper-writing-content-review` has `Gate Status: pass` and `Content Review Verdict: pass`.
- Loop state has `finalization_allowed: true` and `can_continue: false`.

## Loop State

Write `loop_state_path` after every wrapped-pipeline run, sub-skill refine, compile, review, audit, layout gate, venue-alignment gate, content-review gate, blocker decision, and before any user-visible final response.

Required JSON fields:

```json
{
  "project_path": "<absolute project path or null>",
  "research_context_path": "<absolute context path or null>",
  "paper_workspace_path": "<absolute paper workspace path>",
  "paper_dir": "<absolute paper dir>",
  "requested_paper_scope": "main_conference_full_paper|workshop|technical_report|short_paper|arxiv_only|other|null",
  "observed_paper_scope": "main_conference_full_paper|workshop|technical_report|short_paper|arxiv_only|other|unknown",
  "loop_output_path": "<absolute loop report path>",
  "wrapped_pipeline_output_path": "<absolute wrapped pipeline report path>",
  "venue_calibration_output_path": "<absolute venue calibration report path>",
  "layout_output_path": "<absolute layout report path>",
  "content_review_output_path": "<absolute content review report path>",
  "loop_iteration": 0,
  "latest_action": "<stage/gate/action just attempted>",
  "latest_verified_result": "<short concrete result>",
  "latest_gate": "<paper-writing gate name>",
  "gate_status": "pass|fail|unknown",
  "wrapped_pipeline": "pass|fail|missing",
  "compile": "pass|fail|missing",
  "review": "pass|pass_with_minor_revisions|fail|missing",
  "claim_audit": "pass|fail|missing|skipped",
  "citation_audit": "pass|fail|missing|skipped",
  "layout": "pass|fail|missing",
  "venue_alignment": "pass|fail|missing",
  "content_review": "pass|fail|missing",
  "earliest_refine_skill": "<paper-writing-* skill or null>",
  "remaining_refinement_targets": [],
  "research_evidence_dependencies": [],
  "latest_pdf_path": "<absolute PDF path or null>",
  "attempt_counters": {
    "loop": 0,
    "wrapped_pipeline": 0,
    "layout": 0,
    "venue_alignment": 0,
    "content_review": 0,
    "refine_by_skill": {}
  },
  "can_continue": true,
  "next_skill": "<paper-writing-* skill/gate or null>",
  "blocker": null,
  "stop_reason": null,
  "finalization_allowed": false,
  "updated_at": "ISO-8601 timestamp"
}
```

Before finalizing, read `loop_state_path`. If it is missing, reconstruct it from the paper workspace reports, compile logs, PDF, layout report, venue-calibration report, and content-review report, then write it before deciding whether to stop.

If the user or parameters request main-conference/full-paper scope and existing reports declare workshop, short-paper, technical-report, arXiv-only, or scoped-report scope, mark the wrapped pipeline and downstream gates stale, set `can_continue: true`, and restart from `paper-writing-plan`.

## Main Loop

Run one concrete loop iteration at a time:

1. Resolve project, context, paper, wrapped-pipeline, layout, venue-calibration, content-review, loop report, and state paths.
2. Read the wrapped `paper-writing-pipeline` instructions and existing loop state.
3. Select the next smallest meaningful action:
   - run the wrapped pipeline if its output is missing or stale;
   - parse a failed wrapped-pipeline report and route to the reported `next_skill` or `earliest_refine_skill`;
   - rerun a failed paper-writing sub-skill in `refine_mode: true`;
   - recompile after any paper, figure, bibliography, or layout edit;
   - rerun `paper-writing-review`;
   - rerun claim/citation audits when source text or bibliography changed;
   - run `paper-writing-layout` after citation audit or any layout-relevant edit;
   - run final `paper-writing-venue-calibration`;
   - run final `paper-writing-content-review`;
   - parse venue-alignment or content-review refinement targets and rerun the earliest owner skill.
4. Execute exactly one primary action.
5. Verify the result by reading the produced report, PDF/log, gate status, or changed artifact.
6. Append a compact loop entry to `loop_output_path`.
7. Write `loop_state_path`.
8. Decide continue, stop, or escalate.

Continue when there is a valid `next_skill`, a failed-but-recoverable gate, stale downstream work, or a layout/venue/content-review target without a concrete blocker.

## Early-Exit Prevention

Do not stop only because:

- the PDF compiles but is too short, sparse, or visually poor;
- `paper-writing-review` fails with an `earliest_refine_skill`;
- final venue alignment fails with paper-writing refinement targets;
- final content review fails with paper-writing refinement targets;
- figures/tables are missing, unreadable, overloaded, or inconsistent with the declared paper style;
- the result narrative is weak or sections are shallow;
- the Methodology lacks the required theory/story subsection for a new objective, margin, preference signal, regularizer, estimator, constraint, selector, scoring rule, or mechanism rationale;
- `Further Analysis` lacks the required traceable non-table mechanism visualization for a mechanism-dependent claim;
- layout has overfull boxes, unresolved refs/citations, bad float placement, or template mismatch that can be repaired;
- content review finds internal pipeline/audit residue, inappropriate main-paper tables, control-plane language, local paths, or report-like content that can be removed;
- claim/citation audits find fixable mismatches;
- the paper needs full-paper section expansion, related-work synthesis, limitations, ethics, or appendix restructuring.
- a generic "write a paper" request was silently downgraded to a short/workshop/technical report without explicit user or venue instruction.
- a declared main-conference/full-paper request was downgraded to workshop, technical-report, short-paper, or arXiv-only scope because current evidence is weak.

These are routing signals. Convert them to the earliest owning `paper-writing-*` skill and continue.

## Hard Paper-Content Rules

Treat the following as recoverable paper-writing failures, not final-state warnings:

- manuscript text, captions, table files, or figure labels contain audit/control-plane phrases such as `Support checks`, `support-check`, `sanity check`, `Gate Status`, `Status` columns, `pass`, `fail`, `checklist`, `Allowed claim`, or `Not supported`;
- a paper contains theorem/proposition/lemma/corollary, proof-sketch, bound, or guarantee-like Methodology content without explicit assumptions, appendix proof pointers, proof-writer handoff, and a current proof-checker handoff;
- a main-conference/full method paper introduces a new objective, margin, preference loss, regularizer, estimator, constraint, selector, scoring rule, or mechanism rationale but lacks lightweight paper-facing theory/formula packaging with notation, assumptions, objective/loss or selection criterion, central insight, derivation or design rationale, term roles, rationale limits, and experiment-closure notes;
- the final Method-section overview is a TikZ, Mermaid, FigureSpec, deterministic SVG, or LaTeX-input diagram instead of an imagegen-rendered raster asset included with `\includegraphics`;
- a method paper with a non-obvious core mechanism lacks an Introduction-level "why it works" intuition figure, or uses a decorative/pipeline-only intro figure that does not explain the mechanism;
- the main quantitative table lacks direct public-method comparison rows when runnable public-method evidence exists, or omits a central public method without a paper-facing explanation;
- a section/table titled as `Comparison with Existing Methods`, `Comparison to Existing Methods`, `Comparison with Prior Methods`, or equivalent is satisfied only by unadapted/internal/matched-control rows and has no existing/prior/public method row or diagnostic existing-method panel;
- an empirical vision/customization paper lacks the selected template's empirical structure. With `percenaai_cvpr2026`, this means `Experiments`; `Implementation details`, `Datasets`, `Baselines`, `Metric`; a results comparison subsection with `Quantitative results` then `Qualitative results`; `Ablation Studies`, `Further Analysis`, and `Applications and Limitations`. The results comparison subsection may be titled `Comparison with Existing Methods` only when existing/prior/public method rows or a diagnostic existing-method panel are present; otherwise it must use a scoped title such as `Main Results` or `Matched Baseline Comparison`. Otherwise this means the canonical `Experiment` structure: `Implementation Details`, `Baselines`, `Datasets`, `Metrics`; `Quantitative Results`, `Qualitative Results`, `Ablation Study`, `Visualization`, `Further Analysis`; and a separate `Applications and Limitations` subsection when scope discussion is needed;
- `Further Analysis` is used as an application/limitation section instead of a mechanism-validity analysis section, duplicates a later `Applications and Limitations` section, or lacks at least one traceable non-table mechanism visualization for a mechanism-dependent claim. Diagnostic tables, scalar summaries, prose, or generic qualitative grids can support the analysis but cannot satisfy this requirement;

Route prose/structure violations to `paper-writing-draft`, theory setup violations to `paper-writing-formula-derivation`, missing proof violations to `paper-writing-proof-writer`, invalid or unchecked proof violations to `paper-writing-proof-checker`, intro intuition-figure violations to `paper-writing-intuition-figure`, method-figure violations to `paper-writing-method-figure`, comparison-table and existing-method-coverage violations to `paper-writing-table`, and missing `Further Analysis` non-table mechanism visualization to `paper-writing-figure` when source features/predictions/maps/manifests exist or to the upstream research evidence owner when they do not, then recompile and rerun stale gates.

## Valid Stop Conditions

Stop with `completed` only when the wrapped pipeline passes, layout passes, final venue alignment passes, final content review passes, the current PDF exists, and loop state allows finalization.

Do not stop with `completed` when the existing paper artifacts pass only for a weaker scope than the current request. A full-paper request must finish as a full-paper target or stop with a concrete research/evidence blocker.

Stop with `user_stopped` only when the user explicitly asks to stop or scope the run to a checkpoint.

Stop with `finite_cap_reached` only when the user explicitly set a finite loop/refine cap and that cap is reached. Record the next skill and remaining targets.

Stop with `paper_writing_blocked` only after the owning paper-writing skill attempted or concretely planned the missing work and recorded why it cannot proceed.

Concrete blockers include missing source files, missing required research evidence, unavailable private style/reference material, unavailable credentials, missing TeX tooling after attempted install/repair, broken bibliography assets, or a user-disallowed edit/compile/download. "The paper is low quality" is not a blocker.

## Venue Alignment Routing

After the wrapped pipeline completes and `paper-writing-layout` passes, always run `paper-writing-venue-calibration`.

If venue alignment fails:

1. Parse `earliest_refine_skill`, `continue_from`, `Paper-Writing Refinement Targets`, `layout_blockers`, and `research_evidence_dependencies`.
2. If only paper-writing work is needed, rerun from the earliest affected owner skill through compile, review, audits, layout, venue alignment, and content review.
3. If a `research_evidence_dependency` is blocking, record it in loop state and stop with `paper_writing_blocked` unless the caller is a research controller that can resume from a research owner stage.
4. Continue until venue alignment passes, a finite cap is reached, the user stops, or a concrete blocker is recorded.

Common mappings:

- story, declared format, page budget, claim-evidence map -> `paper-writing-plan`
- lightweight theory/formula setup, assumptions, notation, objective/loss, derivation, and theorem/proposition placement plan if any -> `paper-writing-formula-derivation`
- missing appendix proofs or proof handoff -> `paper-writing-proof-writer`
- invalid proofs, unchecked proof status, or overstrong theory guarantees -> `paper-writing-proof-checker`
- introduction intuition/mechanism figure -> `paper-writing-intuition-figure`
- method/pipeline/architecture figure -> `paper-writing-method-figure`
- result table structure, unfair/missing comparisons, table overload -> `paper-writing-table`
- result plots, qualitative panels, non-table figure structure -> `paper-writing-figure`
- length, section depth, prose, related work, result interpretation, limitations -> `paper-writing-draft`
- polish after acceptable structure -> `paper-writing-improvement-loop`
- LaTeX compile failure, references, citations rendering -> `paper-writing-compile`
- template, floats, oversized/low-information figures, table density, PDF layout -> `paper-writing-layout`
- numeric mismatch -> `paper-writing-claim-audit`
- citation metadata/context -> `paper-writing-citation-audit`
- internal pipeline/audit content in the paper, inappropriate table/figure content, control-plane prose -> `paper-writing-content-review` for diagnosis, then its reported owner skill

## Content Review Routing

After venue alignment passes, always run `paper-writing-content-review`.

If content review fails:

1. Parse `earliest_refine_skill`, `continue_from`, `Refinement Targets`, and `stale_downstream_gates`.
2. Rerun from the earliest affected owner skill. Common examples:
   - internal/audit prose in title, abstract, body, limitations, or conclusion -> `paper-writing-draft`;
   - formal-theory setup gaps -> `paper-writing-formula-derivation`;
   - missing appendix proofs -> `paper-writing-proof-writer`;
   - invalid or unchecked proofs -> `paper-writing-proof-checker`;
   - internal/audit table in main paper or overloaded/unfair result tables -> `paper-writing-table`;
   - internal/audit non-table figure in main paper -> `paper-writing-figure`;
   - layout-only placement/space issue -> `paper-writing-layout`;
   - numeric support issue -> `paper-writing-claim-audit`;
   - citation-context issue -> `paper-writing-citation-audit`.
3. Recompile and rerun stale downstream gates in order: review when prose/structure changed, claim/citation audits when semantics/citations changed, layout, venue calibration, and content review.
4. Continue until content review passes, a finite cap is reached, the user stops, or a concrete blocker is recorded.

## Loop Report

Write `loop_output_path` as this wrapper's own report.

Template:

```markdown
# Paper Writing Pipeline Loop Report

## Gate Status
pass | fail | running

## Loop Iterations
| Iteration | Action | Verified Result | Gate | Next Skill | Notes |
|---:|---|---|---|---|---|

## Refinement Decisions
| Trigger | Parsed Targets | Earliest Owner | Action Taken | Result |
|---|---|---|---|---|

## Venue Alignment Gate
| Attempt | Gate | Output File | Verdict | Earliest Refine Skill | Notes |
|---:|---|---|---|---|---|

## Content Review Gate
| Attempt | Gate | Output File | Verdict | Earliest Refine Skill | Notes |
|---:|---|---|---|---|---|

## Finalization Check
| Loop State | Can Continue | Blocker | Finalization Allowed | Stop Reason |
|---|---|---|---|---|

## Blocking Questions
- none
```

## Finalization Checklist

Before any final response:

1. Read `loop_state_path`.
2. Read the latest wrapped-pipeline output and final venue-calibration output.
3. Read the latest layout and content-review outputs.
4. Confirm `finalization_allowed: true`.
5. Confirm `can_continue: false`.
6. Confirm `blocker` is either `null` for completed runs or a concrete blocker for failed runs.
7. If any check fails, update state and continue from `next_skill`.

## Reply Template

```markdown
# Paper Writing Pipeline Loop Summary

- loop_state_path: [path]
- loop_output_path: [path]
- wrapped_pipeline_output_path: [path]
- venue_calibration_output_path: [path]
- layout_output_path: [path]
- content_review_output_path: [path]
- paper_workspace: [path]
- paper_dir: [path]
- latest_pdf_path: [path or none]
- gate_status: pass | fail | running
- layout: pass | fail | missing
- content_review: pass | fail | missing
- stop_reason: completed | user_stopped | finite_cap_reached | paper_writing_blocked
- finalization_allowed: true | false
- can_continue: true | false
- next_skill: [skill or none]
- blocker: [none or concrete blocker]
```
