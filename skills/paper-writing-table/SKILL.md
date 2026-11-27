---
name: paper-writing-table
description: Design, audit, and generate reader-facing academic result tables from verified evidence. Use when a paper needs main comparison tables, ablation tables, robustness tables, efficiency/protocol tables, or when existing tables are overloaded, unclear, artifact-like, unfair across protocols, missing important baselines, or fail to support the paper's claims.
---

# Paper Writing Table

## Goal

Create publication-ready tables that compress evidence into clear reader questions without turning the paper into a local experiment report.

This skill owns table design and table LaTeX. Use `paper-writing-figure` for plots and visual figures, and `paper-writing-draft` for prose integration.

## Inputs

```yaml
research_context_path: Optional read-only Research Context path
project_path: Optional concrete project directory
paper_workspace_path: Optional root for paper-writing outputs; default `<project_path>/paper-writing-artifacts`
skill_workspace_path: Optional workspace for this skill; default `<paper_workspace_path>/paper-writing-table/`
stage_output_path: Optional report path; default `<skill_workspace_path>/paper-writing-table.md`
previous_outputs: Optional list of prior `paper-writing-*` outputs
parameters: Free-form options such as paper_dir, tex_entry, result_artifacts, table_scope, paper_type, style_ref, max_main_rows, allow_appendix_tables, and dry_run
```

## Read-Only Context Rules

- Treat `research_context_path`, upstream research artifacts, and prior paper-writing outputs as read-only.
- Read the paper plan, claim verification, result artifacts, claim audit if present, and any existing draft/table source before designing tables.
- If a value cannot be traced to a source artifact, do not put it in a table.
- If comparability is unclear, mark the row as blocked or diagnostic-only rather than silently mixing it into the main comparison.

## Writes

- Write only this skill's report, table design notes, generated table snippets, and requested paper/table artifacts under `skill_workspace_path`, `paper_dir`, or `output_dir`.
- Do not edit research context or research-stage outputs.
- When editing an existing paper table, preserve coauthor/user changes not related to the table problem.

## Procedure

1. Resolve paths and read relevant evidence, prior paper-writing reports, and current paper tables.
2. Build a table inventory: existing/planned table, reader question, source artifacts, rows, columns, protocol, and claim supported.
3. Classify every candidate result row:
   - `existing_method_comparison`: prior/public/competing method row with traceable results, marked as fair-main or diagnostic according to protocol comparability;
   - `matched_internal_baseline`: unadapted backbone, internal route, selector-only baseline, or same-system control used to isolate the proposed method's effect;
   - `main_comparison`: same task, comparable protocol, comparable budget/selection, central claim support; this may include existing methods and matched internal baselines, but the report must distinguish them;
   - `ablation`: component removal/addition or controlled variant of the proposed method;
   - `mechanism_ablation`: controlled variant of the same mechanism, including selection route, mining rule, evaluator condition, specificity stress test, data condition, or objective condition;
   - `robustness`: split, seed, evaluator, dataset, or setting variation;
   - `efficiency`: compute, latency, memory, cost, parameter count, or data budget;
   - `protocol`: dataset, split, metric, evaluator, or implementation summary;
   - `diagnostic`: useful but not fair as main comparison.
4. Design purpose-specific tables and multi-panel/subtable groups when a result table contains multiple controlled factors. One table or subtable panel should answer one reader question.
5. Generate LaTeX table snippets with concise captions/subcaptions and a one-sentence reader takeaway for each table or panel group.
6. Record omitted or appendix-routed evidence with reasons.
7. Write a report with table sources, comparability decisions, generated files, and next skill.

## Table Design Rules

