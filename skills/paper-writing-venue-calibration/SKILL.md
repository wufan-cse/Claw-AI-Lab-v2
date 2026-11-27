---
name: paper-writing-venue-calibration
description: "Calibrate a compiled paper against target-venue accepted-paper, author-guideline, style, layout, and writing-quality standards; fail with controller-ready paper-writing refinement targets when the PDF is submission-unready."
---

# Paper Writing Venue Calibration

## Goal

Judge whether the current compiled paper looks, reads, and substantiates its claims like a plausible submission to the target venue. This is a final paper-readiness gate, not a normal proofread. It compares the draft against venue author guidelines, official templates, and recent accepted papers in the same community, then returns concrete `paper-writing-*` refinement targets when the paper is too short, incomplete, poorly structured, visually weak, layout-broken, or not venue-aligned.

For a CCF-A or top-tier venue request, calibrate against full-paper expectations unless the user explicitly requests a short paper, demo, survey, extended abstract, or another non-full-paper format.

## Reads & Writes

- Reads: compiled PDF, LaTeX source, build logs, bibliography, paper-writing plan, figures/tables, draft/compile/review/improvement/claim-audit/citation-audit reports, optional research context and upstream research outputs.
- Writes: only this skill's report and optional scratch artifacts under `skill_workspace_path`.
- Does not edit the paper, figures, bibliography, research context, or prior paper-writing reports. The controller or loop uses this report to route refinement.

## Inputs

```yaml
research_context_path: Optional read-only Research Context path
project_path: Optional concrete project directory
paper_workspace_path: Optional root for paper-writing outputs; default `<project_path>/paper-writing-artifacts`
skill_workspace_path: Optional workspace for this skill; default `<paper_workspace_path>/paper-writing-venue-calibration/`
stage_output_path: Optional report path; default `<skill_workspace_path>/paper-writing-venue-calibration.md`
previous_outputs: Optional list of prior `paper-writing-*` output files to read
parameters: Free-form options such as paper_dir, tex_entry, pdf_path, bibliography_path, venue, template_name, paper_type, target_pages, min_main_pages, max_main_pages, target_years, min_comparable_papers, style_ref, reviewer_profile, and strictness
```

Path rules:

- `paper_dir` defaults to `<project_path>/paper`.
- `pdf_path` defaults to the compiled PDF named in `paper-writing-compile`, then `<paper_dir>/main.pdf`.
- `tex_entry` defaults to `<paper_dir>/main.tex`.
- `skill_workspace_path` defaults to `<paper_workspace_path>/paper-writing-venue-calibration/`.
- `stage_output_path` defaults to `<skill_workspace_path>/paper-writing-venue-calibration.md`.

## Context Rules

- Treat the shared Research Context and all upstream research artifacts as read-only.
- Treat prior `paper-writing-*` outputs as read-only evidence.
- Do not use a missing or weak paper plan as an excuse to pass. If the plan lacks venue, page budget, story spine, section plan, or claim-evidence map, fail and route to `paper-writing-plan`.
- Do not pass a PDF only because it compiles. The paper must be venue-shaped, readable, complete, and visually submission-ready.

## Calibration Rules

- Prefer official venue author guidelines, style files, proceedings pages, OpenReview/ACM/USENIX/CVF/IEEE/Springer pages, or accepted-paper PDFs. arXiv alone is not enough to establish venue style unless paired with accepted venue metadata.
- Gather calibration evidence by default for every run. The skill must search for or otherwise retrieve target-venue guidelines and recent accepted-paper evidence before judging the current PDF.
- Use recent accepted papers by default. If the user supplies `style_ref`, use it only as an additional local comparator and still record whether it is accepted-paper evidence.
- When `template_name` is `percenaai_cvpr2026`, treat `paper-writing-draft/templates/percenaai_cvpr2026/` as the local CVPR/ICCV/3DV-style template implementation, but still calibrate against official author guidelines and recent accepted papers.
- The comparator set should match both venue and paper type. For example, a CCF-A empirical method paper should compare to recent accepted papers from the same venue and subfield, not generic position papers or survey papers.
- Extract venue-writing expectations before judging the current PDF. Do not start from the desired verdict.
- If accepted-paper/guideline evidence is unavailable after attempted retrieval, set `Calibration Evidence Status: partial` or `unavailable` and normally fail. Do not replace venue calibration with a local-only style check.
- A short or sparse paper cannot pass by narrowing its claim after the fact. Route to plan/draft/evidence repair unless a short-paper format was explicit.
- Do not pass a paper by counting reference or appendix pages toward a main-text page budget when the plan or venue excludes them. Calibrate against main pages before references, and fail if main text is below `min_main_pages`.
- If the user or plan declares a main-conference/full-paper target, do not pass the paper under a workshop, technical-report, arXiv-only, short-paper, or scoped-report standard. Fail with `earliest_refine_skill: paper-writing-plan` for scope mismatch or with research evidence dependencies when the current evidence cannot support a full-paper bar.

