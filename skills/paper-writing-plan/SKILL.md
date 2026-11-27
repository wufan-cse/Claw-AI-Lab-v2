---
name: paper-writing-plan
description: 'Create a paper outline, story spine, section plan, figure plan, and claim-evidence matrix from completed research outputs.'
---

# Paper Writing Plan

## Goal

Create the paper outline, story spine, section plan, figure plan, and evidence-to-claim matrix from the completed research pipeline.

Use the shared Research Context, upstream stage output files, explicit paper artifacts, and prior `paper-writing-*` outputs as source material.

## Inputs

```yaml
research_context_path: Optional read-only Research Context path
project_path: Optional concrete project directory
paper_workspace_path: Optional root for paper-writing outputs; default `<project_path>/paper-writing-artifacts` or `<directory-of-research_context_path>/paper-writing-artifacts`
skill_workspace_path: Optional workspace for this skill; default `<paper_workspace_path>/paper-writing-plan/`
stage_output_path: Optional report path; default `<skill_workspace_path>/paper-writing-plan.md`
previous_outputs: Optional list of prior `paper-writing-*` output files to read; if omitted, inspect logical predecessors under `paper_workspace_path`
parameters: Free-form options such as paper_dir, output_dir, figure_dir, venue, style_ref, template_name, section, result_artifacts, tex_entry, bibliography_path, compile_engine, max_rounds, reviewer_profile, sync_direction, dry_run, and allow_network
```

## Read-Only Context Rules

- Treat `research_context_path` as read-only. Do not initialize it, rewrite it, append to it, or update `Artifact Index`, `Evidence`, `Open Questions`, or `Stage Log`.
- Read the shared context sections that matter for writing: `Topic`, `Benchmark`, `Method Candidates`, `Hypothesis`, `Experiment Plan`, `Claim Verification`, qualitative evidence artifacts, `Final Conclusion`, `Evidence`, and the supplied `Artifact Index`.
- Open upstream output files listed in the supplied `Artifact Index` when the shared context summary is too compact.
- Read prior `paper-writing-*` outputs before drafting downstream artifacts. Prefer explicit `previous_outputs`; otherwise use the default paper chain order and files under `paper_workspace_path`.
- If `research_context_path` is missing, proceed from explicit files and parameters only, and record that limitation in this skill's output report.

## Writes

- Write only this skill's report, requested paper artifacts, and auxiliary files under `skill_workspace_path`, `paper_dir`, `figure_dir`, or `output_dir`.
- Do not edit existing research skills or their outputs.
- Before changing an existing paper artifact, inspect it and make targeted edits that preserve user/coauthor changes.
- Put handoff metadata in this skill's output report, not in the shared Research Context.

## Procedure

1. Resolve `paper_workspace_path`, `skill_workspace_path`, and `stage_output_path`.
2. Read the shared context and upstream outputs as read-only inputs.
3. Read prior paper-writing outputs relevant to this skill.
4. Load `references/legacy-skill.md` for the detailed migrated ARIS workflow, but ignore any legacy instruction that says to update shared context, Artifact Index, Stage Log, or Open Questions.
5. Adapt legacy sub-skill names to the prefixed skill names below.
6. Produce PAPER_PLAN-style outline, contribution spine, section plan, theory/method rationale plan, table plan, figure plan, and claim/evidence matrix.
7. Write a concise handoff section listing generated files, assumptions, unresolved blockers, and recommended next `paper-writing-*` skill.

## Result Presentation Contract

