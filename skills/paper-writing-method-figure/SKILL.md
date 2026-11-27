---
name: paper-writing-method-figure
description: Generate method, architecture, and pipeline figure prompts from a paper draft, then use Codex image generation to create publication-style method figures. Use when a paper lacks a method figure, architecture diagram, framework overview, pipeline illustration, FIGURE_PROMPT block, or when the user asks to draw a method figure from paper content instead of deterministic FigureSpec/SVG.
---

# Paper Writing Method Figure

## Goal

Create non-data method figures for academic papers using the Claw-style flow:

1. read the paper draft and paper-writing context,
2. extract the method/approach content,
3. generate a structured `FIGURE_PROMPT` block and image-generation prompt,
4. use the `imagegen` skill/Codex image generation to render the final method figure,
5. write a handoff report and figure manifest.

This skill is for Method-section method/pipeline figures, not data plots or Introduction-only intuition figures. Use `paper-writing-intuition-figure` for compact "why it works" figures in the Introduction, and use `paper-writing-figure` for result charts and tables.

## Inputs

```yaml
project_path: Optional project directory
paper_dir: Optional LaTeX paper directory
paper_workspace_path: Optional root for paper-writing outputs; default `<project_path>/paper-writing-artifacts`
skill_workspace_path: Optional workspace; default `<paper_workspace_path>/paper-writing-method-figure/`
stage_output_path: Optional report path; default `<skill_workspace_path>/paper-writing-method-figure.md`
tex_entry: Optional LaTeX entry file; default `<paper_dir>/main.tex`
paper_text_path: Optional Markdown or LaTeX draft path
research_context_path: Optional read-only Research Context path
parameters:
  style_label: Optional style or publication target label
  figure_id: Optional id, default `method_overview`
  figure_type: `architecture_diagram | pipeline_overview | concept_illustration | comparison_illustration | attention_visualization`
  aspect_ratio: Optional, default `16:9`
  render_image: Optional bool; method figures should render through image generation unless explicitly blocked
```

## Procedure

1. Resolve paths and create `skill_workspace_path`.
2. Read the paper draft/source. Prefer `paper_text_path`; otherwise read `tex_entry`.
3. Extract title, abstract if available, and the Method/Approach section. If no method section exists, use abstract plus the first paper pages and record the limitation.
4. Use `/root/autodl-tmp/research-workspace/tools/generate_method_figure_prompt.py` to create:
   - `method_figure_prompt.md`
   - `method_figure_prompt.json`
   - a structured `FIGURE_PROMPT` block compatible with Claw-style paper drafting.
5. Inspect the generated prompt before rendering. It must be self-contained, >= 50 words, and specify:
   - figure type and section,
   - spatial layout,
   - component labels,
   - arrows/data flow,
   - mechanism insets or equations,
   - color palette,
   - academic/vector style,
   - text legibility at paper column width.
6. Render the final Method-section method figure with the `imagegen` skill/built-in image generation. Treat the result as a project-bound paper asset when possible.
7. Write the stage report with prompt path, manifest path, generated image status, and the recommended LaTeX insertion point.

## Tool Location

The prompt-generation helper is shared repository tooling, not skill-local code:

```bash
/root/autodl-tmp/research-workspace/tools/generate_method_figure_prompt.py \
  --tex-entry <paper_dir>/main.tex \
  --output-dir <paper_workspace_path>/paper-writing-method-figure \
  --venue <style_label> \
  --figure-id method_overview \
  --figure-type pipeline_overview
```

If this absolute path is unavailable in another installation, resolve the repository root first and then use `tools/generate_method_figure_prompt.py`.

## Figure Selection Rules

- Every method paper should have at least one Method-section architecture, framework, or pipeline overview figure unless the paper plan explicitly justifies omission.
- Do not use this skill for an Introduction-level intuition figure whose purpose is to explain why the method should work. Route that to `paper-writing-intuition-figure`.
- The final Method-section figure must be an imagegen-rendered raster asset inserted with `\includegraphics`; do not satisfy a method-figure requirement with TikZ, Mermaid, FigureSpec, deterministic SVG, or a LaTeX `\input{...}` diagram.
- Deterministic diagrams may be used only as temporary planning aids or for non-method artifacts when another skill explicitly owns them; they must not be the final method overview figure for a paper.
- Prefer:
  - `pipeline_overview` for multi-stage methods,
  - `architecture_diagram` for model/system modules,
  - `comparison_illustration` for proposed-vs-baseline mechanism contrast,
  - `attention_visualization` only when attention/evidence maps are central.
