---
name: paper-writing-pipeline
description: 'Orchestrate the paper-writing chain using shared context, upstream outputs, explicit paper artifacts, prior paper-writing outputs, a layout gate, venue-alignment gate, and final content-review gate.'
---

# Paper Writing Pipeline

## Goal

Orchestrate the paper-writing chain using the shared Research Context, upstream stage outputs, explicit paper artifacts, prior paper-writing outputs, a layout gate, venue-alignment gate, and final content-review gate.

Use the shared Research Context, upstream stage output files, explicit paper artifacts, and prior `paper-writing-*` outputs as source material.

## Paper-Writing Chain

The caller decides where this chain sits in a larger workflow. When enough inputs are available, the default paper-writing order is:

1. `paper-writing-plan`
2. `paper-writing-formula-derivation` when the method needs assumptions, notation, objectives, losses, or theory-to-experiment closure
3. `paper-writing-proof-writer` only when the paper will include formal propositions, lemmas, theorems, corollaries, bounds, guarantees, or proof-backed mechanism claims
4. `paper-writing-proof-checker` immediately after proof writing, before drafting depends on those formal claims
5. `paper-writing-intuition-figure` for Introduction-level "why it works" mechanism/concept figures when the core idea is non-obvious
6. `paper-writing-method-figure` for Method-section conceptual/method image prompts and imagegen-rendered method figures
7. `paper-writing-table` for main comparison, ablation, robustness, protocol, diagnostic, and efficiency table design
8. `paper-writing-figure` for result plots, qualitative panels, and non-table visualizations
9. `paper-writing-figure-spec | paper-writing-illustration | paper-writing-illustration-image2 | paper-writing-mermaid-diagram` only for non-method artifacts or explicitly requested supplemental diagrams; the final Method-section overview must remain imagegen-rendered
10. `paper-writing-draft`
11. `paper-writing-compile`
12. `paper-writing-review` (length, structure, evidence, figure/table, and writing-quality gate)
13. `paper-writing-improvement-loop` (peer review, text fixes, evidence/ablation repair plan, recompile)
14. `paper-writing-claim-audit`
15. `paper-writing-citation-audit`
16. `paper-writing-layout` (LaTeX/PDF layout, float placement, figure/table footprint, and visual polish gate)
17. `paper-writing-venue-calibration` (declared-target formatting, examples, layout, and writing-readiness gate)
18. `paper-writing-content-review` (final content hygiene and paper-readiness gate)

Optional downstream skills such as `paper-writing-slides`, `paper-writing-poster`, `paper-writing-talk`, `paper-writing-rebuttal`, and `paper-writing-resubmit-pipeline` run only when requested.

Ablation planning is not a standalone paper-writing skill. If peer review finds that a claim needs mechanism-isolation experiments, baseline variants, or sensitivity checks, `paper-writing-improvement-loop` records those requirements in its peer-review repair plan.

## Inputs

```yaml
research_context_path: Optional read-only Research Context path
project_path: Optional concrete project directory
paper_workspace_path: Optional root for paper-writing outputs; default `<project_path>/paper-writing-artifacts` or `<directory-of-research_context_path>/paper-writing-artifacts`
skill_workspace_path: Optional workspace for this skill; default `<paper_workspace_path>/paper-writing-pipeline/`
stage_output_path: Optional report path; default `<skill_workspace_path>/paper-writing-pipeline.md`
previous_outputs: Optional list of prior `paper-writing-*` output files to read; if omitted, inspect logical predecessors under `paper_workspace_path`
parameters: Free-form options such as paper_dir, output_dir, figure_dir, venue, style_ref, template_name, section, result_artifacts, tex_entry, bibliography_path, compile_engine, max_rounds, reviewer_profile, sync_direction, dry_run, and allow_network
paper_venue_calibration_workspace_path: Optional venue-alignment workspace; default `<paper_workspace_path>/paper-writing-venue-calibration/`
paper_venue_calibration_output_path: Optional venue-alignment report path; default `<paper_venue_calibration_workspace_path>/paper-writing-venue-calibration.md`
paper_layout_workspace_path: Optional layout workspace; default `<paper_workspace_path>/paper-writing-layout/`
paper_layout_output_path: Optional layout report path; default `<paper_layout_workspace_path>/paper-writing-layout.md`
paper_content_review_workspace_path: Optional content-review workspace; default `<paper_workspace_path>/paper-writing-content-review/`
paper_content_review_output_path: Optional content-review report path; default `<paper_content_review_workspace_path>/paper-writing-content-review.md`
```

