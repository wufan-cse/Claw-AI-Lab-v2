---
name: research-experiment-decomposer
description: "Decompose a hypothesis into an executable experiment plan with local code/data assets, updating a shared Research Context file and writing an Experiment Plan output file."
---

# Experiment Decomposer

## Goal

Turn a hypothesis into an execution-ready staged experiment plan with local code, data, model assets, commands, and claim-sufficient run criteria.

## Reads & Writes

- Reads: Hypothesis, Benchmark, Method Candidates, Artifact Index, Evidence, Open Questions
- Writes: Experiment Plan, Artifact Index, Evidence, Open Questions, Stage Log

## Functions

- Split the hypothesis into sanity, baseline, main, ablation, stress, and follow-up experiments.
- Identify the required code repositories, datasets, pretrained models, scripts, configs, metrics, outputs, and decision criteria for every experiment.
- Pull or stage required public/local code, data, model, and environment assets into local paths when enough source information is available.
- Write a reproducibility manifest with asset paths, versions/commits, pull commands, environment setup, run commands, expected outputs, and blockers.

## Parameters

```yaml
research_context_path: Path to the shared Research Context markdown file
refine_mode: true | false, default false
reason: Required only when refine_mode is true; explains why this stage is being refined
parameters: Free-form optional parameters. Infer useful fields such as codebase_path, codebase_root, dataset_path, dataset_root, pretrained_model_path, pretrained_model_root, python_path, hf_mirror_download_tool, hf_mirror_download_script, allow_download, allow_env_setup, allow_pip_install, execute_asset_prep, dry_run, benchmark splits, sample counts/seeds, metrics, constraints, budget, run settings, output_dir, skill_workspace_path, and stage_output_path from this text. Defaults: allow_download=true, allow_env_setup=true, allow_pip_install=true, execute_asset_prep=true, dry_run=false.
```

## Context Rules

Use `research_context_path` as the shared pipeline state. Keep the original one-skill-one-core-section ownership model: each stage writes a concise, downstream-useful summary into its owned shared section, while detailed content lives in that stage's independent output file.

Skill workspace path rule: use `skill_workspace_path` if provided; else use `<directory-of-research_context_path>/skill-workspaces/<skill-name>/`. Create the folder if needed.

Output file path rule: use `stage_output_path` if provided; else write `<skill_workspace_path>/<skill-name>.md`. Even if `stage_output_path` points elsewhere, keep auxiliary artifacts, logs, search records, and temporary files inside `skill_workspace_path`.

If the shared context file is missing or empty, initialize it with exactly this format and preserve this section order:

```markdown
# Research Context

### Direction
TBD

### Problem
TBD

### Topic
TBD

### Benchmark
TBD

### Method Candidates
TBD

### Hypothesis
TBD

### Experiment Plan
TBD

### Claim Verification
TBD

### Final Conclusion
TBD

### Artifact Index
- TBD

### Evidence
#### Literature Evidence
- TBD

#### Benchmark Evidence
- TBD

#### Experimental Evidence
- TBD

#### Negative Evidence
- TBD

### Open Questions
- TBD

### Stage Log
- TBD
```

Ownership rules:

- Core sections are single-writer: `Direction` -> `research-direction-scoper`; `Problem` -> `research-problem-finder`; `Topic` -> `research-topic-selector`; `Benchmark` -> `research-benchmark-discoverer`; `Method Candidates` -> `research-method-candidate-generator`; `Hypothesis` -> `research-hypothesis-formulator`; `Experiment Plan` -> `research-experiment-decomposer`; `Claim Verification` -> `research-claim-verifier`; `Final Conclusion` -> `research-conclusion-synthesizer`.
- A skill may rewrite only its owned core section and its own `Artifact Index` entry.
- The owned core section should be a decision-grade handoff summary: selected decision, key constraints, metrics/baselines/resources needed by downstream stages, important rejected alternatives, and unresolved risks. Do not duplicate exhaustive tables, raw notes, or long derivations there; put those in the independent output file.
- `Artifact Index` is shared handoff metadata. Each skill owns only its own entry and should create or replace it after every successful run or refinement. It may contain output paths and workspace paths because it is an index, not research evidence.
- `Evidence`, `Open Questions`, and `Stage Log` are shared append-only sections in normal mode. Append entries under a skill-labeled prefix/subsection; do not rewrite other skills' entries.
- `Evidence` is research-level only: paper findings tied to citations, benchmark/protocol findings, validated experimental comparisons, negative/null results, and caveats that directly affect a research claim. Do not put routine file paths, commands, logs, API/tool failures, workspace notes, model/dataset/codebase paths, or generic stage rationale in `Evidence` unless the item itself directly supports or weakens a research claim.
- Put operational artifacts in the skill workspace, the independent output file, `Artifact Index`, or `Stage Log`, depending on whether they are detailed content, accepted handoff metadata, or execution history.
- If a later skill needs to correct an earlier core section, append a correction request to `Open Questions` and mention it in `Stage Log`; do not silently overwrite the earlier section.

Artifact Index entry shape:

```markdown
- <skill-name>:
  - output_file: <absolute path>
  - workspace: <absolute path>
  - gate: pass | fail
  - key_handoff: <2-4 compact bullets/sentences that downstream skills must preserve>
  - read_for: <what later skills should open this output file to learn>
  - auxiliary_files: <important non-raw files, or TBD>
```

Context-first execution:

- `Direct Request` is optional after the first stage. If it is empty or generic, infer the task from `research_context_path`, this skill's `Reads` sections, and indexed upstream outputs.
- Before making a stage decision, read the relevant shared core sections and open the `output_file` entries in `Artifact Index` for upstream stages when they exist. If an expected entry is missing, check the default path `<directory-of-research_context_path>/skill-workspaces/<upstream-skill>/<upstream-skill>.md`.
- If the shared core section is brief but an upstream output file exists, open that output file and continue; do not ask the user for context that is already recoverable from indexed artifacts.
- Do not ask for information that already exists in the shared context, upstream output files, auxiliary files, research-level `Evidence`, or `Stage Log` entries.
- This keeps shared context readable while preserving the original one-section-per-skill workflow.

Refine mode:

- `refine_mode` defaults to `false`. Only enter refine mode when `refine_mode: true` is provided alongside `research_context_path`.
- In refine mode, edit only this skill's owned core section, independent output file, and own `Artifact Index` entry.
- Do not edit other skills' core sections, artifact entries, or output files. Do not append to shared `Evidence`, `Open Questions`, or `Stage Log` in refine mode unless the gate fails and a blocking question must be recorded.

Executable asset preparation:

