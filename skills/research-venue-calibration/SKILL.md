---
name: research-venue-calibration
description: "Calibrate a research project against recent accepted CCF-A/top-tier venue papers, then judge whether the current project reaches strong A-class/top-tier contribution and evidence scale; fail projects that are only method-study or pilot-scale even when comparable-paper calibration is complete."
---

# Research Venue Calibration

## Goal

Build an evidence-backed acceptance-bar calibration for a target venue or CCF-A venue family. This skill reads the current research direction/topic and compares it with recent accepted papers in the same area. It produces a calibration report that defines what a plausible CCF-A/top-tier paper in this topic usually needs: novelty shape, experimental breadth, baseline strength, model/data scale, ablations, mechanism evidence, efficiency measurement, statistical reliability, and artifact quality.

This is not a normal literature survey and not a paper-writing related-work section. Its output is a reviewer calibration instrument: later `research-context-peer-reviewer` runs must use it to judge the project against real accepted-paper standards instead of relying only on internal intuition.

Gate semantics are project-readiness semantics, not search-completeness semantics. Finding enough comparable accepted papers is necessary but not sufficient for `pass`: the current project must itself plausibly meet at least weak-accept quality for the target CCF-A/top-tier venue, measured by novelty, benchmark breadth, official baselines, model/data scale, ablations, mechanism evidence, efficiency measurement, statistical reliability, and reproducibility. If the report successfully finds accepted-paper standards but the current project is below that bar, set `Gate Status: fail` with `A-Class Readiness Verdict: fail` and optimization targets.

## Reads & Writes

- Reads: `research_context_path`, especially Direction, Problem, Topic, Artifact Index, Evidence, upstream stage outputs, and `research-formulation-reframer` output when present.
- Writes: venue-calibration output file, optional own Artifact Index entry, optional Evidence/Open Questions/Stage Log entries.
- Does not own or rewrite any core research section.

## Inputs

```yaml
research_context_path: Path to the shared Research Context markdown file
target_venues: Optional list, e.g. CVPR, ICCV, ECCV, NeurIPS, ICLR, ICML, ACL, SIGMOD, VLDB, OSDI, SOSP, NSDI
target_years: Optional year range, default recent 3 years when current information is available
min_comparable_papers: Optional integer, default 8
calibration_search_mode: web | local | hybrid, default hybrid
refine_mode: true | false, default false
reason: Optional reason for targeted recalibration
parameters: Free-form optional parameters; infer topic keywords, venue family, paper type, domain, skill_workspace_path, stage_output_path, allow_network, and known related papers.
```

Skill workspace path rule: use `skill_workspace_path` if provided; else use `<directory-of-research_context_path>/skill-workspaces/research-venue-calibration/`.

Output file path rule: use `stage_output_path` if provided; else write `<skill_workspace_path>/research-venue-calibration.md`.

## Context Rules

Treat the shared Research Context as mostly read-only. This skill is a non-core support stage: it must not rewrite Direction, Problem, Topic, Benchmark, Method Candidates, Hypothesis, Experiment Plan, Claim Verification, Qualitative Evidence, or Final Conclusion.

Always create or replace only this Artifact Index entry, including when the gate is `fail`, so the controller and peer reviewer can see the readiness verdict and optimization targets:

```markdown
- research-venue-calibration:
  - output_file: <absolute path>
  - workspace: <absolute path>
  - gate: pass | fail
  - calibration_evidence_status: complete | partial | unavailable
  - a_class_readiness_verdict: pass | fail
  - key_handoff: <2-4 bullets summarizing calibrated acceptance bar and largest gaps>
  - read_for: CCF-A/top-tier peer-review calibration, benchmark/baseline/model-scale expectations, optimization targets
  - auxiliary_files: <search logs or paper matrix files, or TBD>
```

Append to Evidence only when the item is a research-level calibration finding, such as a verified accepted-paper standard or a venue-level requirement that changes what claims are plausible. Put search logs, raw source lists, and operational notes in the skill workspace or Stage Log instead.

