#!/usr/bin/env python3
"""Generate a Claw-style method figure prompt from a paper draft.

This script mirrors the usable parts of Claw's figure pipeline:
  - extract Method/Approach content,
  - choose a conceptual figure type,
  - emit a structured FIGURE_PROMPT block,
  - build a full prompt for an image-generation backend.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


ACADEMIC_STYLE_SUFFIX = (
    "The image should be in a clean, professional ACADEMIC style suitable "
    "for a top-tier AI/ML/CV research paper. Use a white or very light "
    "background. Use clear labels and annotations. Avoid excessive "
    "decoration. Use a consistent color palette. Text should be legible at "
    "paper column width. Style: technical illustration, vector-like, clean "
    "lines, flat design, subtle shadows, no photorealism."
)

FIGURE_TYPE_STYLE = {
    "architecture_diagram": (
        "Show model layers, method modules, connections, and data flow with "
        "labeled boxes and arrows. Use a consistent left-to-right layout. "
        "Group related components with soft background bands."
    ),
    "method_flowchart": (
        "Show step-by-step process flow with rounded rectangles for processes, "
        "diamonds for decisions, arrows with labels, and numbered sequential "
        "steps. Highlight the novel step with an accent color."
    ),
    "pipeline_overview": (
        "Show the full pipeline from input to output with distinct visual "
        "blocks per stage, example inputs/outputs, consistent arrows, and "
        "parallel branches when applicable."
    ),
    "concept_illustration": (
        "Illustrate the key concept or intuition using a simple clean diagram. "
        "Keep it understandable at a glance."
    ),
    "comparison_illustration": (
        "Show side-by-side comparison of approaches with consistent styling. "
        "Highlight key differences using color and visual cues."
    ),
    "attention_visualization": (
        "Show attention or evidence weights with heatmap-style coloring, "
        "input/output sequences, and a clear legend."
    ),
}


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def strip_latex(text: str) -> str:
    text = re.sub(r"%.*", "", text)
    text = re.sub(r"\\cite\{[^}]*\}", "", text)
    text = re.sub(r"\\ref\{[^}]*\}", "", text)
    text = re.sub(r"\\label\{[^}]*\}", "", text)
    text = re.sub(r"\\(paragraph|section|subsection|subsubsection)\*?\{([^}]*)\}", r"\n## \2\n", text)
    text = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?(?:\{([^{}]*)\})?", lambda m: m.group(1) or " ", text)
    text = re.sub(r"[{}]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_title(raw: str) -> str:
    m = re.search(r"\\title\{([^}]*)\}", raw, re.DOTALL)
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip()
    m = re.search(r"^#\s+(.+)$|^##\s+Title\s*\n(.+)$", raw, re.MULTILINE)
    if m:
        return (m.group(1) or m.group(2) or "").strip()
    return "Untitled Paper"


def extract_section(raw: str, names: tuple[str, ...]) -> str:
    name_alt = "|".join(re.escape(n) for n in names)
    latex_pat = (
        rf"\\section\*?\{{(?:{name_alt})\}}(.*?)"
        rf"(?=\\section\*?\{{|\Z)"
    )
    m = re.search(latex_pat, raw, re.DOTALL | re.IGNORECASE)
    if m:
        return m.group(1).strip()

    md_pat = rf"^##+\s+(?:{name_alt})\s*$([\s\S]*?)(?=^##+\s+|\Z)"
    m = re.search(md_pat, raw, re.MULTILINE | re.IGNORECASE)
    if m:
        return m.group(1).strip()
    return ""


def choose_figure_type(method_text: str, requested: str) -> str:
    if requested:
        return requested
    lower = method_text.lower()
    if any(k in lower for k in ("router", "pipeline", "stage", "workflow", "step")):
        return "pipeline_overview"
    if any(k in lower for k in ("attention", "heatmap", "evidence map")):
        return "attention_visualization"
    if any(k in lower for k in ("compare", "baseline", "versus", "vs.")):
        return "comparison_illustration"
    return "architecture_diagram"


def infer_components(method_plain: str) -> list[str]:
    lower = method_plain.lower()
    component_rules = [
        ("Image and question input", ("image", "question", "prompt")),
        ("Frozen visual-token readout", ("visual token", "vision", "feature")),
        ("Question relevance score", ("relevance", "question-token")),
        ("Visual evidence/objectness", ("objectness", "saliency", "contrast")),
        ("Answer sensitivity", ("sensitivity", "attention", "full-token forward")),
        ("Diversity selection", ("diversity", "mmr", "redundancy")),
        ("Budget-aware router", ("router", "budget", "keep ratio")),
        ("Evidence token selector", ("top-k", "select", "pruning")),
        ("Frozen MLLM answer", ("answer", "mllm", "language model")),
    ]
    components = [
        label for label, keys in component_rules if any(k in lower for k in keys)
    ]
    if len(components) < 4:
        components = [
            "Input data",
            "Feature extraction",
            "Core method module",
            "Decision or selection module",
            "Model output",
        ]
    return components


def build_raw_prompt(
    *,
    title: str,
    method_plain: str,
    components: list[str],
    venue: str,
    figure_type: str,
) -> str:
    component_text = "; ".join(components)
    lower = method_plain.lower()
    title_lower = title.lower()
    if ("eviprune" in title_lower) or ("visual token" in lower and "question" in lower):
        method_context = (
            "training-free visual token pruning for multimodal LLMs; the policy "
            "combines question relevance, visual objectness/evidence, answer "
            "sensitivity, and diversity; a budget-aware router keeps the visual "
            "tokens most useful for answering the current question."
        )
    else:
        method_context = (
            "the method processes input data through frozen or learned modules, "
            "computes intermediate evidence or decision signals, selects the most "
            "important information, and produces the final model output."
        )
    return (
        f"Create a Method-section overview figure for the paper titled \"{title}\". "
        f"The figure should explain the proposed method, not report experimental results. "
        f"Use a left-to-right pipeline layout with these labeled components: {component_text}. "
        f"Show the data flow with clean arrows from input image/question through frozen feature "
        f"readout, scoring modules, routing/selection, and final frozen MLLM answer. "
        f"Highlight the proposed evidence-aware selection component with a warm accent color. "
        f"Use muted blue for inputs/frozen model pieces, teal/green for evidence scoring, "
        f"orange for the budget-aware router, and magenta or purple for the selected evidence tokens. "
        f"Keep labels short and readable: Input, Frozen Readout, Relevance, Objectness, "
        f"Sensitivity, Diversity, Router, Keep Evidence, Answer. "
        f"Add a small top annotation: Training-free, no finetuning, no supervised pruning data. "
        f"Make it suitable for a {venue} paper, with clean academic vector-like styling. "
        f"Method context to preserve: {method_context}"
    )


def build_outputs(args: argparse.Namespace) -> dict:
    paper_path = Path(args.paper_text_path or args.tex_entry)
    raw = read_text(paper_path)
    title = extract_title(raw)
    method_raw = extract_section(
        raw,
        (
            "Method",
            "Methodology",
            "Approach",
            "Proposed Method",
            "Proposed Framework",
            "Our Method",
            "Technical Approach",
            "Model Architecture",
        ),
    )
    if not method_raw:
        abstract = extract_section(raw, ("Abstract",))
        method_raw = (abstract + "\n" + raw[:2500]).strip()

    method_plain = strip_latex(method_raw)
    figure_type = choose_figure_type(method_plain, args.figure_type)
    type_style = FIGURE_TYPE_STYLE.get(figure_type, FIGURE_TYPE_STYLE["concept_illustration"])
    components = infer_components(method_plain)
    raw_prompt = build_raw_prompt(
        title=title,
        method_plain=method_plain,
        components=components,
        venue=args.venue,
        figure_type=figure_type,
    )
    caption = (
        f"Overview of the proposed method. The figure shows how {title.split(':')[0]} "
        "computes question-aware evidence scores and keeps visual tokens for the frozen model."
    )
    full_prompt = (
        f"Create a professional academic figure for the 'Method' section of a research paper "
        f"about: {title}.\n\n"
        f"Figure description: {raw_prompt}\n\n"
        f"Style guidelines:\n{type_style}\n\n"
        f"{ACADEMIC_STYLE_SUFFIX}\n\n"
        "Avoid tiny text. Avoid photorealistic objects. Avoid decorative backgrounds. "
        "The output should look like a polished CVPR method figure, not a slide deck."
    )
    figure_prompt_block = (
        "<!-- FIGURE_PROMPT\n"
        f"figure_id: {args.figure_id}\n"
        f"figure_type: {figure_type}\n"
        "section: Method\n"
        f"caption: \"{caption}\"\n"
        f"aspect_ratio: {args.aspect_ratio}\n"
        "prompt: |\n"
        + "\n".join(f"  {line}" for line in raw_prompt.splitlines())
        + "\n-->"
    )
    return {
        "figure_id": args.figure_id,
        "figure_type": figure_type,
        "section": "Method",
        "caption": caption,
        "aspect_ratio": args.aspect_ratio,
        "paper_title": title,
        "source_path": str(paper_path),
        "components": components,
        "method_excerpt": method_plain[:1500],
        "raw_prompt": raw_prompt,
        "full_prompt": full_prompt,
        "figure_prompt_block": figure_prompt_block,
    }


def write_outputs(payload: dict, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "method_figure_prompt.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    md = (
        "# Method Figure Prompt\n\n"
        f"## Figure ID\n{payload['figure_id']}\n\n"
        f"## Caption\n{payload['caption']}\n\n"
        "## FIGURE_PROMPT Block\n\n"
        "```text\n"
        f"{payload['figure_prompt_block']}\n"
        "```\n\n"
        "## Full Image Generation Prompt\n\n"
        f"{payload['full_prompt']}\n"
    )
    (output_dir / "method_figure_prompt.md").write_text(md, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--tex-entry", default="")
    parser.add_argument("--paper-text-path", default="")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--venue", default="CVPR")
    parser.add_argument("--figure-id", default="method_overview")
    parser.add_argument("--figure-type", default="")
    parser.add_argument("--aspect-ratio", default="16:9")
    args = parser.parse_args()

    if not args.tex_entry and not args.paper_text_path:
        parser.error("provide --tex-entry or --paper-text-path")

    output_dir = Path(args.output_dir)
    payload = build_outputs(args)
    write_outputs(payload, output_dir)
    print(output_dir / "method_figure_prompt.md")
    print(output_dir / "method_figure_prompt.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