## Workflow

1. Resolve `paper_dir`, `tex_entry`, `pdf_path`, `paper_workspace_path`, `skill_workspace_path`, and `stage_output_path`.
2. Read the compiled PDF, LaTeX source, build log, bibliography, and prior paper-writing reports.
3. Determine venue, selected template, paper type, page budget, and target audience from inputs, paper plan, source comments, venue style files, or research context.
4. Gather calibration evidence by default:
   - official author instructions and template constraints;
   - recent accepted-paper PDFs from the target venue and paper type;
   - local style references only as supplemental comparators;
   - field-specific expectations for section balance, experiment narrative, figure/table density, limitations/ethics, and appendix use.
5. Build a venue-style evidence matrix with paper title, venue/year, source, paper type, section structure, main-page count, figure/table count, result-story pattern, citation density, appendix/supplement use, and notable layout conventions.
6. Inspect the current paper:
   - page count and main-text length before references;
   - section completeness and ordering;
   - abstract/introduction/contribution clarity;
   - related-work synthesis;
   - method reproducibility detail;
   - paper-facing theory/proof packaging for full method papers with new objectives, margins, preference losses, regularizers, estimators, constraints, selectors, scoring rules, or mechanism rationales, including assumptions, notation, objective/loss or selection criterion, central insight, mechanism rationale, term roles, limits, and experiment closure;
   - experiment protocol, baselines, metrics, ablations, statistics, efficiency, limitations;
   - existing-method coverage, checking whether sections/tables titled as comparisons with existing/prior methods contain traceable existing/prior/public method rows or a diagnostic existing-method panel instead of only internal matched baselines;
   - `Further Analysis` content, checking that mechanism-dependent papers include at least one traceable non-table mechanism visualization rather than table-only diagnostics, scalar summaries, generic qualitative examples, or application/limitation prose that belongs in a separate scope section;
   - ablation table structure, including whether mechanism/module ablations separate controlled factor families into subtables, panels, grouped blocks, or separate tables;
   - figure/table readability, captions, cross-references, font sizing, float placement, and visual balance;
   - citation and bibliography health;
   - LaTeX layout health, including unresolved references, missing citations, overfull boxes, template mismatch, and obvious whitespace or float congestion.
7. Compare the paper to the calibrated venue bar and classify each gap as `none`, `minor`, `major`, or `fatal`.
8. Set:
   - `Calibration Evidence Status`: `complete | partial | unavailable`;
   - `Gate Status`: `pass | fail`;
   - `Venue Alignment Verdict`: `pass | fail`.
9. When failing, include `earliest_refine_skill`, `continue_from`, and controller-ready refinement targets.

## Refine Routing

Choose the earliest paper-writing owner that can fix the blocking issue:

| Failure Type | earliest_refine_skill |
|---|---|
| Missing venue, wrong paper type, no page budget, weak story spine, no claim-evidence map | `paper-writing-plan` |
| Missing or non-explanatory method/framework/pipeline figure | `paper-writing-method-figure` |
| Missing or weak paper-facing theory/story packaging for a full method paper with a new objective, margin, preference signal, regularizer, estimator, constraint, selector, scoring rule, or mechanism rationale | `paper-writing-formula-derivation` |
| Missing/unreadable result figures or tables, no ablation artifact, weak visual evidence structure | `paper-writing-figure` |
| Existing-method comparison section/table lacks existing/prior/public method rows or diagnostic existing-method panel | `paper-writing-table` |
| `Further Analysis` lacks a traceable non-table mechanism visualization for a mechanism-dependent claim | `paper-writing-figure` |
| `Further Analysis` is mostly applications/limitations or duplicates a later scope section | `paper-writing-draft` |
| Mechanism/module ablation table mixes multiple controlled factor families without subtables/panels or grouped labels | `paper-writing-table` |
| Too short, shallow sections, poor flow, weak related work, incomplete method/experiments/results/limitations | `paper-writing-draft` |
| Mostly acceptable but needs targeted prose polish, response to venue-specific reviewer concerns, or text-only restructuring | `paper-writing-improvement-loop` |
| PDF missing, compile failure, bad template, severe layout, float overflow, unresolved refs/citations, bad bibliography rendering | `paper-writing-compile` |
| Numeric claim mismatch or unsupported comparison language | `paper-writing-claim-audit` |
| Citation metadata, attribution, or citation-context problems | `paper-writing-citation-audit` |

