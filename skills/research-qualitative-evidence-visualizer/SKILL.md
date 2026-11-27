---
name: research-qualitative-evidence-visualizer
description: "Generate mechanism-level qualitative visual evidence after claim verification by selecting traceable examples, rendering method-effect visualizations, saving figures/manifests, and updating research Evidence/Artifact Index before final conclusion or paper writing."
---

# Qualitative Evidence Visualizer

## Goal

Produce visual evidence that shows whether and why the proposed method works, not just whether aggregate metrics improved.

Run this stage after `research-claim-verifier` and before `research-conclusion-synthesizer`. It is a non-core research artifact stage: it does not own a main Research Context core section, but it writes an `Artifact Index` entry and appends research-level qualitative evidence.

## Reads & Writes

- Reads: Hypothesis, Experiment Plan, Claim Verification, Artifact Index, Evidence, Open Questions
- Writes: Artifact Index, Evidence, Open Questions, Stage Log, qualitative figures, scripts/configs/manifests under this skill workspace
- Never writes: Direction, Problem, Topic, Benchmark, Method Candidates, Hypothesis, Experiment Plan, Claim Verification, Final Conclusion

## Functions

- Resolve verified result artifacts from `research-claim-verifier`, parameters, or the shared Artifact Index.
- Select traceable qualitative examples that test the claimed mechanism.
- Render publication-ready qualitative figures, plus machine-readable manifests linking each panel to sample id, dataset, method, prediction, ground truth, keep ratio/budget, and source artifact.
- Include success, failure, and boundary cases when available. Do not cherry-pick only positive examples.
- Save all generated images and manifests under `skill_workspace_path`, and record paper-ready assets for downstream paper-writing skills.

## Parameters

```yaml
research_context_path: Path to shared Research Context markdown file
refine_mode: true | false, default false
reason: Required only when refine_mode is true
parameters: Free-form optional parameters. Infer useful fields such as result_artifacts, prediction_paths, image_root, visualization_artifacts, proposed_method, baseline_methods, keep_ratios, score_artifacts, token_maps, attention_maps, max_examples, min_success_cases, min_failure_cases, min_boundary_cases, output_dir, skill_workspace_path, and stage_output_path.
```

## Context Rules

Use `research_context_path` as the shared pipeline state. This stage owns no core section. It may only create or replace its own `Artifact Index` entry and append to shared `Evidence`, `Open Questions`, and `Stage Log` when appropriate.

Skill workspace path rule: use `skill_workspace_path` if provided; else use `<directory-of-research_context_path>/skill-workspaces/research-qualitative-evidence-visualizer/`. Create it if needed.

Output file path rule: use `stage_output_path` if provided; else write `<skill_workspace_path>/research-qualitative-evidence-visualizer.md`. Keep auxiliary artifacts, generated figures, manifests, and scratch files inside `skill_workspace_path` unless explicit output paths are supplied.

Artifact Index entry shape:

```markdown
- research-qualitative-evidence-visualizer:
  - output_file: <absolute path>
  - workspace: <absolute path>
  - gate: pass | fail
  - key_handoff: <2-4 compact bullets about qualitative mechanism evidence>
  - read_for: qualitative examples, generated figures, figure manifests, paper-ready visual evidence
  - auxiliary_files: <manifest/figures/scripts or TBD>
```

## Visualization Selection

Choose cases that directly probe the method's mechanism:

- `success`: proposed method correct or better while a strong baseline fails or is less faithful to the evidence.
- `failure`: proposed method fails, loses to a baseline, selects wrong evidence, or contradicts the claimed mechanism.
- `boundary`: small-margin, ambiguous, hard, or mixed cases that reveal where the method is fragile.
- `control`: optional no-pruning or oracle/reference visualization when available.

Minimum default set:

- At least 2 success cases when available.
- At least 1 failure or boundary case when available.
- At least 1 comparison against a primary baseline when paired predictions are available.