- In the Figure Plan, include an Introduction-level intuition/mechanism figure when the core contribution depends on a non-obvious "why it works" idea, such as a margin, preference signal, residual direction, constraint, causal mechanism, or failure-to-fix contrast. Route this artifact to `paper-writing-intuition-figure`.
- In the Figure Plan, include at least one Method-section method/architecture/pipeline figure for method papers, or explicitly justify omission. Route this artifact to `paper-writing-method-figure`, not to the result plotting skill.
- Keep the Introduction intuition figure distinct from the Method overview: the intuition figure explains the core mechanism in one compact concept; the Method overview explains the full pipeline, architecture, training, and evaluation flow.
- Method-section overview figures must be planned as imagegen-rendered raster assets. Do not plan a TikZ, Mermaid, FigureSpec, deterministic SVG, or LaTeX-input diagram as the final method figure.
- The method figure plan must specify the reader question, figure type (`architecture_diagram`, `pipeline_overview`, `concept_illustration`, `comparison_illustration`, or related), intended section placement, core components, and short in-figure labels.
- If the method contribution depends on a margin, objective, preference, regularizer, constraint, estimator, or theoretical mechanism, include a Lightweight Theory/Formula Plan and route it to `paper-writing-formula-derivation`. The plan must state how notation, assumptions, objectives/losses, constraints, and short derivations motivate implementation choices and which experiments close the loop.
- Lightweight theory/formula packaging is required for main-conference method papers. It should normally be a paper-facing subsection with notation, assumptions, an objective/loss, a compact derivation or design rationale, and experiment-closure notes. Do not require a proposition/lemma/theorem or appendix proof unless the paper will make a formal guarantee, bound, convergence claim, or proof-backed mechanism claim.
- If the paper should include formal statements, add a Proof Plan that decides whether each formal item is a proposition, lemma, theorem, corollary, or proof sketch. Route only these formal statements to `paper-writing-proof-writer` and `paper-writing-proof-checker`. Do not plan theorem-like claims unless their assumptions and proof obligations are explicit.
- If `research-qualitative-evidence-visualizer` appears in the Artifact Index, plan at least one qualitative/mechanism figure or explicitly route it to appendix/supplement. Do not ignore saved qualitative evidence when the paper's method claim depends on mechanism behavior.
- For empirical method papers, plan `Further Analysis` as mechanism-validity analysis, not as applications or limitations. It should answer why or where the proposed mechanism works using at least one traceable non-table mechanism visualization such as t-SNE/UMAP/PCA feature projections, attention/activation/attribution maps, nearest-neighbor or retrieval views, score-distribution shifts, counterfactual panels, layer/region sensitivity maps, or error-slice visuals. Diagnostic tables and scalar summaries may support the visual analysis but cannot replace it. Plan `Applications and Limitations` separately when needed.
- If no traceable non-table mechanism visualization exists for a mechanism-dependent claim, record a missing-evidence dependency and route to `paper-writing-figure` when the source data are available, or to the upstream research evidence owner when new features/predictions/attention maps must be generated. Do not substitute application examples, limitation prose, generic qualitative grids, or table-only diagnostics for `Further Analysis`.
- In the Figure Plan, assign each verified experiment/result artifact to exactly one primary role: main table, ablation table, figure, appendix/supplement table, or prose-only support.
- Do not collapse main comparisons, component ablations, dataset/budget sweeps, paired statistical tests, and efficiency/memory results into one overloaded table.
- Include a Table Plan and route it to `paper-writing-table`. For empirical papers, default to separate purpose-specific tables:
  - existing-method comparison table with traceable prior/public/competing-method rows when comparable or diagnostic existing-method evidence exists;
  - matched-baseline/internal-control table when the available evidence only compares the proposed method to an unadapted backbone, same-system route, selector, or other internal control;
  - component ablation table when the method has ablatable components or ablation variants exist in the results;
  - robustness/statistics table for split, seed, evaluator, dataset, or uncertainty checks;
  - efficiency/protocol table only when it answers a separate reader question;
  - appendix/supplement tables for full grids, paired statistical tests, per-dataset breakdowns, and detailed efficiency/memory results when too large for the main paper.
