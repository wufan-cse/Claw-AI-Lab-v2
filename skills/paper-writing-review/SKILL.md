---
name: paper-writing-review
description: 'Review a compiled paper against declared-format writing, length, structure, evidence, figure/table, and submission-readiness gates; fail with the earliest paper-writing stage to refine.'
---

# Paper Writing Review

## Goal

Review a compiled paper as a strict submission reviewer and production gate after drafting and compilation, before improvement loops and final audits.

This skill does not edit the paper. It writes a review report with pass/fail status, blocking findings, and the earliest `paper-writing-*` stage that should be rerun.

## Inputs

```yaml
research_context_path: Optional read-only Research Context path
project_path: Optional concrete project directory
paper_workspace_path: Optional root for paper-writing outputs; default `<project_path>/paper-writing-artifacts`
skill_workspace_path: Optional workspace for this skill; default `<paper_workspace_path>/paper-writing-review/`
stage_output_path: Optional report path; default `<skill_workspace_path>/paper-writing-review.md`
previous_outputs: Optional list of prior `paper-writing-*` output files to read; if omitted, inspect logical predecessors under `paper_workspace_path`
parameters: Free-form options such as paper_dir, venue, template_name, reviewer_profile, target_pages, min_main_pages, max_main_pages, paper_type, max_rounds, and allow_network
```

## Read-Only Context Rules

- Treat `research_context_path`, upstream research artifacts, and prior paper-writing outputs as read-only.
- Read the paper plan, figure report, draft report, compile report, compiled PDF/log, and `main.tex` before judging.
- Do not use style-reference cache contents during review. Review only the actual paper, its plan, and evidence artifacts.
- If the compiled PDF or LaTeX source is missing, fail and route to `paper-writing-compile` or `paper-writing-draft`.

## Writes

- Write only this skill's report and optional review scratch artifacts under `skill_workspace_path`.
- Do not edit paper files, figures, tables, bibliography, or research context.
- Put all required fixes in the review report as actionable routing instructions.

## Procedure

1. Resolve `paper_dir`, `paper_workspace_path`, `skill_workspace_path`, and `stage_output_path`.
2. Read prior outputs in order: plan, figure, draft, compile, and any improvement-loop outputs.
3. Determine declared format/style and paper type from parameters, paper plan, or research context. If unknown, use the declared paper-writing request; otherwise record the assumption.
4. Measure total page count from `main.log` (`Output written on ... (N pages, ...)`) or another available PDF metadata tool, and separately estimate main-text pages before `References`/bibliography when references or appendix are outside the plan's page budget. Do not use total PDF pages as the length gate when the plan says references/appendix do not count.
5. Evaluate the paper against the review gates below.
6. If any blocking gate fails, set `gate_status: fail`, list blocking findings, and set `earliest_refine_skill` to the earliest stage needed.
7. If only minor nonblocking issues remain, set `gate_status: pass_with_minor_revisions` and recommend `paper-writing-improvement-loop`.
8. If all gates pass, set `gate_status: pass` and recommend the next audit skill.

## Review Gates

### 1. Format And Length

- The paper must have an explicit paper-type assumption, declared format/style, target main-text pages, and reference/appendix counting convention.
- For declared full papers, a main paper that is far below the planned full-paper range is blocking unless the user explicitly requested an extended abstract or short paper.
- For any paper type with `min_main_pages`, compare the main text before references/appendix against `min_main_pages`. If references are outside the budget and the main text is short, fail even if total PDF pages meet the target.
- Default full-paper target when no explicit override exists: follow the page budget in `paper-writing-plan`; if the plan is missing or ambiguous, route back to `paper-writing-plan` rather than inventing a format-specific target.
- If page count cannot separate references/appendix, estimate conservatively from source structure and record uncertainty.

### 2. Structure And Story