- Resolve project paths before planning. Prefer explicit parameters, then environment paths passed by the controller; when called directly, read `.env` or process environment variables for the same roots. Resolve `python_path` from explicit parameters, then `RESEARCH_PIPELINE_PYTHON_PATH`, then `SANDBOX_PYTHON`, then `PYTHON_PATH`, then active `python3` only as a recorded fallback. Use `skill_workspace_path` for manifests/logs/configs only, not for reusable Hugging Face asset downloads. Keep reusable datasets and pretrained weights outside the project folder by default: use `dataset_root` from `RESEARCH_PIPELINE_DATASETS_PATH`/`DATASETS_DIR`, and `pretrained_model_root` from `RESEARCH_PIPELINE_PRETRAINED_MODEL_PATH`/`PRETRAINED_WEIGHTS_DIR`/`CHECKPOINTS_DIR`. Use `<project_path>/codebases` for project-specific code unless an explicit `codebase_root` is provided. Do not create `<project_path>/datasets` or `<project_path>/pretrained_weights` unless the user explicitly requests project-local copies.
- Keep HFD paths unambiguous: `hf_mirror_download_script`/`hfd_script` is the downloader executable path, while HFD `--local-dir` must be an asset save directory under the appropriate shared root. Datasets must be saved under `dataset_root`; models and checkpoints must be saved under `pretrained_model_root`. Never use the HFD script directory, `skill_workspace_path`, `pipeline_artifact_dir`, `project_path`, `codebase_root`, or the process current directory as the implicit HFD save root.
- When staging a Hugging Face repo and no explicit local asset path is provided, derive a stable subdirectory under the shared root from the repo id by replacing `/` with `--`, for example `truthfulqa/truthful_qa` -> `<dataset_root>/truthfulqa--truthful_qa` and `Qwen/Qwen2.5-0.5B-Instruct` -> `<pretrained_model_root>/Qwen--Qwen2.5-0.5B-Instruct`. If a canonical shared-root copy already exists with a different local name, reuse and record that path rather than duplicating it. If only a non-canonical project/workspace copy exists, prefer copying or re-staging into the shared root when feasible; otherwise mark the exception clearly in the asset manifest.
- For each experiment row, specify the exact local code path, dataset path, model/checkpoint path, config path, run command, output path, and verification artifact expected by `research-claim-verifier`.
- Assume asset preparation is enabled unless explicitly disabled: `allow_download=true`, `allow_env_setup=true`, `allow_pip_install=true`, `execute_asset_prep=true`, and `dry_run=false`. Do not ask the user for permission before downloading, cloning, installing, or preparing the environment; run the required commands directly and record logs/commands in the skill workspace. If a direct command fails because of sandbox/network restrictions, retry using the normal execution path available in the current Codex environment.
- When a required code repository, dataset, or model is named but not local, pull or stage it if the source is unambiguous. Prefer non-destructive commands: `git clone`, the repository HFD script, or project-provided download scripts. Record the command and version/commit.
- For Hugging Face assets, use the repository `hfd.sh` only by default: resolve `hf_mirror_download_script`/`hfd_script` from explicit parameters, then `RESEARCH_PIPELINE_HF_MIRROR_DOWNLOAD_SCRIPT`/`HF_MIRROR_DOWNLOAD_SCRIPT`, then `<project-root>/tools/hfd.sh`. If an env-derived script path points to legacy `hf-fast.sh` or `hf_fast.py`, treat it as stale and recompute `<project-root>/tools/hfd.sh` unless the user explicitly passed that legacy path. Invoke models as `<hfd.sh> <repo> --local-dir <model_local_dir>` where `<model_local_dir>` is under `pretrained_model_root`; invoke datasets as `<hfd.sh> <repo> --dataset --local-dir <dataset_local_dir>` where `<dataset_local_dir>` is under `dataset_root`. Pass include/exclude globs as `--include pattern1 pattern2` or `--exclude pattern1 pattern2`, save logs in `skill_workspace_path`, and point all run commands at the local output path.
- HF asset rule: before any HFD download, check whether the local dataset/model is complete and readable; if not, resume with `hfd.sh` in the same stable directory and launch it with the `screen` CLI, e.g. `screen -dmS <session_name> bash -lc '<hfd...>'`. Do not stop or mark a HF asset blocked only because the download is slow or still running; only concrete non-time failures are blockers, and direct Hub download fallbacks require explicit user permission.
- If environment setup is required, create/install it by default when `allow_env_setup=true`; write the environment command, working directory, and install log path in the output file. When Python packages are missing and `allow_pip_install=true`, install them into the resolved `.env`/parameter Python by running `<python_path> -m pip install ... -i https://pypi.tuna.tsinghua.edu.cn/simple`. Prefer this interpreter-scoped form over bare `pip install`, record the exact command and log path, and verify imports afterward before marking an asset or environment as ready.
- Long-running experiment rule: any command expected to run longer than a few minutes, use GPU/model inference, download large assets, run a benchmark split, execute baselines/ablations/model-scaling/efficiency measurements, or otherwise risk interruption from SSH/network disconnects must be launched with the `screen` CLI. Prefer `screen -dmS <safe_session_name> bash -lc 'cd <cwd> && <command> > <log_path> 2>&1'`. Record the session name, cwd, exact command, log path, expected output files, and resume/inspect commands such as `screen -ls`, `screen -r <safe_session_name>`, and `tail -f <log_path>` in the experiment plan or reproducibility manifest. Do not run long experiments directly in the foreground unless the user explicitly requests foreground execution.
- Screen session naming: use stable, shell-safe names such as `<project_slug>_<stage>_<run_slug>_<YYYYMMDDHHMM>` and avoid spaces or punctuation that makes `screen -r` awkward. If a matching session is already running, inspect it and its log before launching a duplicate.
- If network/download is unavailable, source is ambiguous, license/auth is missing, or the asset is too large for the stated budget, do not pretend it is ready. Write the blocker, exact source needed, intended local path, and next command.
- Do not mark the gate pass unless the plan is executable from local paths. If `dry_run` skips downloads, write the plan and blockers, but the gate fails until assets are local and commands are runnable.