- Do not duplicate result figures. A method figure should explain how the method works, not report metrics.
- Keep in-image labels short. Use captions/prose for details that are likely to become illegible.
- When the user asks for an image-generated method figure, do not satisfy it with a plain deterministic flowchart. Use image generation for a conceptual publication-style illustration, then add precise labels/captions outside the bitmap when needed.
- Avoid audit/control-plane wording in the bitmap, including `Support checks`, `support-check`, `sanity check`, `pass`, `fail`, `status`, `gate`, and `checklist`.
- Avoid dense text inside the generated image. Prefer short module labels, icons, arrows, visual metaphors, and whitespace; put equations and detailed terminology in LaTeX overlays, captions, or nearby prose.
- The method figure should communicate the theory-to-implementation loop: objective/constraint idea, mechanism module, and evaluated output behavior. It should not merely list execution steps.

## Mechanism-First Method Figure Rules

- The final method figure must explain the method mechanism, not only show an execution pipeline. A pipeline-only figure with boxes such as input -> candidates -> model -> output is incomplete.
- Use a clean CV-paper mechanism style inspired by strong Kaiming He-style figures: sparse white background, thin black/gray strokes, restrained color accents, large readable modules, clear information flow, and one visually obvious core idea. Do not imitate ornamental art styles; focus on clarity and mechanism.
- Use a two-level composition when the method has both workflow and algorithmic novelty:
  - top or central path: the end-to-end data flow;
  - small mechanism insets: the key operation, objective, contrast, residual path, or selection rule that makes the method different.
- The prompt must force these reader questions to be answered visually:
  - What enters the method?
  - Which operation is new?
  - What signal/objective selects or changes data?
  - What module is trained or adapted?
  - What is frozen or preserved?
  - What evidence/output is evaluated?
- For margin/preference/customization methods, the figure must show the target-vs-negative score contrast, the retention constraints, and the adapter/residual mechanism. Do not hide these in the caption only.
- Avoid generic stock-like thumbnails, decorative screenshots, glossy illustrations, complex backgrounds, and long text paragraphs. Use schematic object tiles only when they clarify data flow.
- Use short, stable labels. Prefer labels like `Target score`, `Wrong-action score`, `Margin`, `Identity/Text filter`, `Mined positives`, `LoRA residual`, `Frozen backbone`, `Held-out eval`, and `Output evidence` over prose sentences.
- If equations are used inside the image, keep them symbolic and short, such as `m = s_t - s_w` or `Delta theta`; put full formulas in LaTeX text outside the bitmap.
- The generated prompt must explicitly forbid audit/control-plane language and must ask for publication-style diagram clarity at two-column paper width.

## Prompt Style

Adapted from the Claw `FigureDecisionAgent`, `FIGURE_PROMPT`, and `NanoBananaAgent` logic:

- clean professional academic style for a research paper,
- white or very light background,
- labeled boxes/modules and directional arrows,
- high information density without clutter,
- muted blues/grays plus one warm accent for the novel component,
- vector-like flat design with subtle shadows,
- no photorealism, no decorative 3D, no stock-photo scene,
- text must be legible at column width.

## Writes

- Write only this skill's report, prompt artifacts, figure manifest, and requested paper/figure artifacts.
- Do not edit shared research context.
- Do not overwrite an existing method figure unless the user explicitly requests replacement; create versioned filenames when needed.

## Output File Template

```markdown
# Paper Writing Method Figure Output

## Gate Status
pass | fail

## Inputs Read
| Source | Path/Section | Purpose |
|---|---|---|
| paper_source | ... | method extraction |

## Deliverables
- prompt_markdown:
- prompt_json:
- generated_image:
- figure_manifest:

## FIGURE_PROMPT Block
```text
...
```

## Quality Checks
| Check | Result | Evidence |
|---|---|---|
| method content extracted | pass/fail | ... |
| prompt self-contained | pass/fail | ... |
| component labels short | pass/fail | ... |
| image rendered if requested | pass/fail/blocked | ... |

## Handoff
- next_skill:
- latex_insertion_point:
- caption:
- unresolved_blockers:

## Why Fail
[Only when gate fails]
```

## Gate

Pass only if the skill writes a report, a self-contained method-figure prompt, and an imagegen-rendered raster method figure asset, or clearly records why image generation was blocked. A deterministic diagram-only output is a failure for Method-section overview figures.