- One table, one question. Split tables that mix main comparison, ablation, robustness, efficiency, protocol, and failure analysis.
- Do not create a generic main-paper table such as "scope evidence", "claim boundary", or "support summary" by mixing split separation, gains, retention, independent evaluators, and limitation rows. Redistribute those rows into reader-facing roles: protocol/prose for split separation, main comparison for headline gains, ablation panels for controlled variants, robustness/evaluator tables for evaluator changes, and limitations/failure analysis for unresolved margins.
- The main comparison table must include the strongest fair comparison rows supported by the evidence. Do not omit an already-run comparable baseline because it weakens the proposed method.
- For empirical papers with public baselines or publicly available competing methods, the main quantitative table must include direct public-method comparison rows when runnable evidence exists. If an important public method is not executable in the local setup, state that limitation in paper-facing prose or a footnote rather than silently omitting it.
- Do not let the proposed method be compared only to an unadapted/internal baseline when evidence for runnable public methods exists.
- Do not use a table containing only matched internal baselines, unadapted backbones, selector routes, or same-system controls as the sole table for a section titled `Comparison with Existing Methods`, `Comparison to Existing Methods`, `Comparison with Prior Methods`, or equivalent. Such a table is a matched-baseline/internal-control result, not an existing-method comparison.
- If no comparable existing-method row is supported by evidence, either create a clearly labeled diagnostic existing-method table when diagnostic evidence exists, or route back to `paper-writing-plan`/`paper-writing-draft` to rename the section/table as `Main Results`, `Matched Baseline Comparison`, `Internal Control Study`, or another honest scoped label. Do not pass by placing existing-method evidence only in prose.
- If an existing-method row uses a different split, budget, evaluator, model family, or protocol, keep it out of the fair-main block and place it in a diagnostic table/panel with explicit protocol columns and a caption stating the mismatch. Diagnostic existing-method evidence can support context, but not a fair superiority claim.
- Do not mix rows from incompatible protocols, splits, model families, candidate budgets, selection rules, evaluator families, or training regimes unless a column explicitly marks the difference and the caption states the comparison is diagnostic.
- Tables should be self-contained enough for a reader to understand the comparison without knowing local pipeline history.
- Columns must serve a claim. Remove columns that are only provenance, local bookkeeping, run IDs, artifact names, screen/session names, or controller state.
- Prefer deltas or ratios only when the baseline is visible in the same table or unambiguous from the caption.
- If a row is selector-only, post-processing-only, inspected-split-only, or otherwise not equivalent to generator-side method evidence, label it as such or move it to a diagnostic table.
- If raw artifacts contain important existing-method comparisons, ensure they appear in a main or clearly labeled diagnostic comparison table; do not bury them only in prose.
- If raw artifacts contain controlled ablation variants, do not collapse them into a scope-evidence table. Create an ablation table or multi-panel ablation table unless there is a documented evidence reason not to.
- Keep row and column counts readable. If a main table exceeds roughly 10-12 rows or has many wrapped cells, split it or move secondary evidence to appendix/supplement.
- Captions should say what the table tests, not restate every number.

## Ablation And Subtable Rules

- Treat both component-removal studies and mechanism-condition studies as ablations when they test the same proposed mechanism under controlled variants. Mechanism-condition ablations include selection route, evaluator route, mining threshold/rule, wrong-action specificity stress, objective-term setting, reference/data condition, split/seed condition, or training component.
- A flat ablation table is allowed only when all rows vary one ablated factor family under the same protocol and comparable metrics. If the rows mix two or more factor families, use subtables/panels or split into separate tables.
- Use subtables/panels when ablation evidence spans multiple controlled questions but belongs under one ablation result: for example selection/mining variants, objective/component variants, evaluator-specific robustness, or wrong-action specificity variants.
- Each subtable panel must have a short subcaption naming the ablated factor and must use comparable rows/metrics within that panel. A shared caption should state the common protocol and why the panels belong together.
- A row belongs in an ablation panel only when it is a controlled variant of the proposed method, selection rule, objective, data mining rule, evaluator, or training component. Dataset split facts, leakage separation, implementation settings, and one-off limitations are not ablations.
- Prefer a compact LaTeX structure such as two or three `subtable` panels, `minipage` panels, or grouped row blocks when it improves readability. Do not force everything into a single wide table.
- The caption must name the ablation type: e.g. "component ablation", "mechanism ablation", "route/evaluator ablation", or "mechanism diagnostics". Avoid calling a mixed condition table simply "diagnostics" when it is used to support an ablation claim.
- The table report must include an ablation factor audit listing each ablated factor family, rows assigned to it, and whether it appears as its own subtable/panel. If a mixed-factor ablation remains flat, the report must mark the table blocked and route back to `paper-writing-table`.
- If the ablation evidence is too sparse for a table, write a concise ablation paragraph and record the missing controlled variants as evidence dependencies instead of inventing rows.

## Artifact-To-Paper Rewrite Rules

- Replace local artifact language with paper language:
  - use "held-out split", not local split nicknames unless the nickname is defined as a benchmark split;
  - use "implementation details" or "training details", not screen jobs, scripts, pipeline stages, or artifact filenames;
  - use "diagnostic variant" or "analysis setting", not controller/gate terminology.
- Never include absolute paths, raw command output, JSON filenames, run IDs, or audit status columns in a manuscript table.
- Never ship manuscript tables titled or structured as `Support checks`, `sanity check`, `Gate Status`, `pass/fail`, or similar audit artifacts. Avoid columns such as `Check`, `Criterion`, `Status`, and `Result` when they encode binary pipeline decisions rather than reader-facing evidence.
- Never ship a manuscript table titled or framed as `Scope evidence` when it is a mixed audit-like summary. Convert it into purpose-specific result, ablation, robustness, protocol, or limitation content.
- A reproducibility table may summarize data, training, metrics, and compute, but it must not expose local workflow mechanics.

