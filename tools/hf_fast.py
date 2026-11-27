#!/usr/bin/env python3
"""Wrapper tool for mirrored Hugging Face downloads via hf-fast.sh.

Examples:
  python3 tools/hf_fast.py model gpt2 --output pretrained_weights/gpt2
  python3 tools/hf_fast.py dataset squad --output datasets/squad
  python3 tools/hf_fast.py download deepset/tinyroberta-squad2 --type model --output pretrained_weights/tinyroberta-squad2
  python3 tools/hf_fast.py download squad_v2 --type dataset --output datasets/squad_v2 --dry-run
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _default_script() -> Path:
    env_value = (
        os.environ.get("RESEARCH_PIPELINE_HF_MIRROR_DOWNLOAD_SCRIPT")
        or os.environ.get("HF_MIRROR_DOWNLOAD_SCRIPT")
    )
    if env_value:
        return Path(env_value).expanduser().resolve()
    new_location = _repo_root() / "tools" / "hf-fast.sh"
    if new_location.exists():
        return new_location
    return _repo_root() / "hf-fast.sh"


def _build_command(args: argparse.Namespace) -> list[str]:
    script = Path(args.script).expanduser().resolve() if args.script else _default_script()
    if not script.exists():
        raise FileNotFoundError(f"hf-fast script not found: {script}")
    if not os.access(script, os.X_OK):
        raise PermissionError(f"hf-fast script is not executable: {script}")

    cmd = [str(script)]
    if args.repo_type == "dataset":
        cmd.append("--dataset")
    for pattern in args.include:
        cmd.extend(["--include", pattern])
    for pattern in args.exclude:
        cmd.extend(["--exclude", pattern])
    if args.revision:
        cmd.extend(["--revision", args.revision])
    if args.jobs:
        cmd.extend(["--jobs", str(args.jobs)])
    if args.endpoint:
        cmd.extend(["--endpoint", args.endpoint])

    token = args.token or os.environ.get("HF_TOKEN")
    if token:
        cmd.extend(["--token", token])

    cmd.extend(["--output", str(Path(args.output).expanduser())])
    if args.debug:
        cmd.append("--debug")
    cmd.append(args.repo_id)
    return cmd


def _file_summary(output_dir: Path) -> dict:
    files = []
    total_bytes = 0
    if output_dir.exists():
        for path in sorted(p for p in output_dir.rglob("*") if p.is_file()):
            size = path.stat().st_size
            total_bytes += size
            files.append({"path": str(path), "bytes": size})
    return {"file_count": len(files), "total_bytes": total_bytes, "files": files[:200]}


def run_download(args: argparse.Namespace) -> int:
    cmd = _build_command(args)
    output_dir = Path(args.output).expanduser().resolve()

    result = {
        "repo_id": args.repo_id,
        "repo_type": args.repo_type,
        "output_dir": str(output_dir),
        "command": cmd,
        "dry_run": args.dry_run,
    }

    if args.dry_run:
        print(json.dumps(result, indent=2))
        return 0

    output_dir.mkdir(parents=True, exist_ok=True)
    completed = subprocess.run(cmd, cwd=str(_repo_root()), check=False)
    result["returncode"] = completed.returncode
    result["summary"] = _file_summary(output_dir)
    print(json.dumps(result, indent=2))
    return completed.returncode


def _add_common_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("repo_id", help="Hugging Face repository ID, e.g. gpt2 or squad_v2.")
    parser.add_argument("--output", "-o", required=True, help="Local output directory.")
    parser.add_argument("--include", "-i", action="append", default=[], help="Glob pattern to include.")
    parser.add_argument("--exclude", "-e", action="append", default=[], help="Glob pattern to exclude.")
    parser.add_argument("--revision", "-r", default=None, help="Repository revision/tag.")
    parser.add_argument("--jobs", "-j", type=int, default=None, help="Concurrent downloads.")
    parser.add_argument("--token", "-t", default=None, help="HF token; defaults to HF_TOKEN env.")
    parser.add_argument("--endpoint", default=None, help="Mirror endpoint; defaults to hf-fast.sh default.")
    parser.add_argument("--script", default=None, help="Path to hf-fast.sh.")
    parser.add_argument("--debug", action="store_true", help="Enable hf-fast debug output.")
    parser.add_argument("--dry-run", action="store_true", help="Print command JSON without downloading.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Mirrored Hugging Face downloader using hf-fast.sh.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    download = subparsers.add_parser("download", help="Download a model or dataset.")
    _add_common_args(download)
    download.add_argument(
        "--type",
        dest="repo_type",
        choices=["model", "dataset"],
        required=True,
        help="Repository type.",
    )
    download.set_defaults(func=run_download)

    model = subparsers.add_parser("model", help="Download a model repository.")
    _add_common_args(model)
    model.set_defaults(func=run_download, repo_type="model")

    dataset = subparsers.add_parser("dataset", help="Download a dataset repository.")
    _add_common_args(dataset)
    dataset.set_defaults(func=run_download, repo_type="dataset")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (FileNotFoundError, PermissionError, subprocess.SubprocessError) as exc:
        print(f"hf_fast.py error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