In `refine_mode`, edit only this skill's output file and own Artifact Index entry; do not rewrite other stages or shared core sections.

## Calibration Rules

- Prefer accepted papers from official proceedings, OpenReview accepted pages, CVF pages, ACM/USENIX proceedings, DBLP venue pages, or venue paper lists. arXiv alone is not enough to prove acceptance unless paired with a venue source.
- Use recent papers by default. If the field is emerging and few accepted papers exist, include strong arXiv competitors separately but mark them as non-accepted comparators.
- The comparable set must be topic-relevant, not just venue-relevant. For example, an efficient MLLM pruning project should compare to efficient MLLM, token pruning, visual token selection, and closely related MLLM inference papers, not generic CVPR vision papers.
- Extract standards from the accepted-paper set before judging the current project. Do not start from a desired verdict.
- Record uncertainty and source gaps. If fewer than `min_comparable_papers` accepted papers can be verified, set `Calibration Evidence Status: partial` or `fail`; do not set `Gate Status: pass` unless the current project can still be judged against authoritative accepted-paper standards and meets the strong A-class/top-tier readiness bar.
- Keep the report actionable. Every gap should map to a research owner stage and an executable optimization target. Do not use claim narrowing or "method-study scope" to convert a below-bar project into a venue-calibration pass.

## Workflow

1. Read the research context and identify the target community, paper type, central claim, method family, datasets/tasks, and likely close competitors.
2. Resolve target venues and years:
   - Use explicit `target_venues`/`target_years` when provided.
   - If the user asks for CCF-A/CVPR-style work, default to the most relevant CCF-A/top-tier venues for the domain.
   - Use a recent 2-4 year window unless the user requests otherwise.
3. Search or inspect accepted papers:
   - Use official venue/proceedings sources when network is available.
   - Use local literature-search artifacts, prior stage outputs, or bundled paper lists when network is unavailable.
   - For each paper, record title, venue, year, source URL or local source, why it is comparable, and verification status.
4. Build an accepted-paper evidence matrix with these columns:
   - paper, venue/year, task/domain, method contribution, datasets, models/backbones/systems, baselines, ablations, statistics, efficiency/resource metrics, qualitative/mechanism evidence, artifact/code availability, claim strength.
5. Derive venue-calibrated expectations:
   - minimum acceptable evidence for a weak-accept method paper in this topic;
   - stronger evidence usually needed for accept/strong accept;
   - common fatal weaknesses reviewers punish in this subarea.
6. Compare the current project against the calibration:
   - novelty gap;
   - formulation/method-mechanism gap, including whether a seed method's stated mechanism and optimized proxy/interface are misaligned;
   - benchmark coverage gap;
   - official baseline gap;
   - model/backbone/system scale gap;
   - ablation/mechanism gap;
   - efficiency measurement gap;
   - qualitative visualization gap;
   - statistical reliability gap;
   - reproducibility/artifact gap;
   - claim-strength mismatch.
7. Produce optimization targets. Prefer concrete action types such as `formulation_reframing`, `benchmark_expansion`, `official_baseline_execution`, `model_scaling_validation`, `ablation_execution`, `mechanism_visualization`, `statistical_validation`, `efficiency_measurement`, `artifact_release`, `idea_refinement`, or `claim_narrowing`. Use `research-formulation-reframer` as the execution owner when the calibrated novelty/mechanism gap is specifically a seed-method formulation mismatch or minimal-reparameterization opportunity.
8. Set two statuses:
   - `Calibration Evidence Status`: `complete | partial | unavailable`, describing whether enough accepted-paper evidence was found to define the venue bar.
   - `Gate Status`: `pass | fail`, describing whether the current project reaches the calibrated strong A-class/top-tier contribution and evidence scale.