- If existing-method comparisons were executed upstream, the Table Plan must decide whether each is a main fair comparison, diagnostic comparison, appendix/supplement item, or excluded evidence with reason. Do not leave important baseline comparisons only in prose.
- Do not plan a section titled `Comparison with Existing Methods` unless the Table Plan includes at least one traceable existing/prior/public method row, or a clearly labeled diagnostic existing-method table/panel with protocol differences. If only matched internal baselines exist, plan a scoped section title such as `Main Results` or `Matched Baseline Comparison` and record the missing existing-method evidence dependency.
- If a central public method cannot be executed, plan a paper-facing limitation note rather than silently omitting it from the comparison discussion.
- If raw artifacts contain ablation variants (`no_*`, `w/o`, `minus_*`, component names), explicitly plan an ablation table or mark why it is not included.
- If ablation evidence tests multiple factor families for one mechanism, explicitly plan a multi-panel/subtable ablation table or multiple purpose-specific ablation tables. Factor families include component removal, selection/mining route, evaluator route, wrong-action specificity, objective-term setting, data/reference condition, and split/seed condition.
- Do not plan a single flat ablation table that mixes multiple factor families unless the plan records a concrete readability reason and assigns columns/subcaptions that keep each controlled question separable.
- For each planned figure, include a one-line design rationale: reader question, data shape, chosen visual encoding, and why it is not redundant with neighboring figures.
- Plan visual diversity across the core result figures. Avoid placing two adjacent figures that both use the same chart type and answer the same comparison question unless they are intentionally paired panels.
- Choose and record the LaTeX template in the plan handoff. Use `percenaai_cvpr2026` when `parameters.template_name` is `percenaai_cvpr2026`, when the user asks for the PercenaAI template, or by default for CVPR/ICCV/3DV-style vision/customization papers without a more specific venue template.
- For empirical vision/customization papers using `percenaai_cvpr2026`, plan a single top-level `Experiments` section with opening paragraphs ordered as `Implementation details`, `Datasets`, `Baselines`, and `Metric`; then a results comparison subsection. Name it `Comparison with Existing Methods` only when the table plan includes traceable existing/prior/public method rows or a diagnostic existing-method panel; otherwise use a scoped title such as `Main Results` or `Matched Baseline Comparison`. Include `Quantitative results` and `Qualitative results` paragraphs; then `Ablation Studies`, `Further Analysis`, and `Applications and Limitations`. `Further Analysis` must include a traceable non-table mechanism visualization for mechanism-dependent claims; applications and limitations belong only in the separate `Applications and Limitations` subsection.
- For other empirical vision/customization papers, plan a single top-level `Experiment` section with opening paragraphs ordered as `Implementation Details`, `Baselines`, `Datasets`, and `Metrics`, followed by subsections ordered as `Quantitative Results`, `Qualitative Results`, `Ablation Study`, `Visualization`, `Further Analysis`, and, when scope discussion is needed, `Applications and Limitations`. `Further Analysis` must include a traceable non-table mechanism visualization for mechanism-dependent claims; do not plan `Application` or `Limitation` paragraphs under it.
- Do not plan manuscript tables or captions with audit phrases such as `Support checks`, `support-check`, `sanity check`, `Gate Status`, or pass/fail status wording.

## Page Budget Contract