If only aggregate metrics exist and no sample-level predictions, images, token maps, score maps, or comparable intermediate artifacts are available, fail with a concrete request to rerun `research-claim-verifier` with qualitative artifact logging enabled.

## Visualization Types

Adapt to the method and available artifacts:

- Visual-token pruning: image grid with kept/dropped token overlays, token-score heatmaps, proposed-vs-baseline retained-token comparison, small-object/OCR/counting examples, and component-score maps.
- Detection/segmentation: predicted masks/boxes overlaid on images, error maps, before/after comparisons.
- Retrieval/ranking: query, top retrieved items, positive/negative examples, score bars.
- NLP/LLM: input/output cards, attention/rationale highlights, counterexample panels.
- Systems/efficiency: timeline traces or memory/latency breakdowns only when they explain mechanism, not merely aggregate performance.

Prefer deterministic local plotting from saved artifacts. Use image generation only for explanatory illustrations, never to fabricate experimental evidence.

## Default Helper

When useful, run the shared helper:

```bash
/root/autodl-tmp/research-workspace/tools/generate_qualitative_evidence_visuals.py \
  --result-artifacts <path-or-dir> \
  --output-dir <skill_workspace_path>/figures \
  --proposed-method <method_name> \
  --baseline-methods <comma-separated-baselines> \
  --max-examples 6
```

The helper creates a generic qualitative grid and manifest from CSV/JSON/JSONL prediction artifacts. For method-specific assets such as token score maps or overlays, write or adapt a project-local visualization script under `skill_workspace_path` and record it in the report.

## Gate

Pass only if all are true:

- Sample-level or mechanism-level artifacts are traceable to verified experiments.
- The generated figures are saved as paper-ready image files, with a manifest linking panels to source examples.
- The selection includes success plus failure/boundary cases when available, or explicitly documents why one category is unavailable.
- The visualization supports, weakens, or scopes a concrete mechanism claim without fabricating evidence.

Fail if only aggregate metrics are available, if figures cannot be traced back to examples/artifacts, if the visualization cherry-picks only positive cases despite available failures, or if required image/token/score artifacts were not logged.

## Output File Template

```markdown
# Qualitative Evidence Visualization Report

## Gate Status
pass | fail

## Inputs Read
| Source | Path/Section | Purpose |
|---|---|---|
| research_context | ... | ... |
| claim_verification | ... | result source |
| result_artifact | ... | sample-level predictions/intermediates |

## Qualitative Claim Under Test
[mechanism claim being visually probed]

## Selected Examples
| Case Type | Sample ID | Dataset | Question/Input | Method | Baseline | Outcome | Source Artifact |
|---|---|---|---|---|---|---|---|
| success/failure/boundary | ... | ... | ... | ... | ... | ... | ... |

## Generated Figures
| Figure | Type | Cases | Paper Use | Path |
|---|---|---|---|---|
| ... | overlay/heatmap/comparison/grid | ... | Method/Results/Analysis | ... |

## Manifest
- manifest_path:
- figure_dir:
- generation_script:

## Mechanism Evidence
[What the visual evidence shows, including negative or mixed evidence.]

## Paper Handoff
- recommended_figures:
- recommended_caption:
- caveats_to_state:

## Gate Evidence
| Check | Result | Evidence |
|---|---|---|
| traceable examples | pass/fail | ... |
| success/failure/boundary balance | pass/fail | ... |
| paper-ready figures saved | pass/fail | ... |
| no cherry-picking | pass/fail | ... |

## Why Fail
[Only when gate fails]
```

## Reply Template

```markdown
# Qualitative Evidence Visualizer Update Summary

- context_file: [path]
- output_file: [independent output file path]
- artifact_index_entry: research-qualitative-evidence-visualizer
- gate_status: pass | fail
- generated_figures: [paths]
- manifest: [path]
- updated_sections: [Artifact Index, Evidence/Open Questions/Stage Log if changed]
- blocking_questions: [only if gate fails]
```