- The introduction must state problem, gap, method idea, contributions, and strongest evidence.
- Related work must synthesize and position, not merely list citations.
- Method must be detailed enough for implementation-level reproducibility.
- Main-conference/full method papers with a new objective, margin, preference loss, regularizer, estimator, constraint, selector, scoring rule, or mechanism rationale must include a lightweight paper-facing theory/formula subsection. It must contain notation, rationale assumptions, objective/loss or selection criterion, a central insight, derivation or design rationale, term-to-role interpretation, rationale limits, and a connection from formula terms to experiments or ablations. Do not require a proposition/lemma unless the paper makes a formal guarantee, bound, convergence claim, or proof-backed mechanism claim.
- Equations alone, a loss definition alone, or a generic statement that the loss is a "design rationale" is insufficient. If the Methodology does not explain why the mechanism should work under stated assumptions, this is a blocking Structure/Story finding.
- If Methodology contains propositions, lemmas, theorems, corollaries, proof sketches, bounds, or guarantee-like statements, the paper must have explicit assumptions, appendix proofs, and a current `paper-writing-proof-checker` report. Missing proofs, unchecked proofs, or overstrong guarantees are blocking.
- Empirical vision/customization papers must use the selected template's empirical structure. With `percenaai_cvpr2026`, require a top-level `Experiments` section with `Implementation details`, `Datasets`, `Baselines`, and `Metric`; then a results comparison subsection containing `Quantitative results` and `Qualitative results`; then `Ablation Studies`, `Further Analysis`, and `Applications and Limitations`. The results comparison subsection should be titled `Comparison with Existing Methods` only when existing/prior/public method rows or a diagnostic existing-method panel are present; otherwise it must use an honest scoped title such as `Main Results` or `Matched Baseline Comparison`. For other templates, require the top-level `Experiment` structure with `Implementation Details`, `Baselines`, `Datasets`, `Metrics`, `Quantitative Results`, `Qualitative Results`, `Ablation Study`, `Visualization`, `Further Analysis`, and a separate `Applications and Limitations` subsection when scope discussion is needed.
- `Further Analysis` must explain mechanism validity using at least one traceable non-table mechanism visualization when the claim depends on a mechanism. Diagnostic tables, scalar summaries, prose, or generic qualitative grids may support the section but cannot satisfy it by themselves. Fail if `Further Analysis` is mostly application prose, limitation prose, deployment examples, generic qualitative examples, or table-only diagnostics instead of visual mechanism analysis. Missing non-table mechanism visuals route to `paper-writing-figure` when source data exist or to the upstream research evidence owner when they do not; misplaced application/limitation prose routes to `paper-writing-draft`.
- Experiments must describe model, data, public and internal baselines, metrics, budgets, and evaluation protocol.
- Results must separate main comparison, ablations, analysis, and efficiency rather than collapsing evidence.
- Limitations must honestly scope unsupported claims and resource constraints.

### 3. Evidence And Claims

- Every headline claim must point to a table, figure, statistic, or verified artifact.
- Numeric comparisons must be traceable to result artifacts or claim-verification outputs.
- Unsupported claims, broad SOTA language, or hidden negative results are blocking.
- Borderline results must be described with proper uncertainty.

### 4. Figures And Tables

- If a method paper's central idea depends on a non-obvious mechanism, preference signal, residual direction, constraint, or failure-to-fix contrast, it should include an Introduction-level intuition figure or a convincing justification for omission. If missing, route to `paper-writing-intuition-figure`.
- A method paper must include a Method-section architecture/framework/pipeline figure, or an explicit and convincing justification for omission. If missing, route to `paper-writing-method-figure`.
- The Method-section figure must be an imagegen-rendered raster asset included with `\includegraphics`; a TikZ, Mermaid, FigureSpec, deterministic SVG, or LaTeX `\input{...}` diagram does not satisfy the method-figure requirement for these papers.
- The method figure must explain the mechanism or pipeline rather than duplicate result charts; it should have short readable labels, clear flow direction, and a self-contained caption.
- Research-generated mechanism/qualitative/diagnostic figures should be used only when they materially improve reader understanding. A traceable figure still fails review if it is visually weak, too cluttered, redundant with a table, hard to understand at final size, aesthetically inconsistent with the declared paper style, or disconnected from the section's argument.
- Main tables must be readable and purpose-specific.
- Main comparison, ablation, robustness, protocol, diagnostic, and efficiency tables should come from `paper-writing-table`; fail or route back there if tables are overloaded, missing important comparable baselines, missing runnable public-method rows, or mix incompatible protocols.
- A section or table titled as a comparison with existing/prior methods must contain at least one traceable existing/prior/public competing-method row, or a clearly labeled diagnostic existing-method table/panel with protocol caveats. Fail if the only table rows are unadapted/internal/matched-control routes while the section title claims existing-method comparison.
- Ablation tables must make controlled factors readable. If a mechanism/module ablation mixes multiple factor families such as selection route, evaluator route, specificity stress, objective/component setting, data/reference condition, or split/seed condition in one flat table, fail and route to `paper-writing-table` unless each factor is clearly separated by subtables/panels or grouped row blocks with explicit labels.
- If an ablation section uses route/evaluator diagnostics as evidence for a mechanism, the table/caption/prose must call it a mechanism-level or route/evaluator ablation and must state what each condition tests. Do not pass a generic diagnostic table that is being used as an ablation without this framing.
- Manuscript text, captions, and tables must not contain audit phrases such as `Support checks`, `support-check`, `sanity check`, `Gate Status`, or pass/fail table wording.
- Main evidence tables must preserve claim-reconstructability. If the reader cannot see or clearly locate the comparison universe, decision variables, primary metrics, uncertainty/statistical tests, or resource/safety/failure fields needed to judge the central claim, fail or route back to `paper-writing-table` even when the table is visually tidy.
- Component methods advertised as ablatable must have an ablation table/figure or an explicit appendix artifact.
- Adjacent figures should answer distinct reader questions and use suitable visual encodings.
- Avoid cluttered multi-line plots for only 2-3 x positions with many methods.