## Read-Only Context Rules

- Treat `research_context_path` as read-only. Do not initialize it, rewrite it, append to it, or update `Artifact Index`, `Evidence`, `Open Questions`, or `Stage Log`.
- Read the shared context sections that matter for writing: `Topic`, `Benchmark`, `Method Candidates`, `Hypothesis`, `Experiment Plan`, `Claim Verification`, `Final Conclusion`, `Evidence`, and the supplied `Artifact Index`.
- Open upstream output files listed in the supplied `Artifact Index` when the shared context summary is too compact.
- Read prior `paper-writing-*` outputs before drafting downstream artifacts. Prefer explicit `previous_outputs`; otherwise use the default paper chain order and files under `paper_workspace_path`.
- If `research_context_path` is missing, proceed from explicit files and parameters only, and record that limitation in this skill's output report.

## Writes

- Write only this skill's report, requested paper artifacts, and auxiliary files under `skill_workspace_path`, `paper_dir`, `figure_dir`, or `output_dir`.
- Do not edit existing research skills or their outputs.
- Before changing an existing paper artifact, inspect it and make targeted edits that preserve user/coauthor changes.
- Put handoff metadata in this skill's output report, not in the shared Research Context.

## Core Paper-Content Invariants

- Theory/story invariant: a main-conference/full method paper that introduces a new objective, margin, preference loss, regularizer, estimator, constraint, selector, scoring rule, or mechanism rationale must have a current `paper-writing-formula-derivation` handoff and a Methodology subsection or paragraph containing assumptions, notation, objective/loss or selection criterion, central insight, derivation or design rationale, term-to-role interpretation, rationale limits, and experiment/ablation closure. Equations alone, a loss definition alone, or generic implementation prose does not satisfy this invariant. If the handoff is missing, route to `paper-writing-formula-derivation`; if the handoff exists but the manuscript omits it, route to `paper-writing-draft`.
- Formal-proof invariant: propositions, lemmas, theorems, corollaries, bounds, convergence claims, or guarantee-like mechanism claims require explicit assumptions, proof obligations, `paper-writing-proof-writer`, and `paper-writing-proof-checker`. Stylized rationales must not be presented as guarantees about real systems.
- Further Analysis invariant: for mechanism-dependent empirical papers, `Further Analysis` must contain at least one traceable non-table mechanism visualization in the main text unless the paper explicitly records a research-evidence blocker. Diagnostic tables, scalar summaries, prose, or generic qualitative grids may support the analysis but cannot by themselves satisfy this invariant. Valid non-table visuals include feature projections, attention/activation/attribution maps, score or margin distributions, retrieval/nearest-neighbor views, counterfactual panels, layer/region sensitivity maps, and error-slice visualizations. If source features/predictions/maps/manifests exist, route missing visuals to `paper-writing-figure`; if they do not, record an upstream research evidence dependency.
- Scope-section invariant: `Further Analysis` is not an application or limitations slot. Application demos, deployment examples, failure cases, and scope limitations must live in `Applications and Limitations` or another venue-appropriate discussion section.

## Procedure