- Always include paper type, target main-text pages, reference/appendix counting convention, and section-level page budget in the plan.
- For declared main-conference/full papers, target a full-length main text and do not downgrade to workshop, extended abstract, or technical report because evidence is weak. If the evidence cannot support the required page/evidence bar honestly, fail with concrete research/evidence dependencies instead of changing the paper type.
- A generic request to "write a paper" or "write a paper from scratch" is a full research-paper request unless the user, venue, or controller explicitly asks for a short paper, extended abstract, workshop note, demo, poster paper, or technical report. Do not silently downgrade to workshop/technical-report scope because evidence is weak; fail the plan with research/evidence dependencies instead.
- For CCF-A/top-tier empirical AI/CV/ML/NLP papers, use full-paper defaults unless official venue rules or the user specify otherwise: `target_main_pages: 8`, `min_main_pages: 7`, and `max_main_pages` equal to the official main-paper limit when known. For venues with longer limits, use the official limit and still set a non-negotiable `min_main_pages`.
- The plan must include a section-level page budget that can realistically reach `min_main_pages`, including target lengths for Introduction, Related Work, Method, Experiment, analysis/limitations, and conclusion. Do not allocate a full-paper target while leaving most sections as paragraph-only placeholders.
- Record whether references are inside or outside the main-text page limit according to the selected style or user instruction; do not assume references consume the same budget as body pages.
- The page budget must be measured as main text before `References`/bibliography when references are outside the limit. Total PDF pages are not an acceptable substitute for `target_main_pages` or `min_main_pages`.
- If evidence is insufficient to fill the target length honestly, mark the gap and route to research/evidence repair rather than silently drafting a short paper. The plan should fail with concrete missing evidence targets when the available results cannot support at least `min_main_pages`.
- The plan handoff to `paper-writing-draft` must explicitly state `template_name`, `paper_type`, `target_main_pages`, `min_main_pages`, `max_main_pages`, reference/appendix counting, and section page budgets. Downstream skills should treat missing values as a stale or failed plan.

## Legacy Name Map

- `paper-writing` -> `paper-writing-pipeline`
- `paper-plan` -> `paper-writing-plan`
- `intuition-figure` -> `paper-writing-intuition-figure`
- `paper-write` -> `paper-writing-draft`
- `paper-table` -> `paper-writing-table`
- `paper-figure` -> `paper-writing-figure`
- `figure-spec` -> `paper-writing-figure-spec`
- `mermaid-diagram` -> `paper-writing-mermaid-diagram`
- `paper-illustration` -> `paper-writing-illustration`
- `paper-illustration-image2` -> `paper-writing-illustration-image2`
- `paper-compile` -> `paper-writing-compile`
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

Pass only if this skill writes its output report, the requested deliverable is traceable to the shared context, upstream outputs, explicit inputs, or prior `paper-writing-*` outputs, and the plan contains an enforceable page budget for the declared paper type. For empirical method papers, pass only if `Further Analysis` is planned as mechanism-validity analysis with a traceable non-table mechanism visualization source or a recorded missing-evidence dependency; application/limitation prose, generic qualitative grids, and table-only diagnostics are not valid substitutes. For full papers, the report must include `target_main_pages`, `min_main_pages`, `max_main_pages` when applicable, reference/appendix counting, and section-level page budgets. Fail with `why_fail` when required source files, evidence, paper artifacts, tools, credentials, compilation results, or full-paper page-budget evidence are missing.

## Output File Template

```markdown
# Paper Writing Plan Output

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

## Template Plan
- template_name:
- venue_or_style:
- empirical_structure:

## Further Analysis Plan
| Mechanism Question | Evidence Source | Non-table Mechanism Visual | Supporting Diagnostics | Paper Placement | Status |
|---|---|---|---|---|---|
| ... | ... | ... | table/statistic/prose if any | Further Analysis | planned/missing/routed |

## Existing Method Coverage Plan
| Existing Method Evidence | Comparable Status | Planned Table/Section | If Missing Or Diagnostic-Only |
|---|---|---|---|
| ... | fair-main/diagnostic-only/missing/not applicable | ... | rename section / limitation / research dependency |

## Actions Taken
- [command/edit/review step]

## Quality Checks
| Check | Result | Evidence |
|---|---|---|
| ... | pass/fail/blocked | ... |

## Handoff
- next_skill:
- files_to_read:
- key_assumptions:
- unresolved_blockers:

## Why Fail
[Only when gate fails]
```

## Reply Template

```markdown
# Paper Writing Plan Update Summary

- output_file: [independent output file path]
- paper_workspace: [path]
- gate_status: pass | fail
- template_name: [planned template, if any]
- generated_or_modified_files: [paths]
- next_skill: [recommended next paper-writing-* skill, if any]
- blocking_questions: [only if gate fails]
```
