---
name: paper-writing-content-review
description: "Run a strict final content-readiness review of a compiled paper after venue calibration. Detect internal pipeline/audit artifacts, inappropriate tables, control-plane language, unsupported or awkward paper content, and reviewer-facing risks; fail with the earliest paper-writing owner skill to rerun."
---

# Paper Writing Content Review

## Goal

Act as an independent final paper-content reviewer, analogous in stance to `research-context-peer-reviewer` but scoped to paper writing. This is not a venue-style/layout-only check and not a claim-number audit. It asks: would a skeptical human reader see inappropriate content, internal process residue, unsupported framing, or paper-unlike material that should be removed before submission?

This skill is a reviewer only. It does not edit the paper. It writes a controller-ready report that routes failures back to the earliest owning `paper-writing-*` skill.

## Reviewer Stance

Be strict, skeptical, and reader-centered. A paper can compile, pass citation/claim audits, and pass venue calibration while still containing material that should not be in the paper. Fail when main text, tables, captions, or figures expose internal pipeline decisions, audit scaffolding, local-only paths, debugging notes, unsupported caveats, or report-style content that belongs in artifacts rather than the manuscript.

Scope/limitation honesty is good; control-plane residue is not. Prose such as "we do not evaluate external retrieval" can be appropriate in Limitations. A table titled like an audit checklist, with rows such as "Allowed claim", "Not supported", "Gate Status", or "earliest_refine_skill", is inappropriate for the paper body.

## Reads & Writes

- Reads: compiled PDF, LaTeX source, included tables/figures, bibliography, compile/layout/review/claim-audit/citation-audit/venue-calibration reports, optional research context/upstream outputs as read-only context.
- Writes: only this skill's report and optional scratch notes under `skill_workspace_path`.
- Never edits paper files, figures, bibliography, prior reports, or research context.

## Inputs

```yaml
research_context_path: Optional read-only Research Context path
project_path: Optional project directory
paper_workspace_path: Optional root for paper-writing outputs; default `<project_path>/paper-writing-artifacts`
skill_workspace_path: Optional workspace; default `<paper_workspace_path>/paper-writing-content-review/`
stage_output_path: Optional report path; default `<skill_workspace_path>/paper-writing-content-review.md`
previous_outputs: Optional list of prior `paper-writing-*` reports
parameters: Free-form options such as paper_dir, tex_entry, pdf_path, venue, template_name, paper_type, reviewer_profile, strictness, max_findings, and venue_calibration_path
```

Path rules:

- `paper_dir` defaults to `<project_path>/paper`.
- `pdf_path` defaults to the compiled PDF named in `paper-writing-compile`, then `<paper_dir>/main.pdf`.
- `tex_entry` defaults to `<paper_dir>/main.tex`.

## Content Gates

Fail if any main-paper content contains:

- internal pipeline/report language: `Gate Status`, `Handoff`, `earliest_refine_skill`, `continue_from`, `Artifact Index`, `Stage Log`, `Allowed claim`, `Boundary`, `Not supported` checklist rows, controller notes, `Support checks`, `support-check`, `sanity check`, `checklist`, or pass/fail gate tables;
- local/debug residue: absolute local paths, raw command output, stack traces, TODOs, placeholders, "unknown compiler availability", private workspace names, or tool-specific implementation notes irrelevant to readers;
- paper-unlike audit scaffolding: claim-boundary tables, venue-calibration tables, pipeline report tables, or "this gate enforced" language placed in the manuscript;
- formal-theory defects: theorem/proposition/lemma/corollary statements without explicit assumptions, appendix proof pointers, or a current proof-checker handoff; guarantee-like wording whose proof only covers a stylized model;
- missing lightweight theory/formula packaging in a main-conference/full method paper whose claimed contribution is a new objective, margin, preference loss, regularizer, estimator, constraint, selector, scoring rule, or mechanism rationale;
- local-experiment artifact narrative: manuscript text or tables centered on artifact names, run folders, script names, screen sessions, JSON filenames, controller reports, or local bookkeeping rather than paper-level methods, protocols, and evidence;
- unsupported or awkward framing: title/abstract/conclusion overclaiming, caveats so prominent that they read like excuses, or claims contradicted by result tables;
- result presentation defects not purely visual: tables/figures whose rows/columns encode internal process rather than reader-facing evidence, or tables that mix multiple unrelated reader questions;
- empirical-section structure defects for vision/customization papers: when using `percenaai_cvpr2026`, missing `\section{Experiments}`, missing the ordered paragraphs `Implementation details`, `Datasets`, `Baselines`, `Metric`, missing a results comparison subsection with `Quantitative results` then `Qualitative results`, using `Comparison with Existing Methods` for an internal-baseline-only table, or missing `Ablation Studies`, `Further Analysis`, and `Applications and Limitations`; otherwise, missing `\section{Experiment}`, splitting the core empirical narrative into separate top-level `Protocol` and `Results` sections without explicit user/venue need, missing the ordered paragraphs `Implementation Details`, `Baselines`, `Datasets`, `Metrics`, or missing the ordered subsections `Quantitative Results`, `Qualitative Results`, `Ablation Study`, `Visualization`, and `Further Analysis`;
- `Further Analysis` defects: the section is mostly application prose, limitation prose, deployment examples, generic qualitative examples, or table-only diagnostics instead of mechanism-validity analysis; it lacks at least one traceable non-table mechanism visualization when the paper's claim depends on a mechanism; or it duplicates a later `Applications and Limitations` section. Diagnostic tables, scalar summaries, and prose may support but cannot satisfy this requirement by themselves;
- intuition-figure defects: a non-obvious method paper lacks an Introduction-level "why it works" mechanism figure, or the intro figure is merely decorative/pipeline-like and does not explain the core intuition;
- method-figure defects: a method overview rendered as TikZ, Mermaid, FigureSpec, deterministic SVG, or LaTeX input diagram instead of an imagegen-rendered raster asset included with `\includegraphics`;
- baseline-table defects: main quantitative evidence compares only against unadapted/internal routes when runnable public-method evidence exists, or omits an important public method without a paper-facing reason;
- existing-method framing defects: a section/table titled `Comparison with Existing Methods`, `Comparison to Existing Methods`, `Comparison with Prior Methods`, or equivalent contains only matched unadapted/internal-control/route rows and no existing/prior/public method row or diagnostic existing-method panel;
- mechanism/qualitative/diagnostic figures imported from research artifacts that are traceable but not reader-facing: visually confusing, weakly informative, redundant, hard to interpret without pipeline context, or aesthetically unlike a submission figure;
- missing paper-critical content that venue/layout gates missed: absent contribution statement, missing limitations for known blockers, missing explanation of a major negative result, or hidden evidence that changes the story.

Treat these as warnings, not automatic failures, unless severe:

- concise limitations that clearly state scope;
- reproducibility notes that do not expose local private paths or internal process;
- appendix pointers for omitted details;
- cautious negative-result wording supported by evidence.

## Owner Mapping

Use this mapping when producing refinement targets:

| Content Problem | earliest_refine_skill |
|---|---|
| Wrong story, title, abstract, limitations, discussion, or internal process prose in body | `paper-writing-draft` |
| Formal method claim lacks notation, assumptions, or derivation setup | `paper-writing-formula-derivation` |
| Formal statement lacks an appendix proof or proof pointer | `paper-writing-proof-writer` |
| Proof is unchecked, invalid, or overclaims beyond assumptions | `paper-writing-proof-checker` |
| Inappropriate table content, audit tables in paper, overloaded result tables, missing comparable baseline rows | `paper-writing-table` |
| Existing-method comparison section/table lacks existing-method rows or diagnostic existing-method panel | `paper-writing-table` |
| Inappropriate non-table figure content or overloaded result visuals | `paper-writing-figure` |
| Traceable but low-value or confusing research-generated mechanism/qualitative figures | `paper-writing-figure` |
| Missing or weak non-table mechanism visualization in `Further Analysis` | `paper-writing-figure` |
| `Further Analysis` duplicates application/limitation content instead of mechanism analysis | `paper-writing-draft` |
| Missing or decorative Introduction-level mechanism intuition figure | `paper-writing-intuition-figure` |
| Missing method/pipeline figure for a method paper | `paper-writing-method-figure` |
| Layout/placement/space issue rather than content issue | `paper-writing-layout` |
| Numeric claim mismatch, unsupported comparison, overclaiming tied to evidence | `paper-writing-claim-audit` |
| Bad citation context or attribution | `paper-writing-citation-audit` |
| Declared-format/style contradiction after content is otherwise clean | `paper-writing-venue-calibration` |
| Need targeted prose polish after passable structure | `paper-writing-improvement-loop` |
| Missing story/figure plan or claim-evidence map | `paper-writing-plan` |

If multiple issues fail, choose the earliest owner that must change its handoff. Do not recommend downstream polish until upstream content residue is removed.

## Workflow

1. Resolve paths and read the latest PDF/source plus prior writing reports.
2. Confirm venue calibration was run. If it is missing, fail with `earliest_refine_skill: paper-writing-venue-calibration`.
3. Extract paper text with available tools (`pdftotext` when present) and scan source/tables for banned control-plane patterns.
4. Read tables and captions separately; tables often leak internal audit content even when prose is acceptable.
5. Review title, abstract, introduction, contributions, results, qualitative evidence, limitations, ethics, conclusion, and captions for reader-facing appropriateness.
6. Compare content against claim/citation reports to ensure repairs did not hide required scope constraints.
7. Set:
   - `Gate Status: pass | fail`
   - `Content Review Verdict: pass | fail`
   - `Overall Assessment: ready | needs_revision | blocked`
8. When failing, produce concrete findings, owner mapping, `earliest_refine_skill`, `continue_from`, and rerun requirements.

## Gate

Pass only if the paper contains no internal pipeline/audit/report residue, no inappropriate main-paper tables/figures, no local/debug artifacts, no missing required theory/story packaging, no missing required `Further Analysis` non-table mechanism visualization, and no content/story defects that a reviewer would reasonably object to before assessing the science.

Fail if any such issue remains, even when compile, layout, claim audit, citation audit, and venue calibration passed.

## Output File Template

```markdown
# Paper Writing Content Review Report

## Gate Status
pass | fail

## Content Review Verdict
pass | fail

## Overall Assessment
ready | needs_revision | blocked

## Inputs Read
| Source | Path/Section | Purpose |
|---|---|---|

## Content Hygiene Scan
| Pattern/Area | Result | Evidence | Required Action |
|---|---|---|---|

## Blocking Findings
| Severity | Finding | Evidence | Required Fix | earliest_refine_skill |
|---|---|---|---|---|

## Major Warnings
- ...

## Paper-Content Review
| Section/Artifact | Status | Reviewer Rationale | Required Fix |
|---|---|---|---|

## Refinement Targets
| Priority | Weakness | Owner Skill | Severity | Refine Request | Downstream Rerun From |
|---:|---|---|---|---|---|

## Handoff
- earliest_refine_skill:
- continue_from:
- next_required_gate: paper-writing-content-review
- stale_downstream_gates:
- unresolved_blockers:

## Why Fail
[Only when Gate Status is fail]
```

## Reply Template

```markdown
# Paper Writing Content Review Update Summary

- output_file: [path]
- paper_workspace: [path]
- gate_status: pass | fail
- content_review_verdict: pass | fail
- overall_assessment: ready | needs_revision | blocked
- earliest_refine_skill: [when fail]
- major_findings: [brief list]
- blocking_questions: [only if fail because required files are unavailable]
```