9. Gate rules:
   - `Gate Status: pass` only when accepted-paper calibration is usable and the current project plausibly reaches at least weak-accept quality for the target CCF-A/top-tier venue.
   - `Gate Status: fail` when the project is too incremental, too narrow, under-evaluated, missing official baselines, missing model-scale validation, missing mechanism evidence, missing efficiency evidence, or otherwise below comparable accepted-paper standards, even if calibration evidence is complete.
   - `Gate Status: fail` when calibration evidence itself is unavailable or too weak to judge readiness.
   - For early-stage projects, normally fail readiness unless existing artifacts or concrete completed evidence already meet the bar; return executable optimization targets rather than paper-writing permission.

## Gate Semantics

`pass` means the current project, not merely the calibration report, reaches the calibrated strong A-class/top-tier contribution and evidence scale. A pass requires usable accepted-paper calibration plus enough novelty, benchmark coverage, baselines, model/data scale, ablations/mechanism evidence, efficiency measurement, statistical reliability, and reproducibility to plausibly earn at least weak accept at the target venue.

`fail` means either accepted-paper calibration is unavailable or the current project is below the calibrated venue bar. A project with a plausible idea, honest scope, traceable local experiments, or an internally useful method-study must still fail if it lacks the contribution size or evidence scale expected by comparable accepted papers.

Do not use `partial` as a passing project-readiness gate. If partial calibration evidence is useful, record `Calibration Evidence Status: partial`, but keep `Gate Status: fail` unless the project can still be confidently judged and meets the venue bar.

## Output File Template

```markdown
# Venue Calibration Report

## Gate Status
pass | fail

## Calibration Evidence Status
complete | partial | unavailable

## A-Class Readiness Verdict
pass | fail

## Failure Summary
- [only when Gate Status is fail: concise reasons the current project misses the calibrated venue bar]

## Calibration Scope
| Item | Value |
|---|---|
| target_venues | ... |
| target_years | ... |
| paper_type | method / benchmark / system / theory / empirical study |
| topic_keywords | ... |
| min_comparable_papers | ... |
| verified_comparable_papers | ... |

## Comparable Accepted Papers
| Paper | Venue/Year | Verification Source | Why Comparable | Key Evidence Standard |
|---|---|---|---|---|
| ... | ... | ... | ... | ... |

## Accepted-Paper Evidence Matrix
| Paper | Datasets/Tasks | Models/Scale | Baselines | Ablations | Statistics | Efficiency | Mechanism/Qualitative | Artifact | Claim Strength |
|---|---|---|---|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... | ... | ... | ... | ... |

## Derived Acceptance Bar
| Dimension | Weak-Accept Minimum | Accept/Strong-Accept Pattern | Common Reject Trigger |
|---|---|---|---|
| Novelty | ... | ... | ... |
| Formulation/Mechanism | ... | ... | ... |
| Benchmark Coverage | ... | ... | ... |
| Baselines | ... | ... | ... |
| Model/Scale | ... | ... | ... |
| Ablations/Mechanism | ... | ... | ... |
| Statistics | ... | ... | ... |
| Efficiency | ... | ... | ... |
| Reproducibility | ... | ... | ... |

## Current Project Gap Analysis
| Dimension | Current Evidence | Calibrated Standard | Gap Severity | Required Upgrade |
|---|---|---|---|---|
| ... | ... | ... | none/minor/major/fatal | ... |

## Venue-Calibrated Optimization Targets
| Priority | Action Type | Execution Owner | Required Assets/Inputs | Concrete Work To Execute | Expected Artifacts | Acceptance Condition |
|---:|---|---|---|---|---|---|
| ... | ... | research-* stage | ... | ... | ... | ... |

## Reviewer Handoff
- calibrated_verdict_floor: pass/fail readiness under accepted-paper standards, not merely claim-scope wording
- claims_allowed_without_more_work:
- claims_blocked_until_more_work:
- must_cite_in_peer_review:

## Open Questions
- [question]
```

## Reply Template

```markdown
# Research Venue Calibration Update Summary

- context_file: [path]
- output_file: [independent output file path]
- gate_status: pass | fail
- target_venues: [...]
- comparable_papers: [count]
- major_gaps: [brief list]
- next_stage: research-formulation-reframer | research-benchmark-discoverer | research-context-peer-reviewer | ...
- blocking_questions: [only if fail]
```