### 5. Writing Quality

- The paper should read like a submission, not a project note.
- Captions must be self-contained.
- Paragraphs should interpret results, not just restate values.
- The conclusion should summarize contribution, evidence, scope, and next steps without overclaiming.

## Refine Routing

Choose the earliest needed stage:

| Failure Type | earliest_refine_skill |
|---|---|
| Missing/incorrect declared format, page budget, story plan, claim-evidence map | `paper-writing-plan` |
| Missing or weak lightweight theory/story setup for main-conference method claims | `paper-writing-formula-derivation` |
| Adequate formula handoff exists but the manuscript omits the theory/story subsection | `paper-writing-draft` |
| Missing theory/derivation setup for formal method claims | `paper-writing-formula-derivation` |
| Missing appendix proof for theorem/proposition/lemma/corollary claims | `paper-writing-proof-writer` |
| Invalid, unchecked, or overstrong proof/theory claim | `paper-writing-proof-checker` |
| Missing Introduction-level intuition/mechanism figure for a non-obvious method idea | `paper-writing-intuition-figure` |
| Missing Method-section architecture/framework/pipeline figure | `paper-writing-method-figure` |
| Missing, overloaded, unfair, or unreadable result tables; missing ablation table artifact | `paper-writing-table` |
| `Comparison with Existing Methods` is satisfied only by internal/matched-control baseline rows | `paper-writing-table` |
| Mechanism/module ablation table mixes multiple controlled factor families without subtables/panels or grouped labels | `paper-writing-table` |
| Missing or unreadable result figures, poor result visualization | `paper-writing-figure` |
| `Further Analysis` lacks a traceable non-table mechanism visualization for a mechanism-dependent claim | `paper-writing-figure` |
| `Further Analysis` is filled with application/limitation prose that belongs elsewhere | `paper-writing-draft` |
| Paper is too short, shallow, poorly structured, or missing prose sections despite adequate plan/artifacts | `paper-writing-draft` |
| PDF missing, LaTeX fails, references unresolved, severe layout problems | `paper-writing-compile` |
| Mostly acceptable but needs polishing, better interpretation, or minor fixes | `paper-writing-improvement-loop` |
| Numeric mismatches | `paper-writing-claim-audit` |
| Citation metadata/context problems | `paper-writing-citation-audit` |

The review report must include `earliest_refine_skill` whenever `gate_status` is `fail`.

## Output File Template

```markdown
# Paper Writing Review Output

## Gate Status
pass | pass_with_minor_revisions | fail

## Inputs Read
| Source | Path/Section | Purpose |
|---|---|---|
| ... | ... | ... |

## Format And Page Budget
| Item | Value | Evidence |
|---|---|---|
| declared_format | ... | ... |
| paper_type | ... | ... |
| observed_pages | ... | ... |
| target_pages | ... | ... |
| length_gate | pass/fail | ... |

## Blocking Findings
| Severity | Finding | Evidence | Required Fix | earliest_refine_skill |
|---|---|---|---|---|
| ... | ... | ... | ... | ... |

## Nonblocking Suggestions
- ...

## Quality Checks
| Check | Result | Evidence |
|---|---|---|
| Format/length | pass/fail | ... |
| Structure/story | pass/fail | ... |
| Evidence/claims | pass/fail | ... |
| Figures/tables | pass/fail | ... |
| Existing-method coverage | pass/fail | comparison-with-existing-methods sections include existing/prior/public method rows or are scoped/renamed honestly |
| Ablation table structure | pass/fail | mechanism/module ablations separate controlled factor families into subtables, panels, grouped blocks, or separate tables |
| Further Analysis mechanism evidence | pass/fail | mechanism-dependent sections include a traceable non-table mechanism visualization; tables/prose only support it and applications/limitations are separate |
| Writing quality | pass/fail | ... |
| Theory/story packaging | pass/fail | full method papers with new objectives/margins/constraints include assumptions, insight, derivation/rationale, term roles, limits, and experiment closure |

## Handoff
- earliest_refine_skill:
- next_skill:
- files_to_read:
- key_assumptions:
- unresolved_blockers:

## Why Fail
[Only when gate_status is fail]
```

## Gate

Pass only if the report exists and all blocking gates pass. Fail if the compiled paper is unavailable, the paper is clearly too short for the declared format and paper type, any essential section/evidence structure is missing, a full method paper with a new objective/margin/preference signal/regularizer/estimator/constraint/selector/scoring rule/mechanism rationale lacks theory/story packaging, or a mechanism-dependent `Further Analysis` lacks a traceable non-table mechanism visualization without an explicit research-evidence blocker.

## Reply Template

```markdown
# Paper Writing Review Update Summary

- output_file: [independent output file path]
- paper_workspace: [path]
- gate_status: pass | pass_with_minor_revisions | fail
- earliest_refine_skill: [when fail]
- next_skill: [recommended next paper-writing-* skill]
- blocking_questions: [only if fail because required context is unavailable]
```