1. Resolve `paper_workspace_path`, `skill_workspace_path`, and `stage_output_path`.
2. Read the shared context and upstream outputs as read-only inputs.
3. Read prior paper-writing outputs relevant to this skill.
4. Load `references/legacy-skill.md` for the detailed migrated ARIS workflow, but ignore any legacy instruction that says to update shared context, Artifact Index, Stage Log, or Open Questions.
5. Adapt legacy sub-skill names to the prefixed skill names below.
6. Produce a paper-writing pipeline report and the downstream paper artifacts requested by the user.
7. Run `paper-writing-layout` after compile, review, improvement, claim audit, and citation audit have produced current reports.
8. Run `paper-writing-venue-calibration` after layout passes.
9. Run final `paper-writing-content-review` after venue calibration passes.
10. If layout, venue calibration, or content review fails, rerun from its `earliest_refine_skill`, then recompile, rerun stale review/audits/layout/venue/content gates, and stop only when all final gates pass.
11. Write a concise handoff section listing generated files, assumptions, unresolved blockers, layout status, venue-alignment status, content-review status, and recommended next `paper-writing-*` skill.

## Result Presentation Gate

- After `paper-writing-plan`, check that the Figure Plan separates main comparisons, ablations, dataset/budget trends, statistics, and efficiency/memory artifacts instead of routing them all to one aggregate table.
- For method papers whose contribution relies on an optimization, margin, preference, constraint, regularizer, estimator, selector, scoring rule, or theoretical rationale, enforce the Theory/story invariant before drafting. The derivation must connect assumptions/objectives to the experiment design; do not let the Method section remain only an implementation narrative.
- For main-conference/full empirical method papers, `paper-writing-formula-derivation` must produce lightweight paper-facing theory/formula packaging: notation, assumptions, objective/loss, training or selection criterion, central insight, compact derivation or mechanism rationale, term roles, rationale limits, and experiment-closure notes. A theorem/proposition is optional and should appear only when defensible.
- If the plan or formula derivation introduces a formal proposition, lemma, theorem, corollary, convergence claim, bound, guarantee, or proof-backed mechanism claim, run `paper-writing-proof-writer` and then `paper-writing-proof-checker` before drafting. The Methodology section should contain notation, assumptions, formal statements, and proof sketches or interpretations; complete proofs belong in the appendix. Do not let the main paper contain unproved formal claims, and do not promote a stylized rationale into a guarantee about real models.
- If proof checker fails, rerun from the earliest owner it identifies (`paper-writing-formula-derivation` for invalid setup, `paper-writing-proof-writer` for missing/incorrect proof, or `paper-writing-draft` for placement/wording), then recompile and rerun stale downstream gates.
- When the paper's core idea is non-obvious, run `paper-writing-intuition-figure` before drafting to create an Introduction-level mechanism figure. This figure should explain why the method should work, not duplicate the full pipeline.
- For method papers, run `paper-writing-method-figure` before drafting unless the plan explicitly justifies why no Method-section architecture/framework/pipeline figure is needed.
- The method figure artifact should include a structured `FIGURE_PROMPT` block, generated prompt JSON/Markdown, and rendered image status. The final paper figure must be an imagegen-rendered raster asset inserted with `\includegraphics`, not TikZ, Mermaid, FigureSpec, deterministic SVG, or a LaTeX-input diagram.
- After `paper-writing-table` and before `paper-writing-draft`, inspect generated tables. If a main table mixes baselines, ablations, budget sweeps, statistical intervals, and efficiency/memory into one artifact, repair by splitting it or rerun/redo the table step.
- If existing-method comparisons were run and are comparable to the proposed method, require a main or clearly labeled diagnostic comparison table. Do not allow important baselines to exist only in prose.
- If runnable public-method evidence exists, require direct public-method rows in the main quantitative table or a clear diagnostic table. If an important public method is not executable, require a paper-facing reason in the Baselines paragraph or caption note.
- Do not allow an internal-baseline-only table to occupy a section titled `Comparison with Existing Methods` or equivalent. If existing-method evidence is missing or diagnostic-only, rerun `paper-writing-table` for an Existing Method Coverage Audit and either create a diagnostic existing-method table/panel or route to `paper-writing-draft` to rename/scope the section honestly.
- For empirical vision/customization papers, require the selected template's empirical section structure. With `percenaai_cvpr2026`, require `Experiments`; `Implementation details`, `Datasets`, `Baselines`, `Metric`; a results comparison subsection with `Quantitative results` and `Qualitative results`; then `Ablation Studies`, `Further Analysis`, and `Applications and Limitations`. Name the results comparison subsection `Comparison with Existing Methods` only when existing/prior/public method rows or a diagnostic existing-method panel are present; otherwise require a scoped title such as `Main Results` or `Matched Baseline Comparison`. For other templates, require the canonical `Experiment` structure with `Implementation Details`, `Baselines`, `Datasets`, `Metrics`; then `Quantitative Results`, `Qualitative Results`, `Ablation Study`, `Visualization`, `Further Analysis`; and a separate `Applications and Limitations` subsection when scope discussion is needed.
- Treat `Further Analysis` as a mechanism-validity slot and enforce the Further Analysis invariant. For mechanism-dependent claims, require at least one traceable non-table mechanism visualization in the main text; diagnostic tables, scalar summaries, prose, or generic qualitative grids can support but cannot satisfy the requirement. Route missing non-table mechanism visuals to `paper-writing-figure` when source data exist, route absent source data to the upstream research evidence owner, and route misplaced application/limitation prose to `paper-writing-draft`.
- Also inspect for evidence-preserving compression: every main result artifact supporting a central claim must retain enough comparison coverage and decision variables for a reader to reconstruct the claim. Do not accept lossy rollups, selected subsets, aggregate-only summaries, or prose-only shortcuts that hide claim-critical baselines, variants, settings/datasets, primary metrics, uncertainty/statistical tests, or resource/safety/failure fields; rerun `paper-writing-table` for table defects and `paper-writing-figure` for non-table visual defects.
- Before compile/review, scan the manuscript body, captions, table files, and method-figure labels for paper-facing audit phrases: `Support checks`, `support-check`, `sanity check`, `Gate Status`, `Status` columns, `pass`, `fail`, `checklist`, `Allowed claim`, and `Not supported`.
- Inspect upstream research-generated mechanism/qualitative/diagnostic figures as candidate paper artifacts, not automatic inclusions. Require `paper-writing-figure` to record which candidates were used, adapted, moved to appendix, converted to table/prose, or omitted, with reasons based on traceability, visual polish, information density, readability, story fit, and nonredundancy.
- If method components are ablatable and result artifacts contain ablation variants, require an ablation table artifact from `paper-writing-table` or an explicit documented reason for omission.
- Check figure diversity and readability before drafting. If adjacent result figures use the same chart type for the same comparison, or if a multi-line plot has only 2-3 x positions with many methods, redesign the figure set.
- In the pipeline report, list generated theory/derivation handoffs, proof handoffs, proof-checker reports, intuition figures, method figures, main tables, ablation tables, result figures, and appendix/supplement artifacts separately.