Gate bookkeeping:

- If the gate passes, write the independent output file, update this skill's owned core section, update this skill's `Artifact Index` entry, and append only research-level Evidence when there is new research evidence.
- If the gate fails, write the independent output file if useful, append blocking questions to `Open Questions` and `Stage Log`, and do not mark the stage complete.

Return only the short reply template below.

## Gate

Pass only if the plan is executable: staged experiments, baselines, metrics, local code/data/model paths, environment setup, run commands, expected outputs, verification artifacts, and decision criteria are all specified. The gate fails if required assets are missing, commands are not runnable, or Hugging Face assets bypass the available HFD script without explicit user permission.

If the gate fails, follow Gate bookkeeping and record blocking questions. If it passes, update the owned core section, independent output file, and Artifact Index entry without duplicating detailed content in shared context.

## Request Template

```markdown
# Experiment Decomposer Request

## Shared Context
- research_context_path: /path/to/research_context.md
- refine_mode: false
- reason:

## Direct Request
[Hypothesis and available execution resources]

## Parameters
[Optional free-form parameters or overrides. Leave blank to use existing Research Context.]
```

## Output File Template

```markdown
# Experiment Plan

## Gate Status
pass | fail

## Hypothesis
[Hypothesis]

## Experiments
| Stage | Purpose | Candidate/Baseline | Code Path | Data Path | Model Path | Config/Command | Metric | Output | Decision |
|---|---|---|---|---|---|---|---|---|---|
| sanity | ... | ... | ... | ... | ... | ... | ... | ... | ... |
| baseline | ... | ... | ... | ... | ... | ... | ... | ... | ... |
| main | ... | ... | ... | ... | ... | ... | ... | ... | ... |

## Local Assets
| Asset | Source | Local Path | Version/Commit | Pull Command | Status | Blocker |
|---|---|---|---|---|---|---|
| code | ... | ... | ... | ... | ready/missing/blocked/planning_only | ... |
| dataset | ... | ... | ... | ... | ready/missing/blocked/planning_only | ... |
| model | ... | ... | ... | ... | ready/missing/blocked/planning_only | ... |

## Environment Setup
```bash
# commands to create/install the runnable environment
```

## Run Order
1. [first run with command, cwd, expected output; use `screen -dmS ... bash -lc 'cd <cwd> && <command> > <log_path> 2>&1'` for long runs]
2. [next run with command, cwd, expected output; include screen session/log/resume command when applicable]

## Claim-Verifier Handoff
- result_artifacts:
- metrics_path:
- raw_predictions_path:
- config_path:
- log_path:
- exact_claim_scope:

## Open Questions
- [question]
```

## Reply Template

```markdown
# Experiment Decomposer Update Summary

- context_file: [path]
- output_file: [independent output file path]
- artifact_index_entry: [skill-name]
- gate_status: pass | fail
- updated_sections: [Experiment Plan, Artifact Index, Evidence/Open Questions/Stage Log if changed]
- summary: [brief update]
- blocking_questions: [only if gate fails]
```
