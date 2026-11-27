#!/usr/bin/env python3
"""Generate a generic qualitative evidence grid from prediction artifacts.

This helper is intentionally conservative: it visualizes existing sample-level
artifacts and writes a manifest. It does not invent examples or evidence.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import textwrap
from collections import defaultdict
from pathlib import Path
from typing import Any


IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def find_files(paths: list[str]) -> list[Path]:
    files: list[Path] = []
    for item in paths:
        p = Path(item).expanduser().resolve()
        if p.is_file() and p.suffix.lower() in {".csv", ".json", ".jsonl"}:
            files.append(p)
        elif p.is_dir():
            for ext in ("*.csv", "*.jsonl", "*.json"):
                files.extend(sorted(p.rglob(ext)))
    seen = set()
    result = []
    for f in files:
        if f not in seen:
            seen.add(f)
            result.append(f)
    return result


def read_csv(path: Path, max_rows: int) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8", errors="replace", newline="") as fh:
        reader = csv.DictReader(fh)
        for i, row in enumerate(reader):
            if i >= max_rows:
                break
            row["_source_artifact"] = str(path)
            rows.append(dict(row))
    return rows


def read_jsonl(path: Path, max_rows: int) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8", errors="replace") as fh:
        for i, line in enumerate(fh):
            if i >= max_rows:
                break
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(obj, dict):
                obj["_source_artifact"] = str(path)
                rows.append(obj)
    return rows


def flatten_records(obj: Any) -> list[dict[str, Any]]:
    if isinstance(obj, list):
        return [x for x in obj if isinstance(x, dict)]
    if isinstance(obj, dict):
        for key in ("rows", "records", "examples", "predictions", "samples", "data"):
            val = obj.get(key)
            if isinstance(val, list):
                return [x for x in val if isinstance(x, dict)]
        return [obj]
    return []


def read_json(path: Path, max_rows: int) -> list[dict[str, Any]]:
    try:
        obj = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return []
    rows = flatten_records(obj)[:max_rows]
    for row in rows:
        row["_source_artifact"] = str(path)
    return rows


def load_rows(files: list[Path], max_rows_per_file: int) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for path in files:
        suffix = path.suffix.lower()
        if suffix == ".csv":
            rows.extend(read_csv(path, max_rows_per_file))
        elif suffix == ".jsonl":
            rows.extend(read_jsonl(path, max_rows_per_file))
        elif suffix == ".json":
            rows.extend(read_json(path, max_rows_per_file))
    return rows


def first(row: dict[str, Any], names: tuple[str, ...], default: str = "") -> str:
    for name in names:
        if name in row and row[name] not in (None, ""):
            return str(row[name])
    lower = {str(k).lower(): k for k in row}
    for name in names:
        key = lower.get(name.lower())
        if key is not None and row[key] not in (None, ""):
            return str(row[key])
    return default


def parse_bool(value: Any) -> bool | None:
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in {"1", "true", "yes", "y", "correct", "right"}:
        return True
    if text in {"0", "false", "no", "n", "incorrect", "wrong"}:
        return False
    return None


def normalize_row(row: dict[str, Any], image_root: str = "") -> dict[str, Any]:
    sample_id = first(row, ("sample_id", "example_id", "id", "qid", "question_id", "image_id"), "unknown")
    method = first(row, ("method", "policy", "model", "approach", "pruner", "variant"), "unknown")
    dataset = first(row, ("dataset", "benchmark", "split"), "")
    question = first(row, ("question", "prompt", "query", "input", "text"), "")
    answer = first(row, ("answer", "label", "target", "ground_truth", "gt"), "")
    pred = first(row, ("prediction", "pred", "output", "response", "model_answer"), "")
    keep_ratio = first(row, ("keep_ratio", "keep", "budget", "token_keep_ratio"), "")
    correct = None
    for name in ("correct", "is_correct", "accuracy", "acc", "match"):
        if name in row:
            correct = parse_bool(row[name])
            break
    if correct is None and answer and pred:
        correct = answer.strip().lower() == pred.strip().lower()
    image_path = first(row, ("image_path", "image", "img_path", "path", "file_path"), "")
    if image_path:
        ip = Path(image_path).expanduser()
        if not ip.is_absolute() and image_root:
            ip = Path(image_root).expanduser() / ip
        image_path = str(ip)
    return {
        "sample_id": sample_id,
        "method": method,
        "dataset": dataset,
        "question": question,
        "answer": answer,
        "prediction": pred,
        "keep_ratio": keep_ratio,
        "correct": correct,
        "image_path": image_path,
        "source_artifact": first(row, ("_source_artifact",), ""),
        "raw": row,
    }


def method_matches(method: str, target: str) -> bool:
    if not target:
        return False
    return method.strip().lower().replace("_", "-") == target.strip().lower().replace("_", "-")


def group_by_sample(rows: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[row["sample_id"]].append(row)
    return grouped


def select_examples(
    rows: list[dict[str, Any]],
    proposed_method: str,
    baseline_methods: list[str],
    max_examples: int,
) -> list[dict[str, Any]]:
    grouped = group_by_sample(rows)
    selected: list[dict[str, Any]] = []

    def add(case_type: str, sample_id: str, prop: dict[str, Any], base: dict[str, Any] | None) -> None:
        if len(selected) >= max_examples:
            return
        selected.append({
            "case_type": case_type,
            "sample_id": sample_id,
            "proposed": prop,
            "baseline": base,
        })

    success = []
    failure = []
    boundary = []
    for sample_id, items in grouped.items():
        prop = None
        if proposed_method:
            for item in items:
                if method_matches(item["method"], proposed_method):
                    prop = item
                    break
        if prop is None:
            prop = items[0]
        baselines = [
            item for item in items
            if item is not prop and (
                not baseline_methods
                or any(method_matches(item["method"], b) for b in baseline_methods)
            )
        ]
        base = baselines[0] if baselines else None
        prop_correct = prop.get("correct")
        base_correct = base.get("correct") if base else None
        if prop_correct is True and base_correct is False:
            success.append((sample_id, prop, base))
        elif prop_correct is False:
            failure.append((sample_id, prop, base))
        else:
            boundary.append((sample_id, prop, base))

    order = [
        ("success", success, max(1, math.ceil(max_examples * 0.45))),
        ("failure", failure, max(1, math.floor(max_examples * 0.25))),
        ("boundary", boundary, max_examples),
    ]
    seen = set()
    for case_type, bucket, cap in order:
        taken = 0
        for sample_id, prop, base in bucket:
            if sample_id in seen or len(selected) >= max_examples or taken >= cap:
                continue
            seen.add(sample_id)
            taken += 1
            add(case_type, sample_id, prop, base)
    for sample_id, items in grouped.items():
        if len(selected) >= max_examples:
            break
        if sample_id in seen:
            continue
        add("boundary", sample_id, items[0], items[1] if len(items) > 1 else None)
    return selected


def short(text: Any, width: int = 64, max_lines: int = 3) -> str:
    text = str(text or "").replace("\n", " ").strip()
    if not text:
        return "-"
    lines = textwrap.wrap(text, width=width)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(".") + "..."
    return "\n".join(lines)


def render_grid(selected: list[dict[str, Any]], output_base: Path) -> list[str]:
    import matplotlib.pyplot as plt
    from PIL import Image

    if not selected:
        return []

    n = len(selected)
    cols = 2 if n > 1 else 1
    rows = math.ceil(n / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(6.8 * cols, 4.0 * rows))
    if not isinstance(axes, (list, tuple)):
        axes_list = [axes]
    else:
        axes_list = list(axes)
    try:
        import numpy as np
        axes_flat = list(np.array(axes).ravel())
    except Exception:
        axes_flat = axes_list

    color_map = {
        "success": "#0f766e",
        "failure": "#b91c1c",
        "boundary": "#b45309",
    }
    for ax, item in zip(axes_flat, selected):
        prop = item["proposed"]
        base = item.get("baseline")
        ax.set_axis_off()
        image_path = prop.get("image_path") or (base or {}).get("image_path", "")
        if image_path and Path(image_path).is_file() and Path(image_path).suffix.lower() in IMAGE_EXTS:
            try:
                img = Image.open(image_path).convert("RGB")
                ax.imshow(img)
            except Exception:
                ax.text(0.5, 0.62, "image unavailable", ha="center", va="center", transform=ax.transAxes)
        else:
            ax.text(0.5, 0.62, "no image artifact", ha="center", va="center", transform=ax.transAxes, fontsize=12)
        case_type = item["case_type"]
        title = f"{case_type.upper()} | sample {item['sample_id']}"
        ax.set_title(title, fontsize=11, weight="bold", color=color_map.get(case_type, "#333333"))
        base_text = ""
        if base:
            base_text = (
                f"\nBase: {base.get('method', '-')}"
                f" pred={short(base.get('prediction'), 34, 1)}"
                f" correct={base.get('correct')}"
            )
        info = (
            f"Q: {short(prop.get('question'), 58, 2)}\n"
            f"GT: {short(prop.get('answer'), 40, 1)}\n"
            f"Prop: {prop.get('method', '-')}"
            f" pred={short(prop.get('prediction'), 34, 1)}"
            f" correct={prop.get('correct')}"
            f" keep={prop.get('keep_ratio', '-')}"
            f"{base_text}"
        )
        ax.text(
            0.01,
            0.01,
            info,
            transform=ax.transAxes,
            ha="left",
            va="bottom",
            fontsize=8.4,
            color="#111111",
            bbox={"boxstyle": "round,pad=0.35", "facecolor": "#ffffff", "alpha": 0.88, "edgecolor": "#dddddd"},
        )
    for ax in axes_flat[len(selected):]:
        ax.set_axis_off()
    fig.tight_layout()
    out_png = output_base.with_suffix(".png")
    out_pdf = output_base.with_suffix(".pdf")
    fig.savefig(out_png, dpi=220, bbox_inches="tight")
    fig.savefig(out_pdf, bbox_inches="tight")
    plt.close(fig)
    return [str(out_png), str(out_pdf)]


def write_manifest(selected: list[dict[str, Any]], figures: list[str], output_dir: Path) -> Path:
    manifest = {
        "figures": figures,
        "examples": selected,
    }
    path = output_dir / "qualitative_manifest.json"
    path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    return path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--result-artifacts", nargs="+", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--proposed-method", default="")
    parser.add_argument("--baseline-methods", default="")
    parser.add_argument("--image-root", default="")
    parser.add_argument("--max-examples", type=int, default=6)
    parser.add_argument("--max-rows-per-file", type=int, default=5000)
    parser.add_argument("--figure-prefix", default="qualitative_evidence_grid")
    args = parser.parse_args()

    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    files = find_files(args.result_artifacts)
    rows = load_rows(files, args.max_rows_per_file)
    norm_rows = [normalize_row(row, args.image_root) for row in rows]
    baselines = [x.strip() for x in args.baseline_methods.split(",") if x.strip()]
    selected = select_examples(norm_rows, args.proposed_method, baselines, args.max_examples)
    figures = render_grid(selected, output_dir / args.figure_prefix)
    manifest = write_manifest(selected, figures, output_dir)

    report = {
        "num_source_files": len(files),
        "num_rows": len(norm_rows),
        "num_selected": len(selected),
        "figures": figures,
        "manifest": str(manifest),
        "source_files": [str(f) for f in files],
    }
    (output_dir / "qualitative_summary.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if selected else 2


if __name__ == "__main__":
    raise SystemExit(main())
