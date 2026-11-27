---
name: paper-writing-layout
description: "Audit and repair LaTeX/PDF paper layout after compile and audits: page budget, float placement, figure/table density, whitespace, typography, captions, cross-reference placement, and submission-style visual polish. Use when a compiled paper has crowded, sparse, oversized, late-floating, or style-inconsistent figures/tables."
---

# Paper Writing Layout

## Goal

Make the compiled paper visually submission-ready without changing the scientific claim. This skill owns LaTeX/PDF layout repair: float placement, figure/table footprint, page budget, whitespace, typography, caption density, table sizing, and whether a visual artifact earns the space it consumes.

Run this after claim/citation audits and before venue calibration. If a layout edit changes claim text, numbers, citations, or evidence semantics, mark the affected downstream audits stale and rerun them.

## Reads & Writes

- Reads: `main.tex`, included tables/figures, bibliography when needed for layout, compiled PDF, build log, prior `paper-writing-*` reports, optional research context/upstream outputs as read-only context.
- Writes: this skill's report, targeted paper/layout artifacts under `paper_dir`, and optional scratch files under `skill_workspace_path`.
- May edit LaTeX/table/figure layout, captions, float specifiers, figure composition, and space-heavy presentation.
- Must not invent results, change numbers silently, broaden/narrow claims, or hide required limitations.

## Inputs

```yaml
research_context_path: Optional read-only Research Context path
project_path: Optional project directory
paper_workspace_path: Optional root for paper-writing outputs; default `<project_path>/paper-writing-artifacts`
skill_workspace_path: Optional workspace; default `<paper_workspace_path>/paper-writing-layout/`
stage_output_path: Optional report path; default `<skill_workspace_path>/paper-writing-layout.md`
previous_outputs: Optional list of prior `paper-writing-*` reports
parameters: Free-form options such as paper_dir, tex_entry, pdf_path, venue, target_pages, max_pages, allow_semantic_edits=false, compile_engine, and strictness
```

Path rules:

- `paper_dir` defaults to `<project_path>/paper`.
- `tex_entry` defaults to `<paper_dir>/main.tex`.
- `pdf_path` defaults to the compiled PDF named in `paper-writing-compile`, then `<paper_dir>/main.pdf`.

## Layout Gates

Fail and repair when any of these are present:

- fatal compile errors, unresolved references/citations, overfull boxes, missing figures, or bad bibliography rendering;
- floats appear after references, far away from first discussion, or queue into float-only pages without reason;
- a figure/table uses large space for low information, duplicates another visual, or is better represented as a compact table/prose/appendix item;
- a research-generated mechanism/qualitative/diagnostic figure is traceable but visually weak, cluttered, hard to parse, aesthetically out of step with the paper, or less explanatory than a compact table/prose alternative;
- tables are unreadable, too wide, too dense, contain wrapped fragments that obscure the result, or use font sizes below the declared paper style;
- result tables are visually tidy but over-compressed, hiding the comparison universe, decision variables, or evidence-bearing metrics needed to reconstruct and judge the main claim;
- captions are too long, non-self-contained, or repeat body prose;
- page budget is exceeded, or the paper is visibly sparse/uneven for the intended paper format;
- template, margins, page size, column format, fonts, or title/author block do not match the declared paper style.

Internal pipeline/control-plane content found inside the paper should be recorded as a content risk and routed to `paper-writing-content-review` or `paper-writing-draft`; do not bury it through visual compaction.

## Procedure

1. Resolve paths and read current source, PDF metadata, build log, and prior compile/review/audit reports.
2. Inspect the PDF with available tools such as `pdfinfo`, `pdftotext -layout`, and log greps for `Warning`, `undefined`, `Citation`, `Reference`, `Overfull`, and `Error`.
3. Build a float inventory: each table/figure, first textual reference, actual placement, space footprint, information role, and whether it belongs in main text.
4. Apply targeted repairs:
   - merge redundant figures;
   - shrink or recrop oversized figures only if labels remain readable;
   - convert low-information figures to compact tables/prose;
   - adapt, redraw, appendix, or remove upstream mechanism figures that do not earn main-paper space through visual polish, information value, readability, and story fit;
   - split overloaded tables or route table redesign to `paper-writing-table` while preserving evidence-bearing rows/columns;
   - prefer full-width floats, label shortening, row grouping, appendix spillover, or purpose-specific table splits before dropping claim-critical rows, settings, metrics, uncertainty/statistical tests, or resource/safety/failure fields;
   - adjust float placement parameters and specifiers;
   - move supplementary detail out of the main paper when the selected format permits appendices;
   - remove unused internal-report tables from the paper source.
5. Recompile after edits. Rerun enough times to settle cross-references.
6. Reinspect PDF/log and write a report with before/after page count, changed artifacts, remaining layout risks, and stale downstream gates.

## Refine Routing

If this skill cannot repair a problem directly, set `Gate Status: fail` and route:

| Failure Type | earliest_refine_skill |
|---|---|
| Missing/wrong declared format or page budget | `paper-writing-plan` |
| Missing method/framework/pipeline figure | `paper-writing-method-figure` |
| Missing/unreadable result tables or overloaded table design | `paper-writing-table` |
| Missing/unreadable result figures or overloaded non-table visual design | `paper-writing-figure` |
| Text must be rewritten to remove internal/process content or improve story flow | `paper-writing-draft` |
| Mostly local layout/float/BibTeX/compile issue | `paper-writing-layout` |
| Numeric meaning changed or claim support unclear after layout edit | `paper-writing-claim-audit` |
| Citation text or bibliography changed after layout edit | `paper-writing-citation-audit` |
| Final visual style still inconsistent with the declared paper format | `paper-writing-venue-calibration` |
| Final paper contains inappropriate content despite clean layout | `paper-writing-content-review` |

## Gate

Pass only if the latest compiled PDF exists, the log has no fatal errors/unresolved refs/citations/overfull boxes, floats and tables are readable and near their discussion, no low-information artifact consumes excessive main-text space, evidence-bearing result tables preserve claim-reconstructability, and any semantic changes are routed to the appropriate stale downstream audit.

## Output File Template

```markdown
# Paper Writing Layout Report

## Gate Status
pass | fail

## Inputs Read
| Source | Path/Section | Purpose |
|---|---|---|

## Layout Inventory
| Artifact | First Mention | Actual Placement | Footprint | Role | Decision |
|---|---|---|---|---|---|

## Actions Taken
- ...

## Quality Checks
| Check | Result | Evidence |
|---|---|---|
| compile/log health | pass/fail | ... |
| page budget | pass/fail | ... |
| float placement | pass/fail | ... |
| figure/table density | pass/fail | ... |
| readability | pass/fail | ... |
| semantic drift | pass/fail | ... |

## Handoff
- earliest_refine_skill:
- next_skill:
- stale_downstream_gates:
- files_to_read:
- unresolved_blockers:

## Why Fail
[Only when Gate Status is fail]
```

## Reply Template

```markdown
# Paper Writing Layout Update Summary

- output_file: [path]
- paper_workspace: [path]
- gate_status: pass | fail
- pdf_path: [path]
- page_count: [N]
- modified_files: [paths]
- earliest_refine_skill: [when fail]
- stale_downstream_gates: [list]
- blocking_questions: [only if fail because required context/tooling is unavailable]
```