## Paper Review Gate

- After `paper-writing-compile`, run `paper-writing-review` before improvement loops, claim audit, or citation audit.
- If `paper-writing-review` returns `fail`, do not proceed downstream. Rerun from its `earliest_refine_skill`, then recompile and rerun `paper-writing-review`.
- The review blocks common writing failures that compile/audit stages miss: too-short full-paper drafts, missing page budget, shallow section coverage, weak result narrative, unreadable figures/tables, unsupported headline claims, or submission-unready writing.
- For declared full-paper submissions, treat a clearly short main paper as blocking unless the user explicitly requested a short paper or extended abstract.
- For page-budget gates, count main text before references/appendix according to the plan's counting convention. If references are outside the budget, total PDF pages cannot satisfy `min_main_pages`.
- Record the review decision, observed pages, target pages, and refine loop in the pipeline report.

## Layout Gate

- After `paper-writing-citation-audit`, run `paper-writing-layout` before final venue calibration.
- This gate owns visual/LaTeX repair: page budget, float order, oversized or low-information figures, unreadable tables, whitespace, template health, and whether figures/tables earn their main-text space.
- If `paper-writing-layout` returns `fail`, do not proceed to venue calibration. Rerun from its `earliest_refine_skill`, then recompile and rerun any stale claim/citation audits before rerunning layout.
- If layout repair changes source text, numbers, citations, or evidence semantics, mark claim and/or citation audits stale and rerun them before venue calibration.
- If layout repair compacts result tables, verify that the comparison universe, decision variables, and claim-critical evidence are still visible or explicitly referenced enough to support the claim; otherwise route back to `paper-writing-figure` instead of passing a visually neat but under-informative paper.
- Record before/after page count, modified layout artifacts, stale gates, and any remaining layout risks in the pipeline report.