## Comparability Audit

For each table row, record:

| Field | Required Decision |
|---|---|
| task/protocol | same as main setting, controlled variant, or diagnostic-only |
| data split | same, different but comparable, or incompatible |
| candidate/selection budget | same, normalized, or diagnostic-only |
| training/adaptation | same class, stronger/weaker baseline, or not comparable |
| metric/evaluator | primary, independent check, or diagnostic proxy |
| claim role | headline, supporting, caveat, or appendix |

If these cannot be resolved from the evidence, fail and route to `paper-writing-claim-audit` or the upstream research owner instead of inventing a table.

## Existing Method Coverage Audit

For empirical papers, especially when the manuscript uses an `Existing Methods` comparison section or claims improvement over prior work, record whether the table set contains:

| Requirement | Decision |
|---|---|
| at least one traceable existing/prior/public competing method row | present, diagnostic-only, missing, or not applicable |
| fair-main existing-method comparability | fair, diagnostic-only, blocked, or not applicable |
| matched internal baselines separated from existing methods | yes/no |
| section/table title matches row types | yes/no |
| non-runnable or incompatible important methods explained | table note, prose note, appendix, missing, or not applicable |

If existing-method coverage is missing or diagnostic-only, the table report must state whether the manuscript should use a scoped title such as `Main Results`/`Matched Baseline Comparison` instead of `Comparison with Existing Methods`, or whether upstream research must generate comparable existing-method evidence.

## Handoff Rules

- Hand generated table snippets to `paper-writing-draft` for prose integration.
- Hand plots and non-table visualizations to `paper-writing-figure`.
- Hand table sizing/float placement problems to `paper-writing-layout`.
- Hand numeric or comparability uncertainty to `paper-writing-claim-audit`.
- Hand internal-process residue or paper-unlike table content to `paper-writing-content-review`.

## Gate

Pass only if the skill writes a report and each requested main table has a clear reader question, traceable values, fair comparability labeling, concise caption, and no local artifact/control-plane residue. For empirical papers, pass only if the table report includes an Existing Method Coverage Audit and the manuscript/table labels do not present an internal-baseline-only table as a comparison with existing methods. For ablation tables, pass only if each panel/table varies a single factor family or the report gives a defensible reason why a flat layout is clearer.

Fail when required evidence is missing, important fair comparisons are absent, an internal-baseline-only table is used as the sole `Comparison with Existing Methods` table, existing-method evidence is buried only in prose despite available table-worthy evidence, controlled ablations are collapsed into a generic scope/evidence table, mechanism/module ablations mix multiple factor families in one flat table, tables mix incompatible protocols without labeling, or table values cannot be traced.

## Output File Template

```markdown
# Paper Writing Table Output

## Gate Status
pass | fail

## Inputs Read
| Source | Path/Section | Purpose |
|---|---|---|

## Table Inventory
| Table | Reader Question | Role | Source Evidence | Decision |
|---|---|---|---|---|

## Subtable Or Panel Plan
| Parent Table | Panel/Subtable | Reader Question | Role | Shared Protocol | Decision |
|---|---|---|---|---|---|

## Ablation Factor Audit
| Table | Factor Family | Rows/Conditions | Panel/Subtable | Verdict |
|---|---|---|---|---|

## Existing Method Coverage Audit
| Requirement | Decision | Evidence | Required Action |
|---|---|---|---|
| traceable existing/prior/public method row | present/diagnostic-only/missing/not applicable | ... | ... |
| fair-main comparability | fair/diagnostic-only/blocked/not applicable | ... | ... |
| matched internal baselines separated from existing methods | yes/no | ... | ... |
| section/table title matches row types | yes/no | ... | ... |
| non-runnable or incompatible important methods explained | table note/prose note/appendix/missing/not applicable | ... | ... |

## Comparability Decisions
| Row/Method | Protocol | Budget/Selection | Metric | Claim Role | Decision |
|---|---|---|---|---|---|

## Generated Tables
| Table/Panel Group | Output Path/Snippet | Caption/Subcaptions | Reader Takeaway |
|---|---|---|---|

## Omitted Or Appendix-Routed Evidence
| Evidence | Reason | Destination |
|---|---|---|

## Quality Checks
| Check | Result | Evidence |
|---|---|---|

## Handoff
- next_skill:
- files_to_read:
- stale_downstream_gates:
- unresolved_blockers:

## Why Fail
[Only when Gate Status is fail]
```

## Reply Template

```markdown
# Paper Writing Table Update Summary

- output_file: [path]
- paper_workspace: [path]
- gate_status: pass | fail
- generated_or_modified_files: [paths]
- table_count: [N]
- next_skill: [recommended next paper-writing-* skill]
- blocking_questions: [only if fail]
```
