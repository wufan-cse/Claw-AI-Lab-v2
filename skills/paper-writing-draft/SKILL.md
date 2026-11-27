---
name: paper-writing-draft
description: 'Draft or revise LaTeX paper source from the paper-writing plan, shared context, figures, and prior paper-writing outputs.'
---

# Paper Writing Draft

## Goal

Draft or revise LaTeX paper source from the paper-writing plan, shared Research Context, figures, and prior paper-writing outputs.

Use the shared Research Context, upstream stage output files, explicit paper artifacts, and prior `paper-writing-*` outputs as source material.

## Inputs

```yaml
research_context_path: Optional read-only Research Context path
project_path: Optional concrete project directory
paper_workspace_path: Optional root for paper-writing outputs; default `<project_path>/paper-writing-artifacts` or `<directory-of-research_context_path>/paper-writing-artifacts`
skill_workspace_path: Optional workspace for this skill; default `<paper_workspace_path>/paper-writing-draft/`
stage_output_path: Optional report path; default `<skill_workspace_path>/paper-writing-draft.md`
previous_outputs: Optional list of prior `paper-writing-*` output files to read; if omitted, inspect logical predecessors under `paper_workspace_path`
parameters: Free-form options such as paper_dir, output_dir, figure_dir, venue, style_ref, template_name, section, result_artifacts, tex_entry, bibliography_path, compile_engine, max_rounds, reviewer_profile, sync_direction, dry_run, and allow_network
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

## Procedure

1. Resolve `paper_workspace_path`, `skill_workspace_path`, and `stage_output_path`.
2. Read the shared context and upstream outputs as read-only inputs.
3. Read prior paper-writing outputs relevant to this skill.
4. Load `references/legacy-skill.md` for the detailed migrated ARIS workflow, but ignore any legacy instruction that says to update shared context, Artifact Index, Stage Log, or Open Questions.
5. Adapt legacy sub-skill names to the prefixed skill names below.
6. Select and materialize the LaTeX template according to `Template Selection`.
7. Produce LaTeX source files, bibliography handoff, draft notes, and unresolved TODOs.
8. Write a concise handoff section listing generated files, assumptions, unresolved blockers, template used, and recommended next `paper-writing-*` skill.

## Template Selection

- Bundled PercenaAI CVPR template: `templates/percenaai_cvpr2026/`. It is copied from `/root/autodl-tmp/research-workspace/PercenaAI_Template.zip` and contains `main.tex`, `preamble.tex`, `cvpr.sty`, `main.bib`, `ieeenat_fullname.bst`, and `rebuttal.tex`.
- Use `percenaai_cvpr2026` when `parameters.template_name` is `percenaai_cvpr2026`, when the user asks for the PercenaAI template, or by default for CVPR/ICCV/3DV-style vision/customization papers when no more specific venue template is supplied.
- When starting a new `paper_dir` from this template, copy all files from `templates/percenaai_cvpr2026/` into `paper_dir`, use `main.tex` as `tex_entry`, keep `preamble.tex`, `cvpr.sty`, and `ieeenat_fullname.bst` together, and keep the bibliography file named `main.bib` unless the user supplies another bibliography path.
- Preserve the PercenaAI author block unless the user supplies authors. Replace the title, abstract, body, `\methodname`, `\task`, repository `TODO`, and every remaining `TODO` placeholder with paper-specific content before handoff.
- Keep the CVPR package mode aligned with the target: `[review]` for anonymous review submissions, no option for camera-ready, and `[pagenumbers]` only for arXiv/internal drafts or when explicitly requested.
- The bundled template guards optional packages such as `algorithm`, `algorithmicx`, `algpseudocode`, and `bbding` with `\IfFileExists`. Do not emit algorithm environments or `bbding` symbols unless the package is available or the compile environment is prepared.
- Record the selected template and copied/replaced template files in this skill's output report.

## Paperization Rules

- Write the manuscript as an academic paper, not a transcript of local experimentation.
- Do not describe internal artifacts, scripts, screen sessions, run IDs, local filenames, controller gates, or pipeline stages in the paper body unless the user explicitly asks for a reproducibility appendix and the detail is reader-facing.
- Convert local process language into standard paper language: dataset/split, protocol, implementation details, training details, evaluation metrics, diagnostic variants, limitations, and reproducibility notes.
- Put caveats where readers expect them: threats to validity, limitations, result interpretation, or appendix. Do not let caveats dominate the title, abstract, or contribution statement unless they are central negative-result claims.
- If prior reports include a formula/derivation handoff, use it to make the Method section start from objective, assumptions, and mechanism before implementation details.
- If prior reports include a proof-writer or proof-checker handoff, place notation, assumptions, formal statements, and compact proof sketches or interpretations in the Methodology section, and place complete proofs in an appendix. Do not leave theorem/proposition/lemma/corollary statements in the main text without an appendix proof pointer and a passing proof-checker handoff.
- For main-conference/full method papers with a new objective, margin, preference loss, regularizer, estimator, or constraint, do not draft a Method section that is only implementation narrative. Require a current formula-derivation handoff with lightweight paper-facing theory/formula packaging: notation, assumptions, objective/loss, derivation or design rationale, and experiment-closure notes. Require proof-writer and proof-checker handoffs only when the draft includes formal statements, bounds, guarantees, or proof-backed mechanism claims.
- For those papers, the manuscript must include a named theory/story subsection or paragraph in Methodology, before or alongside implementation details. Acceptable labels include `Mechanistic Insight`, `Theoretical Motivation`, `Design Rationale`, or a domain-specific equivalent. This text must explain the central insight, rationale assumptions, derivation or design rationale, term roles, limitations, and how experiments test the assumptions. Equations alone, a loss definition alone, or the sentence "this is a design rationale" does not satisfy this requirement.
- If the formula-derivation handoff lacks the theory/story packet, route back to `paper-writing-formula-derivation` instead of improvising unsupported theory in the draft. If the handoff is adequate but the manuscript omits the theory/story subsection, fail the draft handoff or revise the draft before compiling.
- When a proof is only valid under stylized assumptions, write the main-text claim as a stylized proposition or rationale, not as a guarantee about real diffusion models, real datasets, or open-world behavior.
- Close the method loop in prose: theory or design rationale -> implementation choice -> table/figure/experiment that evaluates it.

## Manuscript Language Ban

- Never put audit/control-plane phrases in the paper body, captions, figure labels, table captions, or table columns. Banned manuscript phrases include `Support checks`, `support-check`, `sanity check`, `Gate Status`, `Status`, `pass`, `fail`, `checklist`, `Allowed claim`, `Not supported`, `earliest_refine_skill`, and similar pipeline/report wording.
- Rewrite audit-style material into paper-facing language such as "scope evidence", "claim boundary", "specificity margin", "diagnostic analysis", "limitations", or "threats to validity".
- Do not create manuscript tables with columns such as `Check`, `Criterion`, `Value`, and `Status`. If the paper needs to state scope, use reader-facing evidence items and interpretations without binary audit labels.
- Scan the LaTeX sources and included table/caption files for these phrases before handing off to compile or review.

## Empirical Section Structure

For empirical vision/customization papers, choose the structure from the selected LaTeX template.

When using `percenaai_cvpr2026`, use exactly one empirical section named `\section{Experiments}`. Its opening paragraphs must appear in this order:

1. `\paragraph{Implementation details.}`
2. `\paragraph{Datasets.}`
3. `\paragraph{Baselines.}`
4. `\paragraph{Metric.}`

Then use these subsections in order:

1. `\subsection{Comparison with Existing Methods}` when existing/prior/public method rows are present; otherwise use a scoped results title such as `\subsection{Main Results}` or `\subsection{Matched Baseline Comparison}`
2. `\subsection{Ablation Studies}`
3. `\subsection{Further Analysis}`
4. `\subsection{Applications and Limitations}`

Inside the results comparison subsection, include `\paragraph{Quantitative results.}` followed by `\paragraph{Qualitative results.}`.

For other empirical vision/customization papers unless the user explicitly requests a different venue template, use exactly one empirical section named `\section{Experiment}`. Its opening paragraphs must appear in this order:

1. `\paragraph{Implementation Details.}`
2. `\paragraph{Baselines.}`
3. `\paragraph{Datasets.}`
4. `\paragraph{Metrics.}`

Then use these subsections in order:

1. `\subsection{Quantitative Results}`
2. `\subsection{Qualitative Results}`
3. `\subsection{Ablation Study}`
4. `\subsection{Visualization}`
5. `\subsection{Further Analysis}`
6. `\subsection{Applications and Limitations}` when the paper needs application or scope discussion

Do not put `\paragraph{Application.}` or `\paragraph{Limitation.}` under `Further Analysis`. Do not split the empirical narrative into separate `Protocol` and `Results` top-level sections unless the venue or user explicitly requires that structure.

## Results Section Rules

- For empirical papers covered by the structure above, write results under the selected empirical section (`\section{Experiments}` for `percenaai_cvpr2026`, otherwise `\section{Experiment}`) rather than a separate `\section{Results}`.
- Present the main equal-budget/equal-setting comparison first, then separate ablations, statistics, dataset analysis, and efficiency discussion.
- Do not use one large table as a substitute for the evidence structure. A table should answer one reader question.
- Read `paper-writing-table` output before drafting results when it exists. Do not redesign tables in prose or merge purpose-specific tables back into one overloaded table.
- If existing-method comparisons were run, discuss them where the corresponding main or diagnostic comparison table appears. Do not hide important comparisons only in text.
- Do not put an internal-baseline-only table under a `Comparison with Existing Methods` heading. If the table rows are only unadapted backbones, same-system routes, selector variants, or matched controls, use a scoped heading such as `Main Results`, `Matched Baseline Comparison`, or `Internal Control Results`, and explain separately why existing-method evidence is unavailable or diagnostic-only.
- If `paper-writing-table` reports diagnostic-only existing-method evidence, place it in a clearly labeled diagnostic comparison table/panel or appendix pointer with protocol caveats; do not let prose alone carry the only existing-method comparison when a table-worthy artifact exists.
- If the method is described as component-based or "fully ablatable", include a separate ablation table or a clear appendix pointer backed by an actual generated artifact.
- If the method uses mechanism-level ablations rather than module-removal ablations, say so explicitly and name the controlled factor in each panel or paragraph. Valid mechanism ablations include selection route, evaluator route, mining rule, wrong-action specificity stress, objective-term setting, and data/reference condition.
- Do not flatten a table-driven mechanism/module ablation that mixes multiple controlled factor families. Preserve the `paper-writing-table` subtable/panel design, or route back to `paper-writing-table` if the table handoff mixes selection, evaluator, specificity, objective, data, and component conditions in one undifferentiated table.
- When prose refers to an ablation table with multiple panels, explain the role of each panel separately. Do not imply that all rows are the same type of ablation.
- `Further Analysis` is for mechanism validity and explanatory visualization. For mechanism-dependent claims it must interpret at least one traceable non-table mechanism visual, such as t-SNE/UMAP/PCA feature projections, attention/activation/attribution maps, retrieval or nearest-neighbor views, score distributions, counterfactual panels, layer/region sensitivity maps, error-slice visuals, or other mechanism-facing figures. Diagnostic tables, scalar summaries, prose, or generic qualitative grids may support but cannot replace that visual. It must not be filled with application demos, limitation discussion, or generic qualitative examples that do not explain the mechanism.
- Keep applications, deployment examples, failure cases, and scope limitations in `Applications and Limitations` or a venue-appropriate discussion section. If the available artifacts cannot support a real non-table mechanism analysis figure, route back to `paper-writing-figure` or the upstream research evidence owner instead of drafting a placeholder `Further Analysis`.
- Keep main-paper tables compact. Move full grids, per-dataset rows, paired intervals, and detailed memory/latency tables to appendix/supplement when they would make the main table hard to read.
- In the narrative, state what each table/figure supports and avoid implying unshown experiments are covered by an aggregate table.
- Keep adjacent result figures visually and semantically distinct: for example, use one figure for absolute main performance and another for dataset/task deltas or error analysis, rather than repeating the same chart grammar.

## Length Compliance

- Read the page budget from `paper-writing-plan` before drafting.
- For declared full papers, do not emit a clearly short draft unless the plan explicitly calls for a short paper or extended abstract. Treat any full-paper draft below `min_main_pages` as a failed draft handoff, not as a draft to polish.
- If the plan lacks `paper_type`, `target_main_pages`, `min_main_pages`, reference/appendix counting, or section-level page budgets, route back to `paper-writing-plan` instead of inventing a compact target.
- For CCF-A/top-tier empirical AI/CV/ML/NLP papers without an explicit short-paper request, assume `target_main_pages: 8` and `min_main_pages: 7` only as a fallback for detecting short drafts; still route back to `paper-writing-plan` to record the official budget.
- Before handoff, estimate or compile page count. If main text is below `min_main_pages`, continue expanding from paper substance or fail with `why_fail: insufficient evidence for full-paper length`; do not mark the draft pass.
- Estimate main-text length before references/appendix using the plan's counting convention. Do not treat total PDF pages as satisfying `min_main_pages` when references are excluded.
- Expand substantively according to the section budget: stronger motivation and contribution framing, synthesized related work, implementation-level method detail, complete experimental protocol, direct public baselines, quantitative interpretation, qualitative evidence, ablation study, visualization/mechanism analysis, applications, limitations, and reproducibility notes. Do not add filler, repeated caveats, or local process narrative.
- If the available evidence cannot honestly support the page budget, record concrete research/evidence dependencies and route to the upstream research owner rather than stretching weak results into prose.
- When a compiled review later fails for short length, expand substantively using the same evidence-backed section budget. Do not pad with filler.

## Legacy Name Map

- `paper-writing` -> `paper-writing-pipeline`
- `paper-plan` -> `paper-writing-plan`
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

Pass only if this skill writes its output report, the requested deliverable is traceable to the shared context, upstream outputs, explicit inputs, or prior `paper-writing-*` outputs, and the draft satisfies the page budget declared by `paper-writing-plan`. For empirical method papers, pass only if `Further Analysis` includes traceable non-table mechanism visualization when the claim is mechanism-dependent and application/limitation content is placed in a separate scope section; if mechanism visual evidence is missing, fail or route back rather than filling the section with unrelated prose or table-only diagnostics. For full papers, a draft below `min_main_pages` must fail or explicitly route to research/evidence repair; it must not pass as a compact technical report. For full method papers with new objectives, margins, preference signals, regularizers, estimators, constraints, selectors, scoring rules, or mechanism rationales, pass only if the manuscript contains the theory/story subsection described above or explicitly fails back to `paper-writing-formula-derivation`. Fail with `why_fail` when required source files, evidence, paper artifacts, tools, credentials, compilation results, page-budget inputs, defensible theory/story packaging, or evidence needed for full-paper length are missing.

## Output File Template

```markdown
# Paper Writing Draft Output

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

## Template Used
- template_name:
- source_template_path:
- tex_entry:
- copied_or_reused_files:

## Actions Taken
- [command/edit/review step]

## Quality Checks
| Check | Result | Evidence |
|---|---|---|
| ... | pass/fail/blocked | ... |
| theory/story subsection present | pass/fail | Methodology includes assumptions, central insight, mechanism rationale, term roles, limitations, and experiment closure |
| Further Analysis mechanism content | pass/fail/blocked | mechanism-dependent sections include a traceable non-table mechanism visualization and do not duplicate applications/limitations |
| Existing-method section/table match | pass/fail/blocked | Existing Methods headings contain existing/prior/public method rows or are renamed/scoped honestly |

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
# Paper Writing Draft Update Summary

- output_file: [independent output file path]
- paper_workspace: [path]
- gate_status: pass | fail
- template_name: [selected template, if any]
- generated_or_modified_files: [paths]
- next_skill: [recommended next paper-writing-* skill, if any]
- blocking_questions: [only if gate fails]
```
