---
name: paper-writing-intuition-figure
description: Generate Introduction-level mechanism intuition figures that explain why a proposed paper method should work. Use when a paper needs a compact "why it works" concept figure, core hypothesis illustration, mechanism contrast, failure-to-fix visual, or problem-mechanism intuition figure before the full Method-section pipeline.
---

# Paper Writing Intuition Figure

## Goal

Create a compact Introduction-level concept figure that explains the core mechanism or intuition behind a proposed method.

This skill is for the "why it works" figure, not the full method pipeline. Use `paper-writing-method-figure` for Method-section architecture/pipeline overviews and `paper-writing-figure` for result plots.

## Inputs

```yaml
project_path: Optional project directory
paper_dir: Optional LaTeX paper directory
paper_workspace_path: Optional root for paper-writing outputs; default `<project_path>/paper-writing-artifacts`
skill_workspace_path: Optional workspace; default `<paper_workspace_path>/paper-writing-intuition-figure/`
stage_output_path: Optional report path; default `<skill_workspace_path>/paper-writing-intuition-figure.md`
tex_entry: Optional LaTeX entry file; default `<paper_dir>/main.tex`
paper_text_path: Optional Markdown or LaTeX draft path
research_context_path: Optional read-only Research Context path
parameters:
  figure_id: Optional id, default `intuition_mechanism`
  aspect_ratio: Optional, default `16:9` or `4:3` for a small intro figure
  render_image: Optional bool; default true
  style_label: Optional venue/style label
```

## Procedure

1. Resolve paths and create `skill_workspace_path`.
2. Read the abstract, introduction, method overview, claim-evidence matrix, and relevant formula/derivation handoff if present.
3. Extract the one mechanism that explains why the method should help. If there are multiple ideas, choose the one that supports the paper's central claim.
4. Decide the visual form:
   - `problem_to_mechanism`: baseline failure on the left, proposed mechanism on the right;
   - `score_geometry`: show desired/undesired samples separated by a margin, constraint, or preference signal;
   - `representation_residual`: show a residual direction, adapter branch, or latent-space effect;
   - `signal_filter`: show how noisy candidates become useful training signal under constraints.
5. Write a self-contained imagegen prompt with:
   - the paper method name;
   - the core failure mode;
   - the proposed mechanism;
   - the expected effect;
   - short labels only;
   - clean academic visual style;
   - banned audit/control-plane words.
6. Use the `imagegen` skill/built-in image generation to render the final bitmap asset unless rendering is explicitly blocked.
7. Write a report with prompt path, generated image path, recommended Introduction insertion point, and caption.

## Figure Role

- The figure belongs in the Introduction, typically after the problem/gap paragraph and before or near the contribution paragraph.
- It should make the reader understand the core idea before seeing the full algorithm.
- It should not duplicate the full Method-section pipeline.
- It should not report results, tables, score bars, or dataset statistics.
- It should be small enough to fit as a one-column or compact two-column figure.

## Design Rules

- Mechanism first: show why the proposed signal, constraint, representation, or training objective changes behavior.
- Use a clean CV-paper mechanism style inspired by strong Kaiming He-style figures: sparse white background, thin black/gray strokes, restrained color accents, large readable modules, and a single obvious core idea.
- Prefer a two-panel or three-panel visual:
  - baseline ambiguity or failure;
  - proposed mechanism;
  - intended effect.
- Use short labels such as `ambiguous action`, `target action`, `wrong action`, `margin`, `identity constraint`, `text constraint`, `adapter residual`, `separated actions`, or `cleaner training signal`.
- If using math inside the bitmap, keep it minimal: examples include `m = s_t - s_w`, `I(x) >= tau_i`, or `Delta theta`.
- Show constraints visually with dashed lines, braces, simple thresholds, or filtered samples. Show trainable/frozen parts only if needed for the intuition.
- Avoid long prose, tiny text, decorative backgrounds, photorealistic scenes, stock-like assets, glossy 3D, and dense multi-stage pipelines.
- Avoid audit/control-plane words anywhere in the image: `support checks`, `sanity check`, `pass`, `fail`, `status`, `checklist`, `gate`, `audit`.
- The caption should state the intuition in one sentence and point readers to the Method section for the full pipeline.

## Boundary With Related Skills

- Use this skill for Introduction-level intuition/concept figures.
- Use `paper-writing-method-figure` for Method-section pipeline, architecture, or training/evaluation overview figures.
- Use `paper-writing-figure` for plots, qualitative grids, mechanism visualizations derived from result artifacts, and non-table result figures.
- Use `paper-writing-table` for main comparison, ablation, robustness, and efficiency tables.

## Writes

- Write only this skill's report, prompt artifacts, figure manifest, and requested figure assets under `skill_workspace_path`, `paper_dir`, `figure_dir`, or `output_dir`.
- Do not edit shared research context.
- Do not overwrite an existing intuition figure unless the user explicitly requests replacement; create versioned filenames when needed.

## Gate

Pass only if the skill writes a report, a self-contained intuition-figure prompt, and an imagegen-rendered bitmap asset, or clearly records why rendering was blocked. Fail if the output is merely a pipeline figure, a result plot, an audit diagram, or a generic decorative illustration that does not explain why the method should work.

## Output File Template

```markdown
# Paper Writing Intuition Figure Output

## Gate Status
pass | fail

## Inputs Read
| Source | Path/Section | Purpose |
|---|---|---|

## Core Intuition
| Item | Content |
|---|---|
| method_name | ... |
| baseline_failure | ... |
| proposed_mechanism | ... |
| expected_effect | ... |

## Deliverables
- prompt_markdown:
- generated_image:
- figure_manifest:

## FIGURE_PROMPT Block
```text
...
```

## Quality Checks
| Check | Result | Evidence |
|---|---|---|
| explains why method works | pass/fail | ... |
| not a full pipeline duplicate | pass/fail | ... |
| prompt self-contained | pass/fail | ... |
| labels short and paper-facing | pass/fail | ... |
| image rendered | pass/fail/blocked | ... |

## Handoff
- next_skill:
- latex_insertion_point:
- caption:
- unresolved_blockers:

## Why Fail
[Only when gate fails]
```

## Reply Template

```markdown
# Paper Writing Intuition Figure Update Summary

- output_file: [path]
- paper_workspace: [path]
- gate_status: pass | fail
- generated_image: [path or none]
- next_skill: [recommended next paper-writing-* skill]
- blocking_questions: [only if fail]
```