## Final Venue Alignment Gate

- After `paper-writing-layout` passes, run `paper-writing-venue-calibration`.
- The final gate compares the compiled PDF and source against the declared format/style, accepted-paper or target-style examples when available, page/section expectations, figure/table style, layout health, and writing depth.
- If `paper-writing-venue-calibration` returns `fail`, do not mark the pipeline passed. Parse `earliest_refine_skill`, `continue_from`, and `Paper-Writing Refinement Targets`, rerun from the earliest owner, then recompile and rerun all stale downstream gates.
- Treat a compiled but short, incomplete, or ugly PDF as `draft_only` until final venue alignment passes.
- When final venue alignment identifies a `research_evidence_dependency`, record it in this pipeline report and fail with a blocker instead of inventing unsupported prose.
- The pipeline report must include the venue-alignment report path, gate status, verdict, major gaps, and next owner skill.

## Final Content Review Gate

- After `paper-writing-venue-calibration` passes, run `paper-writing-content-review`.
- This final gate catches paper-content failures that compile, layout, claim audit, citation audit, and venue calibration can miss: internal pipeline/audit tables, control-plane language, local paths, debug residue, report-like claim-boundary tables, inappropriate captions, non-imagegen method diagrams, missing public-method comparison rows, noncanonical empirical section structure, and reviewer-facing story/content defects.
- If `paper-writing-content-review` returns `fail`, do not mark the pipeline passed. Parse `earliest_refine_skill`, `continue_from`, and refinement targets, rerun from the earliest owner, then recompile and rerun all stale downstream gates including layout, venue calibration, and content review.
- Content review should route table-specific content leakage or overloaded tables to `paper-writing-table`, non-table figure content leakage to `paper-writing-figure`, prose/story leakage to `paper-writing-draft`, layout-only issues to `paper-writing-layout`, numeric support issues to `paper-writing-claim-audit`, and citation-context issues to `paper-writing-citation-audit`.
- The pipeline report must include the content-review report path, gate status, verdict, major findings, and next owner skill.

## Legacy Name Map

- `paper-writing` -> `paper-writing-pipeline`
- `paper-plan` -> `paper-writing-plan`
- `intuition-figure` -> `paper-writing-intuition-figure`
- `paper-write` -> `paper-writing-draft`
- `paper-table` -> `paper-writing-table`
- `paper-figure` -> `paper-writing-figure`
- `method-figure` -> `paper-writing-method-figure`
- `figure-spec` -> `paper-writing-figure-spec`
- `mermaid-diagram` -> `paper-writing-mermaid-diagram`
- `paper-illustration` -> `paper-writing-illustration`
- `paper-illustration-image2` -> `paper-writing-illustration-image2`
- `paper-compile` -> `paper-writing-compile`
- `paper-layout` -> `paper-writing-layout`
- `paper-review` -> `paper-writing-review`
- `paper-venue-calibration` -> `paper-writing-venue-calibration`
- `paper-content-review` -> `paper-writing-content-review`
- `auto-paper-improvement-loop` -> `paper-writing-improvement-loop`
- `paper-claim-audit` -> `paper-writing-claim-audit`
- `citation-audit` -> `paper-writing-citation-audit`
- `result-to-claim` -> `paper-writing-result-to-claim`
- `formula-derivation` -> `paper-writing-formula-derivation`
- `proof-writer` -> `paper-writing-proof-writer`
- `proof-checker` -> `paper-writing-proof-checker`
- `writing-systems-papers` -> `paper-writing-systems-papers`
- `kill-argument` -> `paper-writing-kill-argument`
- `rebuttal` -> `paper-writing-rebuttal`
- `resubmit-pipeline` -> `paper-writing-resubmit-pipeline`
- `paper-slides` -> `paper-writing-slides`
- `slides-polish` -> `paper-writing-slides-polish`
- `paper-talk` -> `paper-writing-talk`
- `paper-poster` -> `paper-writing-poster`
- `overleaf-sync` -> `paper-writing-overleaf-sync`