If a paper-level failure exposes missing research evidence, record it as a `research_evidence_dependency` target instead of editing the shared context. The writing pipeline loop may stop with a concrete blocker or hand the target back to the research controller.

## Gate Semantics

`pass` means the compiled paper is plausibly submission-ready for the target venue style: it has the expected paper type and page budget, complete sections, venue-normal narrative depth, required theory/story packaging, required `Further Analysis` non-table mechanism visualization when mechanism-dependent, readable figures/tables, traceable claims, clean citation/layout state, and no fatal presentation gaps.

`fail` means the paper is still draft-only or submission-unready. Common fail reasons include short-paper shape for a long-paper request, missing sections, weak result narrative, ugly or unreadable layout, missing method figure, overloaded tables, unresolved references/citations, broad unsupported claims, or mismatch with venue author instructions.

Do not use `pass_with_minor_revisions` for this final gate. Minor issues may be listed under nonblocking suggestions, but `Gate Status` is either `pass` or `fail`.

## Output File Template

```markdown
# Paper Writing Venue Calibration Report

## Gate Status
pass | fail

## Calibration Evidence Status
complete | partial | unavailable

## Venue Alignment Verdict
pass | fail

## Calibration Scope
| Item | Value |
|---|---|
| venue | ... |
| template_name | ... |
| paper_type | long / short / demo / survey / system / theory / workshop / other |
| target_years | ... |
| target_pages | ... |
| min_comparable_papers | ... |
| verified_comparable_papers | ... |
| pdf_path | ... |
| tex_entry | ... |

## Comparable Venue Papers And Guidelines
| Source | Venue/Year | Verification | Why Comparable | Style/Quality Standard Extracted |
|---|---|---|---|---|
| ... | ... | ... | ... | ... |

## Venue Style Evidence Matrix
| Paper/Guideline | Main Pages | Section Shape | Figures/Tables | Result Story | Citations/Appendix | Layout Notes |
|---|---:|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... | ... |

## Current Paper Inspection
| Dimension | Current Evidence | Calibrated Standard | Gap Severity | Required Upgrade |
|---|---|---|---|---|
| page budget | ... | ... | none/minor/major/fatal | ... |
| section completeness | ... | ... | ... | ... |
| story and contribution | ... | ... | ... | ... |
| method detail | ... | ... | ... | ... |
| theory/story packaging | ... | ... | ... | ... |
| experiments and results | ... | ... | ... | ... |
| existing-method coverage | ... | ... | ... | ... |
| Further Analysis mechanism evidence | ... | ... | ... | ... |
| figures and tables | ... | ... | ... | ... |
| ablation table structure | ... | ... | ... | ... |
| citations and bibliography | ... | ... | ... | ... |
| layout and typography | ... | ... | ... | ... |

## Blocking Findings
| Severity | Finding | Evidence | Required Fix | earliest_refine_skill |
|---|---|---|---|---|
| ... | ... | ... | ... | ... |

## Paper-Writing Refinement Targets
| Priority | Action Type | Execution Owner | Concrete Work To Execute | Expected Artifacts | Acceptance Condition |
|---:|---|---|---|---|---|
| ... | plan_revision / figure_rebuild / draft_expansion / layout_repair / claim_fix / citation_fix / venue_polish / research_evidence_dependency | paper-writing-* or research-* | ... | ... | ... |

## Handoff
- earliest_refine_skill:
- continue_from:
- next_required_gate: paper-writing-venue-calibration
- claims_blocked_until_more_work:
- layout_blockers:
- research_evidence_dependencies:
- unresolved_blockers:

## Why Fail
[Only when Gate Status is fail]
```

## Reply Template

```markdown
# Paper Writing Venue Calibration Update Summary

- output_file: [independent output file path]
- paper_workspace: [path]
- gate_status: pass | fail
- venue: [venue]
- calibration_evidence_status: complete | partial | unavailable
- venue_alignment_verdict: pass | fail
- earliest_refine_skill: [when fail]
- major_gaps: [brief list]
- blocking_questions: [only if fail because required context is unavailable]
```