## Legacy Resources

- Full migrated legacy procedure: `references/legacy-skill.md`.
- Shared references used by legacy procedures live in `../shared-references/`.
- Repository helpers should resolve under `/root/autodl-tmp/research-workspace/tools` first, then this skill's `scripts/` directory if present.
- Legacy references to ARIS, Claude Code, or `mcp__codex__codex` mean: preserve the intent of independent review, audit separation, or iterative refinement using the best available Codex mechanism. Record any fallback in this skill's report.

## Gate

Pass only if this skill writes its output report, the requested deliverable is traceable to the shared context, upstream outputs, explicit inputs, or prior `paper-writing-*` outputs, the Core Paper-Content Invariants are satisfied or blocked by explicit research evidence dependencies, the latest `paper-writing-layout` report has `Gate Status: pass`, the latest `paper-writing-venue-calibration` report has `Gate Status: pass` and `Venue Alignment Verdict: pass`, and the latest `paper-writing-content-review` report has `Gate Status: pass` and `Content Review Verdict: pass`. Fail with `why_fail` when required source files, evidence, paper artifacts, tools, credentials, compilation results, layout requirements, venue-alignment requirements, or content-review requirements are missing.

## Output File Template

```markdown
# Paper Writing Pipeline Output

## Gate Status
pass | fail

## Inputs Read
| Source | Path/Section | Purpose |
|---|---|---|
| research_context | ... | ... |
| upstream_output | ... | ... |
| previous_paper_output | ... | ... |

## Deliverables
- [artifact path and purpose]

## Actions Taken
- [command/edit/review step]

## Quality Checks
| Check | Result | Evidence |
|---|---|---|
| ... | pass/fail/blocked | ... |

## Final Venue Alignment Gate
| Gate | Output File | Venue | Verdict | Earliest Refine Skill | Notes |
|---|---|---|---|---|---|
| pass/fail | ... | ... | pass/fail | ... | ... |

## Final Content Review Gate
| Gate | Output File | Verdict | Earliest Refine Skill | Notes |
|---|---|---|---|---|
| pass/fail | ... | pass/fail | ... | ... |

## Handoff
- next_skill:
- files_to_read:
- key_assumptions:
- layout_report:
- venue_alignment_report:
- content_review_report:
- venue_alignment_major_gaps:
- content_review_major_findings:
- unresolved_blockers:

## Why Fail
[Only when gate fails]
```

## Reply Template

```markdown
# Paper Writing Pipeline Update Summary

- output_file: [independent output file path]
- paper_workspace: [path]
- gate_status: pass | fail
- venue_alignment: pass | fail | missing
- venue_alignment_output_file: [path or none]
- layout: pass | fail | missing
- layout_output_file: [path or none]
- content_review: pass | fail | missing
- content_review_output_file: [path or none]
- generated_or_modified_files: [paths]
- next_skill: [recommended next paper-writing-* skill, if any]
- blocking_questions: [only if gate fails]
```
