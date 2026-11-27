---
name: research-skill-pipeline
description: "Run the section-owned research skills from a direct research request over one shared Research Context and per-skill output files, with peer-review-driven research optimization, optional top-conference peer review, and optional paper-writing output generation."
---

# Research Skill Pipeline

## Goal

Orchestrate the research skills in order from a direct research request, using one shared Research Context plus each stage's independent output file. When enabled, run a top-conference acceptance peer-review gate that audits the full research chain and sends the pipeline back to the earliest weak stage when the work would not reach at least weak-accept quality. A failed peer review is a research optimization signal, not merely an instruction to rewrite the shared context: the controller must turn review targets into concrete benchmark staging, implementation, experiment, baseline, ablation, analysis, and claim-verification work whenever runnable resources can be obtained. When paper writing is enabled, hand the completed research context and indexed stage outputs to `paper-writing-pipeline-loop`, which wraps the paper-writing pipeline and keeps refining until final venue alignment passes or a concrete blocker is recorded.

## Pipeline Order

1. `research-direction-scoper`
2. `research-problem-finder`
3. `research-topic-selector`
4. `research-benchmark-discoverer`
5. `research-formulation-reframer`
6. `research-method-candidate-generator`
7. `research-hypothesis-formulator`
8. `research-idea-explorer`
9. `research-training-feasibility-planner`
10. `research-experiment-decomposer`
11. `research-claim-verifier`
12. `research-qualitative-evidence-visualizer`
13. `research-conclusion-synthesizer`

Final non-core readiness gate:

14. `research-venue-calibration`

Final non-core review gate when enabled:

15. `research-context-peer-reviewer`

Optional non-core paper-writing phase when enabled:

16. `paper-writing-pipeline-loop`

`research-formulation-reframer` is conditional even though it appears in the order. When no seed method, strong baseline, or explicit formulation-reframing request is active, it writes a `pass` / `skipped` handoff and the controller continues to `research-method-candidate-generator`.

## Inputs

```yaml
direct_request: Short research request used as the first input to research-direction-scoper
env_file_path: Optional .env file; default `${PROJECT_ROOT}/.env` when set, else `./.env`
project_name: Optional concrete project folder name under `RESEARCH_PIPELINE_PROJECTS_PATH`
project_path: Optional concrete project directory; default `RESEARCH_PIPELINE_PROJECT_PATH`, else `${RESEARCH_PIPELINE_PROJECTS_PATH}/${project_name}`, else an auto slug under `RESEARCH_PIPELINE_PROJECTS_PATH`
research_context_path: Optional path to the shared Research Context markdown file; default `RESEARCH_PIPELINE_CONTEXT_PATH`, else `<project_path>/research-context.md`
entry_request_path: Optional legacy first-stage request file, used only when direct_request is empty
start_stage: Optional stage name; default first incomplete or failed stage
end_stage: Optional stage name; default research-conclusion-synthesizer
refine_mode: true | false, default false
max_refine_attempts: Optional integer or unlimited; default unlimited for controller-level gate recovery. Use a finite value only when a caller explicitly wants a safety cap.
enable_peer_review: true | false, default from env or false
peer_review_mode: final | after_each_stage | disabled, default final when enabled
max_peer_review_refine_attempts: Optional integer or unlimited; default unlimited. Use only when a caller explicitly wants a safety cap.
peer_review_recovery_mode: optimize | refine_only | disabled, default optimize. In optimize mode, failed peer review triggers executable research optimization before re-review.
max_venue_calibration_refine_attempts: Optional integer or unlimited; default unlimited. Use only when a caller explicitly wants a safety cap for venue-calibration recovery.
venue_calibration_recovery_mode: optimize | disabled, default optimize. In optimize mode, failed venue calibration triggers executable research optimization and recalibration.
target_venues: Optional venue list for calibration, e.g. CVPR, ICCV, ECCV, NeurIPS, ICLR
target_years: Optional year range for calibration, default recent 2-4 years
min_comparable_papers: Optional integer for calibration, default 8
calibration_search_mode: web | local | hybrid, default hybrid
venue_calibration_workspace_path: Optional calibration workspace; default `<project_path>/research-pipeline-artifacts/research-venue-calibration`
venue_calibration_output_path: Optional calibration report path; default `<venue_calibration_workspace_path>/research-venue-calibration.md`
pipeline_state_path: Optional machine-readable controller state path; default `<project_path>/pipeline_state.json`
enable_paper_writing: true | false, default from env or false. Also enabled by `end_stage: paper-writing-pipeline-loop` or legacy `end_stage: paper-writing-pipeline`
paper_workspace_path: Optional root directory for paper-writing outputs; default `RESEARCH_PIPELINE_PAPER_WORKSPACE_PATH`, else `<project_path>/paper-writing-artifacts`
paper_writing_output_path: Optional paper-writing loop report path; default `RESEARCH_PIPELINE_PAPER_WRITING_OUTPUT_PATH`, else `<paper_workspace_path>/paper-writing-pipeline-loop/paper-writing-pipeline-loop.md`
paper_writing_loop_state_path: Optional paper-writing loop state path; default `<paper_workspace_path>/paper-writing-pipeline-loop/paper-writing-loop-state.json`
paper_dir: Optional LaTeX paper directory passed through to paper-writing skills; default `<project_path>/paper`
parameters: Free-form optional parameters, including output_dir, result paths, literature paths, codebase/dataset/model paths, budget, metrics, dry_run, allow_download, allow_env_setup, execute_asset_prep, or stage-specific overrides
pipeline_artifact_dir: Optional directory for this orchestrator's own report; default `RESEARCH_PIPELINE_ARTIFACT_ROOT/research-skill-pipeline/`, else `<project_path>/research-pipeline-artifacts/research-skill-pipeline/`
pipeline_workspace_path: Legacy alias for `pipeline_artifact_dir`
pipeline_output_path: Optional report path; default <pipeline_artifact_dir>/research-skill-pipeline.md
```

## Environment Defaults

Read `env_file_path` before choosing defaults. User-provided request parameters override `.env`; `.env` overrides hardcoded defaults. Recognized variables:

```bash
PROJECT_ROOT=<project-root>
RESEARCH_PIPELINE_DATASETS_PATH=<project-root>/datasets
RESEARCH_PIPELINE_PRETRAINED_MODEL_PATH=<project-root>/pretrained_weights
RESEARCH_PIPELINE_PROJECTS_PATH=<project-root>/projects
RESEARCH_PIPELINE_PROJECT_NAME=default-research-project
RESEARCH_PIPELINE_PROJECT_PATH=<project-root>/projects/default-research-project
RESEARCH_PIPELINE_ARTIFACT_ROOT=<project-root>/projects/default-research-project/research-pipeline-artifacts
RESEARCH_PIPELINE_WORKSPACE_ROOT=<project-root>/projects/default-research-project/research-pipeline-artifacts
RESEARCH_PIPELINE_CONTEXT_PATH=<project-root>/projects/default-research-project/research-context.md
RESEARCH_PIPELINE_ENV_FILE_PATH=<project-root>/.env
RESEARCH_PIPELINE_DIRECT_REQUEST=
RESEARCH_PIPELINE_ENTRY_REQUEST_PATH=
RESEARCH_PIPELINE_DEFAULT_START_STAGE=
RESEARCH_PIPELINE_DEFAULT_END_STAGE=research-conclusion-synthesizer
RESEARCH_PIPELINE_DEFAULT_REFINE_MODE=false
RESEARCH_PIPELINE_START_STAGE=
RESEARCH_PIPELINE_END_STAGE=research-conclusion-synthesizer
RESEARCH_PIPELINE_REFINE_MODE=false
RESEARCH_PIPELINE_MAX_REFINE_ATTEMPTS=unlimited
RESEARCH_PIPELINE_ENABLE_PEER_REVIEW=false
RESEARCH_PIPELINE_PEER_REVIEW_MODE=final
RESEARCH_PIPELINE_MAX_PEER_REVIEW_REFINE_ATTEMPTS=unlimited
RESEARCH_PIPELINE_PEER_REVIEW_RECOVERY_MODE=optimize
RESEARCH_PIPELINE_PEER_REVIEW_STRICTNESS=top_conference
RESEARCH_PIPELINE_MAX_VENUE_CALIBRATION_REFINE_ATTEMPTS=unlimited
RESEARCH_PIPELINE_VENUE_CALIBRATION_RECOVERY_MODE=optimize
RESEARCH_PIPELINE_TARGET_VENUES=
RESEARCH_PIPELINE_TARGET_YEARS=
RESEARCH_PIPELINE_MIN_COMPARABLE_PAPERS=8
RESEARCH_PIPELINE_CALIBRATION_SEARCH_MODE=hybrid
RESEARCH_PIPELINE_VENUE_CALIBRATION_WORKSPACE_PATH=<project-root>/projects/default-research-project/research-pipeline-artifacts/research-venue-calibration
RESEARCH_PIPELINE_VENUE_CALIBRATION_OUTPUT_PATH=<project-root>/projects/default-research-project/research-pipeline-artifacts/research-venue-calibration/research-venue-calibration.md
RESEARCH_PIPELINE_PIPELINE_STATE_PATH=<project-root>/projects/default-research-project/pipeline_state.json
RESEARCH_PIPELINE_PEER_REVIEW_WORKSPACE_PATH=<project-root>/projects/default-research-project/research-pipeline-artifacts/research-context-peer-reviewer
RESEARCH_PIPELINE_PEER_REVIEW_OUTPUT_PATH=<project-root>/projects/default-research-project/research-pipeline-artifacts/research-context-peer-reviewer/research-context-peer-reviewer.md
RESEARCH_PIPELINE_ENABLE_PAPER_WRITING=false
RESEARCH_PIPELINE_PAPER_WORKSPACE_PATH=<project-root>/projects/default-research-project/paper-writing-artifacts
RESEARCH_PIPELINE_PAPER_WRITING_OUTPUT_PATH=<project-root>/projects/default-research-project/paper-writing-artifacts/paper-writing-pipeline-loop/paper-writing-pipeline-loop.md
RESEARCH_PIPELINE_PAPER_WRITING_LOOP_STATE_PATH=<project-root>/projects/default-research-project/paper-writing-artifacts/paper-writing-pipeline-loop/paper-writing-loop-state.json
RESEARCH_PIPELINE_PAPER_DIR=<project-root>/projects/default-research-project/paper
RESEARCH_PIPELINE_ALLOW_DOWNLOAD=true
RESEARCH_PIPELINE_ALLOW_ENV_SETUP=true
RESEARCH_PIPELINE_EXECUTE_ASSET_PREP=true
RESEARCH_PIPELINE_PARAMETERS=
RESEARCH_PIPELINE_PIPELINE_WORKSPACE_PATH=<project-root>/projects/default-research-project/research-pipeline-artifacts/research-skill-pipeline
RESEARCH_PIPELINE_PIPELINE_OUTPUT_PATH=<project-root>/projects/default-research-project/research-pipeline-artifacts/research-skill-pipeline/research-skill-pipeline.md
RESEARCH_PIPELINE_RESULT_ARTIFACTS=
RESEARCH_PIPELINE_HF_MIRROR_DOWNLOAD_SCRIPT=<project-root>/tools/hfd.sh
```

`RESEARCH_PIPELINE_PROJECTS_PATH` is a collection root only. Resolve the concrete project directory before all context/artifact paths: request `project_path`, then `RESEARCH_PIPELINE_PROJECT_PATH`, then `${RESEARCH_PIPELINE_PROJECTS_PATH}/${project_name}`, then an auto slug under `RESEARCH_PIPELINE_PROJECTS_PATH`. Never write `research-context.md` or `research-pipeline-artifacts/` directly into `RESEARCH_PIPELINE_PROJECTS_PATH`. If `.env` contains legacy root-level defaults such as `${RESEARCH_PIPELINE_PROJECTS_PATH}/research-context.md` or `${RESEARCH_PIPELINE_PROJECTS_PATH}/research-pipeline-artifacts`, treat them as stale and recompute from `project_path` unless the user explicitly passed those paths in the request.

Also accept common aliases: `DATASETS_DIR`, `PRETRAINED_WEIGHTS_DIR`, `CHECKPOINTS_DIR`, `PROJECTS_DIR`, `STATE_ROOT`, `HF_MIRROR_DOWNLOAD_SCRIPT`, `RESEARCH_PIPELINE_HF_MIRROR_DOWNLOAD_SCRIPT`, `RESEARCH_PIPELINE_HF_MIRROR_DOWNLOAD_TOOL`, and legacy `RESEARCH_PIPELINE_WORKSPACE_ROOT`. Request parameters override `.env`; for duplicated stage controls, prefer explicit request values, then `RESEARCH_PIPELINE_START_STAGE`/`RESEARCH_PIPELINE_END_STAGE`/`RESEARCH_PIPELINE_REFINE_MODE`, then the `RESEARCH_PIPELINE_DEFAULT_*` values. For peer review controls, prefer explicit request values, then `RESEARCH_PIPELINE_ENABLE_PEER_REVIEW` / `RESEARCH_PIPELINE_PEER_REVIEW_MODE` / `RESEARCH_PIPELINE_MAX_PEER_REVIEW_REFINE_ATTEMPTS` / `RESEARCH_PIPELINE_PEER_REVIEW_RECOVERY_MODE`, then defaults above. For venue-calibration controls, prefer explicit request values, then `RESEARCH_PIPELINE_TARGET_VENUES` / `RESEARCH_PIPELINE_TARGET_YEARS` / `RESEARCH_PIPELINE_MIN_COMPARABLE_PAPERS` / `RESEARCH_PIPELINE_CALIBRATION_SEARCH_MODE` / `RESEARCH_PIPELINE_MAX_VENUE_CALIBRATION_REFINE_ATTEMPTS` / `RESEARCH_PIPELINE_VENUE_CALIBRATION_RECOVERY_MODE`, then defaults above. For pipeline state controls, prefer explicit `pipeline_state_path`, then `RESEARCH_PIPELINE_PIPELINE_STATE_PATH`, then `<project_path>/pipeline_state.json`; the state file must live in the concrete project directory by default, not under the global skills directory or collection root. For paper-writing controls, prefer explicit request values, then `RESEARCH_PIPELINE_ENABLE_PAPER_WRITING` / `RESEARCH_PIPELINE_PAPER_WORKSPACE_PATH` / `RESEARCH_PIPELINE_PAPER_WRITING_OUTPUT_PATH` / `RESEARCH_PIPELINE_PAPER_WRITING_LOOP_STATE_PATH` / `RESEARCH_PIPELINE_PAPER_DIR`, then defaults above. Treat `end_stage: paper-writing-pipeline-loop` and legacy `end_stage: paper-writing-pipeline` as `enable_paper_writing: true` and run the research core through `research-conclusion-synthesizer` unless `start_stage` is explicitly a paper-writing stage against an existing context. Treat a missing, empty, `unlimited`, `none`, or `0` peer-review or venue-calibration refine limit as no cap: keep optimizing/refining until the corresponding gate passes or a stage reaches an unrecoverable blocker.

Venue calibration is mandatory for every research project and is a strong A-class/top-tier readiness gate, not just a comparable-paper search stage. Run the binding `research-venue-calibration` gate after `research-conclusion-synthesizer` and before `research-context-peer-reviewer` or paper writing, so it judges the completed evidence package. An optional early comparable-paper calibration may be run after topic selection as advisory input for benchmark discovery, but an early advisory fail must not stop benchmark discovery or count as the final readiness gate. If the final readiness gate fails, the pipeline may use its optimization targets to continue research work, but it must not mark venue calibration, peer review, or paper writing as passed until a later final recalibration passes.

When passing asset paths to `research-experiment-decomposer`, keep the HFD script path separate from HFD asset save roots:

- `hf_mirror_download_script`: path to the downloader script only, defaulting to `RESEARCH_PIPELINE_HF_MIRROR_DOWNLOAD_SCRIPT`, `HF_MIRROR_DOWNLOAD_SCRIPT`, or `${PROJECT_ROOT}/tools/hfd.sh`.
- `dataset_root`: reusable dataset save root, defaulting to `RESEARCH_PIPELINE_DATASETS_PATH` or `DATASETS_DIR` (normally `${PROJECT_ROOT}/datasets`).
- `pretrained_model_root`: reusable model/checkpoint save root, defaulting to `RESEARCH_PIPELINE_PRETRAINED_MODEL_PATH`, `PRETRAINED_WEIGHTS_DIR`, or `CHECKPOINTS_DIR` (normally `${PROJECT_ROOT}/pretrained_weights`).

Do not let child stages infer HFD `--local-dir` from the HFD script directory, skill workspace, pipeline artifact directory, project directory, or current working directory. If a dataset/model repo needs staging, pass enough information for `research-experiment-decomposer` to save datasets under `dataset_root` and models/checkpoints under `pretrained_model_root`, using a stable repo-derived subdirectory such as `<repo_id with "/" replaced by "--">` unless an explicit asset path or existing canonical path is provided.

Pass resolved project/codebase/dataset/model/HF script paths to child stages through their free-form `parameters` when relevant. For `research-experiment-decomposer`, include `project_path`, `codebase_root` defaulting to `<project_path>/codebases`, the `dataset_root` and `pretrained_model_root` described above, `allow_download` defaulting to `RESEARCH_PIPELINE_ALLOW_DOWNLOAD=true`, `allow_env_setup` defaulting to `RESEARCH_PIPELINE_ALLOW_ENV_SETUP=true`, and `execute_asset_prep` defaulting to `RESEARCH_PIPELINE_EXECUTE_ASSET_PREP=true`. If an env-derived HF script path points to legacy `hf-fast.sh` or `hf_fast.py`, treat it as stale and recompute `${PROJECT_ROOT}/tools/hfd.sh` unless the user explicitly passed that legacy path. If neither `project_path` nor `RESEARCH_PIPELINE_PROJECTS_PATH` can be resolved, stop and ask for a project path instead of writing into the process current directory.

Hugging Face asset staging is owned by `research-experiment-decomposer` unless the user explicitly asks the controller to pre-stage assets. The controller must pass the resolved `hfd.sh` script path plus the shared dataset/model save roots, and must not use direct Hub downloads as an implicit fallback. If it pre-stages HF assets, it follows the same HFD/blocker rule and saves datasets under `dataset_root` and models/checkpoints under `pretrained_model_root`.

HF asset rule: before any HF/HFD download, check whether the local dataset/model is complete and readable; if not, resume with `hfd.sh` in the same stable directory and launch it with the `screen` CLI, e.g. `screen -dmS <session_name> bash -lc '<hfd...>'`. Do not stop or mark a HF asset blocked only because the download is slow or still running; only concrete non-time failures such as gated access, 404, no disk, repeated corruption, broken tooling, or user-disallowed downloads are blockers.

Long-running execution rule: the controller must require screen-managed execution for research runs that may outlive the current shell or network session. When passing parameters to `research-experiment-decomposer` or `research-claim-verifier`, include enough instruction to launch benchmark execution, model inference, baseline/ablation/model-scale validation, efficiency measurement, large downloads, and long analysis jobs with `screen -dmS <safe_session_name> bash -lc 'cd <cwd> && <command> > <log_path> 2>&1'`. The child stage report must record session name, cwd, exact command, log path, expected outputs, and resume/inspect commands. A running screen session with growing logs is progress, not a blocker.

## Functions

- Read `.env` defaults, then initialize or read the shared Research Context.
- Treat the user's direct request as the first-stage input for `research-direction-scoper`.
- Execute the pipeline stages in order, using the corresponding skill instructions for each stage.
- Run `research-formulation-reframer` after benchmark discovery and before method candidate generation. Treat it as a conditional non-core stage: when the request, topic, benchmark, or upstream context names a seed/strong baseline method to reinterpret, asks for first-principles reformulation, asks for He/Kaiming-style idea discovery, or suggests that the strongest idea may come from a cleaner formulation rather than module additions, it should produce an active reframing handoff; otherwise it should write `Gate Status: pass` with `Reframing Status: skipped` and the pipeline should continue normally.
- Run `research-idea-explorer` after hypothesis formulation and before experiment decomposition so each selected or refined idea has a mechanism probe plan, minimum evidence thresholds, and an explicit proceed/repair/pivot decision before expensive environment setup or benchmark smoke tests.
- Run `research-training-feasibility-planner` after idea exploration and before experiment decomposition when the selected or refined idea may require training, fine-tuning, data construction, or other expensive optimization, or when proxy/smoke evidence could bypass the core trained mechanism.
- On a failed gate, record `why_fail`, then automatically rerun the same stage in `refine_mode` until it passes, reaches an explicit finite `max_refine_attempts`, or proves an unrecoverable blocker.
- After the requested research end stage, invoke `research-venue-calibration` as the binding non-core readiness gate before any final peer review or paper writing. If it fails, convert its optimization targets into executable stage work, rerun from the earliest affected owner through the original research end stage, then recalibrate.
- When peer review is enabled, invoke `research-context-peer-reviewer` only after the latest final `research-venue-calibration` gate passes; if peer review fails, convert the reviewer's refinement and research optimization targets into executable stage work, rerun from the earliest affected stage through the original research end stage, then rerun final venue calibration before reviewing again.
- Optionally invoke `research-venue-calibration` after `research-topic-selector` only as advisory accepted-paper calibration for benchmark discovery. Do not treat this early advisory run as the final A-class/top-tier readiness gate.
- When paper writing is enabled, invoke `paper-writing-pipeline-loop` after the requested research stages and after the final peer-review gate if peer review is enabled.
- Resume from an incomplete stage using `Artifact Index` and existing per-skill outputs.
- Preserve one-skill-one-core-section ownership in the shared context.
- Write a pipeline report without taking ownership of any research core section.

## Execution Rules

- Before each stage, read that stage's `SKILL.md`. Prefer the native Codex skill path `$CODEX_HOME/skills/<stage>/SKILL.md` (with `$CODEX_HOME` defaulting to `~/.codex`); if missing, use sibling `../<stage>/SKILL.md`.
- This pipeline skill owns no research core section. It may write only its pipeline report and orchestration notes; research core sections must be updated by the corresponding stage workflow.
- `paper-writing-pipeline-loop` is a non-core artifact phase. It wraps `paper-writing-pipeline`, reads `research_context_path`, the supplied `Artifact Index`, upstream output files, and any explicit paper inputs as read-only source material, and runs final paper venue alignment. It must not initialize, rewrite, append to, or otherwise update the shared Research Context.
- `research-venue-calibration` is a non-core support stage. It may write only its own report, auxiliary search artifacts under its workspace, and its own Artifact Index/Stage Log/Open Questions entries. It must not rewrite Direction, Problem, Topic, Benchmark, Method Candidates, Hypothesis, Experiment Plan, Claim Verification, Qualitative Evidence, or Final Conclusion.
- `research-formulation-reframer` is a conditional non-core support stage. It may write only its own report, auxiliary source notes/search artifacts under its workspace, and its own Artifact Index/Stage Log/Open Questions/Evidence entries. It must not rewrite Direction, Problem, Topic, Benchmark, Method Candidates, Hypothesis, Experiment Plan, Claim Verification, Qualitative Evidence, or Final Conclusion. Its handoff should be read by `research-method-candidate-generator` when present. If its report says `Reframing Status: skipped`, treat the stage as passed and do not require a formulation mismatch.
- `research-idea-explorer` is a non-core mechanism-readiness gate. It may write only its own report, auxiliary probe artifacts under its workspace, and its own Artifact Index/Stage Log/Open Questions/Evidence entries. It must not rewrite Method Candidates, Hypothesis, Experiment Plan, or Claim Verification.
- `research-training-feasibility-planner` is a non-core training-readiness gate. It may write only its own report, auxiliary planning/probe artifacts under its workspace, and its own Artifact Index/Stage Log/Open Questions/Evidence entries. It must not rewrite Method Candidates, Hypothesis, Experiment Plan, or Claim Verification.
- Resolve a concrete `project_path` before running stages. Treat `RESEARCH_PIPELINE_PROJECTS_PATH` only as the parent folder for many projects; do not write shared context or artifacts directly into it.
- Pass the same `research_context_path` to every stage. If it is omitted, use `RESEARCH_PIPELINE_CONTEXT_PATH` from `.env`; if that is missing, create or use `<project_path>/research-context.md`. Do not fall back to the current working directory root.
- Prefer request `direct_request`; if absent, use `RESEARCH_PIPELINE_DIRECT_REQUEST`; if still absent, use `entry_request_path` or `RESEARCH_PIPELINE_ENTRY_REQUEST_PATH` as a legacy fallback.
- For `research-direction-scoper`, convert `direct_request` into the stage's Direct Request content without requiring a separate markdown request file.
- Use per-stage defaults unless overridden:
  - `skill_workspace_path`: `RESEARCH_PIPELINE_ARTIFACT_ROOT/<stage>/` when available, else `<project_path>/research-pipeline-artifacts/<stage>/`. `RESEARCH_PIPELINE_WORKSPACE_ROOT` is accepted only as a legacy alias.
  - `stage_output_path`: `<skill_workspace_path>/<stage>.md`
- Use venue-calibration defaults unless overridden:
  - `venue_calibration_workspace_path`: request value, else `RESEARCH_PIPELINE_VENUE_CALIBRATION_WORKSPACE_PATH`, else `<project_path>/research-pipeline-artifacts/research-venue-calibration/`
  - `venue_calibration_output_path`: request value, else `RESEARCH_PIPELINE_VENUE_CALIBRATION_OUTPUT_PATH`, else `<venue_calibration_workspace_path>/research-venue-calibration.md`
- Use pipeline defaults unless overridden:
  - `pipeline_artifact_dir`: request value, else `pipeline_workspace_path`, else `RESEARCH_PIPELINE_PIPELINE_WORKSPACE_PATH`, else `RESEARCH_PIPELINE_ARTIFACT_ROOT/research-skill-pipeline/`, else `<project_path>/research-pipeline-artifacts/research-skill-pipeline/`
  - `pipeline_output_path`: request value, else `RESEARCH_PIPELINE_PIPELINE_OUTPUT_PATH`, else `<pipeline_artifact_dir>/research-skill-pipeline.md`
  - `pipeline_state_path`: request value, else `RESEARCH_PIPELINE_PIPELINE_STATE_PATH`, else `<project_path>/pipeline_state.json`
- Use paper-writing defaults unless overridden:
  - `paper_workspace_path`: request value, else `RESEARCH_PIPELINE_PAPER_WORKSPACE_PATH`, else `<project_path>/paper-writing-artifacts/`
  - `paper_dir`: request value, else `RESEARCH_PIPELINE_PAPER_DIR`, else `<project_path>/paper/`
  - `paper_writing_skill_workspace_path`: `<paper_workspace_path>/paper-writing-pipeline-loop/`
  - `paper_writing_output_path`: request value, else `RESEARCH_PIPELINE_PAPER_WRITING_OUTPUT_PATH`, else `<paper_writing_skill_workspace_path>/paper-writing-pipeline-loop.md`
  - `paper_writing_loop_state_path`: request value, else `RESEARCH_PIPELINE_PAPER_WRITING_LOOP_STATE_PATH`, else `<paper_writing_skill_workspace_path>/paper-writing-loop-state.json`
- Each stage must update only its owned core section and its own `Artifact Index` entry.
- The paper-writing phase must write only under `paper_workspace_path`, `paper_dir`, explicit output directories, and its own output file. It must not update any shared context section or research stage output.
- After each stage, inspect its gate status, `why_fail`, and blocking questions from the independent output file and shared context update.
- Do not run `research-experiment-decomposer` for a new or refined method/hypothesis until `research-idea-explorer` has produced a `proceed_to_experiment`, `needs_mechanism_probe`, `revise_method`, or `blocked` decision. If it returns `needs_mechanism_probe`, pass its concrete probe targets to `research-training-feasibility-planner` first when training may be required, otherwise pass them to `research-experiment-decomposer` before full benchmark execution. If it returns `revise_method`, rerun `research-method-candidate-generator` and `research-hypothesis-formulator`. If it returns `blocked`, record the missing inputs and do not silently substitute a benchmark smoke test.
- Treat `research-idea-explorer` pass/proceed decisions as invalid when the `Probe Decision Audit` uses OR-style aggregation, omits required metrics, or marks a mechanism probe `pass` while any required metric/check/control is `fail`, `unknown`, missing, or unevaluated. Route missing evidence back to `research-idea-explorer`/`research-experiment-decomposer` as a mechanism probe target; route contradicted evidence to method or hypothesis refinement.
- Do not run `research-experiment-decomposer` for a training-required or potentially training-required idea until `research-training-feasibility-planner` has produced `train_now`, `train_after_probe`, `proxy_only_debug`, `do_not_train_pivot`, or `blocked_by_budget`. If it returns `train_now` or `train_after_probe`, pass the minimal training plan, resource constraints, success thresholds, early-stop criteria, and proxy boundary to `research-experiment-decomposer`. If it returns `proxy_only_debug`, mark proxy evidence as plumbing/debug only and do not let it support a trained-candidate claim. If it returns `do_not_train_pivot`, rerun `research-formulation-reframer` first when the training-feasibility report identifies an overcomplete, misframed, or too-indirect seed formulation; otherwise rerun `research-method-candidate-generator` and `research-hypothesis-formulator`. If it returns `blocked_by_budget`, record the concrete resource or data blocker.
- If a stage gate fails, do controller-level recovery: summarize why it failed, rerun the same stage with `refine_mode: true`, `reason: <why_fail>`, the same `research_context_path`, the same stage workspace/output path, and the original parameters plus any missing-input hints from the failed output.
- Default to unlimited automatic refine attempts per failed stage (`max_refine_attempts: unlimited`). If a refined run passes, continue the pipeline. Stop only if an explicit finite `max_refine_attempts` was reached, the stage proves an unrecoverable blocker, or the user explicitly scopes the run to stop after one pass; then report the original failure, refinement attempts, and the remaining blocker.
- If `research-claim-verifier` is reached without result artifacts, still invoke it. It must first try claim-sufficient verification experiments when runnable inputs and resources exist; smoke/debug/subset runs cannot pass the gate for a broader claim. Do not invoke `research-conclusion-synthesizer` unless claim verification passes with evidence whose scope matches the claim, or explicitly returns a supported partial/subset conclusion.
- When `research-claim-verifier` launches long verification work, treat an active screen session plus recorded log/output paths as an in-progress execution state. Inspect logs and outputs before rerunning; do not duplicate a long job only because the interactive shell disconnected or the previous controller turn ended.
- Always run the binding `research-venue-calibration` gate after the requested research end stage and before final peer review or paper writing. If it returns `fail` because calibration evidence is unavailable, stop with `venue_calibration_failed`. If it returns `fail` because the completed project is below the calibrated A-class readiness bar, record `venue_calibration_failed`, parse its optimization targets, rerun the needed research-optimization stages, and then rerun final venue calibration; do not allow final peer review or paper writing to pass until a later final `research-venue-calibration` rerun returns `pass`. If any executable optimization target remains and no unrecoverable blocker is recorded, the controller must not produce a final answer or stop at a summary; it must continue from the earliest executable owner stage. Do not treat `partial` calibration evidence or an early advisory calibration as a passed readiness gate.
- If `research-qualitative-evidence-visualizer` is reached after claim verification, run it before `research-conclusion-synthesizer` when sample-level predictions, images, token maps, score maps, attention maps, or other mechanism-level artifacts are available. If only aggregate metrics exist, let this stage fail with a concrete request for qualitative artifact logging rather than silently skipping mechanism visualization.
- Do not invoke `paper-writing-pipeline-loop` unless all requested research stages pass and, when final peer review is enabled, the peer-review gate passes. If `start_stage` is `paper-writing-pipeline-loop`, legacy `paper-writing-pipeline`, or another `paper-writing-*` stage, require an existing `research_context_path` or explicit paper/research inputs; do not synthesize missing research context.
- When invoking `paper-writing-pipeline-loop`, pass `research_context_path`, `project_path`, `paper_workspace_path`, `paper_dir`, `skill_workspace_path: <paper_writing_skill_workspace_path>`, `stage_output_path: <paper_writing_output_path>`, `loop_state_path: <paper_writing_loop_state_path>`, and the original free-form `parameters`. Also pass a short list of upstream output files from the shared `Artifact Index` when available.
- In `refine_mode`, run only `start_stage` through `end_stage`; each stage may refine only its own core section, output file, and Artifact Index entry.

## Top-Conference Peer Review Gate

Peer review is optional but recommended. Enable it with `enable_peer_review: true` or `RESEARCH_PIPELINE_ENABLE_PEER_REVIEW=true`.

Modes:

- `final`: run `research-context-peer-reviewer` once after the requested research end stage and a passing final `research-venue-calibration` gate.
- `after_each_stage`: optionally run the reviewer after each completed stage with `review_scope: after_stage`, and always run a final review only after a passing final `research-venue-calibration` gate.
- `disabled`: do not run peer review even if the skill is present.

Peer review owns no research core section. Its job is to act as a skeptical top-conference acceptance reviewer, judge whether the whole work reaches at least weak accept, identify fatal flaws or major weaknesses, and output controller-ready refinement targets. It must not directly edit Direction, Problem, Topic, Benchmark, Method Candidates, Hypothesis, Experiment Plan, Claim Verification, or Final Conclusion.

Peer review must read the `research-venue-calibration` report and cite its accepted-paper standards in the review. If venue calibration has `Gate Status: fail` or `A-Class Readiness Verdict: fail`, peer review must fail and must not return an accept-style verdict by narrowing the claim to a method-study. Major weaknesses should be grounded in calibrated gaps such as benchmark coverage, official baselines, model scale, ablation/mechanism evidence, efficiency measurement, statistical reliability, or artifact expectations observed in comparable accepted papers. If no calibration report exists, peer review must fail with `venue_calibration_required` instead of returning an accept-style verdict.

The peer-review gate is not just an overclaiming check. The reviewer must fail `borderline`, `weak reject`, and `strong reject` assessments. It passes only when the reviewer returns `gate_status: pass` with `overall_assessment` of `weak accept`, `accept`, or `strong accept`.

Use peer-review defaults unless overridden:

- `peer_review_artifact_dir`: request value, else `RESEARCH_PIPELINE_PEER_REVIEW_WORKSPACE_PATH`, else `RESEARCH_PIPELINE_ARTIFACT_ROOT/research-context-peer-reviewer/`, else `<project_path>/research-pipeline-artifacts/research-context-peer-reviewer/`
- `peer_review_output_path`: request value, else `RESEARCH_PIPELINE_PEER_REVIEW_OUTPUT_PATH`, else `<peer_review_artifact_dir>/research-context-peer-reviewer.md`
- `review_scope`: `final_review` for final mode, `after_stage` for after-stage mode, and `targeted_review` when re-reviewing after a peer-review-triggered refine.
- `venue_calibration_path`: resolved mandatory calibration report path.

## Peer-Review-Driven Research Optimization

Default behavior is `peer_review_recovery_mode: optimize`. In this mode, a failed top-conference review must trigger real research optimization when the review asks for missing assets, baselines, ablations, experiments, implementation changes, statistical checks, result analysis, or when the original idea/hypothesis is not supported by evidence. Do not stop at `needs_results` merely because the current context lacks results, and do not stop at `gate_failed` merely because the starting idea failed; first attempt the executable recovery path through the owning stages.

Interpret reviewer output as follows:

- `Research Optimization Targets` are preferred when present. Parse each target's `Action Type`, `Execution Owner`, `Required Assets/Inputs`, `Concrete Work To Execute`, `Expected Artifacts`, and `Acceptance Condition`.
- If `Research Optimization Targets` are absent, infer action types from `Refinement Targets`, fatal flaws, major weaknesses, and missing evidence.
- Treat action types `formulation_reframing`, `idea_refinement`, `idea_exploration`, `mechanism_probe`, `training_feasibility`, `training_plan`, `training_execution`, `fine_tuning_execution`, `data_construction`, `hypothesis_reformulation`, `asset_prep`, `environment_setup`, `implementation_change`, `experiment_execution`, `baseline_execution`, `official_baseline_execution`, `ablation_execution`, `benchmark_expansion`, `model_scaling_validation`, `efficiency_measurement`, `mechanism_visualization`, `artifact_release`, `result_analysis`, and `statistical_validation` as executable optimization targets, not text-only refinements.
- Treat `claim_narrowing` and `paper_rewrite` as text/refinement targets that may run only after executable result-producing targets have been attempted or proven impossible.

Idea-failure recovery:

- If peer review or claim verification shows that the user's original idea, mechanism, or hypothesis does not work, treat this as a recoverable research signal, not as a terminal blocker.
- Use dual-grounded refinement after experimental failure: the next idea must be driven by both the local failure evidence and a targeted literature/prior-work diagnosis of why that failure may occur. A pipeline-owned explanation such as "the controller probably failed because..." is insufficient unless it is tied to result artifacts, ablations, qualitative cases, or cited/traceable literature.
- Before method-candidate refinement, decide whether the failure exposes a seed-method formulation mismatch: the stated mechanism, optimized proxy/interface, or actual information path is misframed. If so, rerun `research-formulation-reframer` in refine mode first and pass its handoff to `research-method-candidate-generator`. Otherwise rerun `research-method-candidate-generator` directly in refine mode to generate a revised method idea, pivot, or diagnostic framing that is consistent with the negative evidence and targeted literature repair. Unless explicitly non-negotiable, the user's original mechanism is a seed, not a constraint, and may be replaced if evidence demands it. Then rerun `research-hypothesis-formulator`, `research-idea-explorer`, `research-training-feasibility-planner` when training may be required, `research-experiment-decomposer` if new execution is needed, `research-claim-verifier`, `research-qualitative-evidence-visualizer` when applicable, and `research-conclusion-synthesizer`.
- If `research-claim-verifier` did not produce `Failure Analysis For Refinement` and `Targeted Literature Repair Needed`, rerun or supplement claim verification/result analysis before method refinement unless the failure was purely an external execution blocker.
- If the existing literature search is stale or too generic for the observed failure mode, require the method-candidate stage to run a targeted literature pass using the failed mechanism, stronger baseline, benchmark, and metric as search keys. Record queries, sources, and what each source changes about the next idea.
- If an ablation or baseline already logged in existing result artifacts verifies the refined idea, `research-claim-verifier` may audit those existing artifacts instead of launching new experiments, but it must explicitly record the evidence path and why no new run is needed.
- Do not proceed to paper writing after idea refinement unless the targeted peer-review gate reaches at least weak accept.

Execution routing:

- Benchmark scope, dataset/model access, evaluator choice, or benchmark mismatch -> rerun `research-benchmark-discoverer`, then `research-experiment-decomposer`.
- Venue-calibrated gap in accepted-paper standards -> rerun the earliest owner identified by `research-venue-calibration` or `research-context-peer-reviewer`; do not downgrade to claim narrowing until executable gap-closing work is attempted or proven impossible.
- Original idea/hypothesis fails, method mechanism is disproven, an ablation shows a simpler variant is stronger, or the strongest opportunity appears to be a formulation mismatch in a seed method -> rerun `research-formulation-reframer` when a seed/strong baseline formulation exists, then `research-method-candidate-generator`, `research-hypothesis-formulator`, `research-idea-explorer`, and `research-training-feasibility-planner` when training may be required; rerun `research-experiment-decomposer` only if the refined idea, mechanism probes, or minimal training plan require new code/assets/runs.
- Missing code, method weakness, missing baseline implementation, or missing ablation implementation -> rerun `research-method-candidate-generator`, then `research-experiment-decomposer`.
- Missing idea-level mechanism evidence, no cheap diagnostic plan, unclear go/repair/pivot threshold, premature benchmark smoke testing, or a mechanism-probe pass based on only one successful metric while other required metrics failed/unknown/missing -> rerun `research-idea-explorer`; if it emits concrete probe targets and training may be required, continue to `research-training-feasibility-planner`, otherwise continue to `research-experiment-decomposer` with those targets when they require assets/code.
- Missing training/fine-tuning decision, cost-benefit assessment, compute/data budget, minimal training probe, early-stop criteria, or trained-vs-proxy evidence boundary -> rerun `research-training-feasibility-planner`; if it emits `train_now` or `train_after_probe`, continue to `research-experiment-decomposer` with the minimal training plan and resource constraints.
- Missing official prior-code baselines -> rerun `research-experiment-decomposer` with `official_baseline_execution` targets, then `research-claim-verifier`.
- Missing model/backbone/system scale expected by calibrated papers -> rerun `research-benchmark-discoverer` and `research-experiment-decomposer`, then `research-claim-verifier`.
- Missing efficiency measurements expected by calibrated papers -> rerun `research-experiment-decomposer` and `research-claim-verifier` with `efficiency_measurement` targets.
- Missing assets, environment, runnable commands, baselines, ablations, repetitions, or benchmark execution -> rerun `research-experiment-decomposer` with `allow_download`, `allow_env_setup`, `allow_pip_install`, and `execute_asset_prep` enabled unless explicitly disabled.
- Missing, underpowered, unfair, or unanalyzed results -> rerun `research-claim-verifier`; if runnable assets exist, it must attempt claim-sufficient experiments before failing.
- Missing mechanism visualizations, untraceable qualitative examples, or no sample-level artifacts for paper-ready qualitative evidence -> rerun `research-claim-verifier` with qualitative artifact logging, then run `research-qualitative-evidence-visualizer`.
- Scope or final-claim mismatch after new results -> rerun `research-conclusion-synthesizer`.

Optimization loop rules:

1. Read `Earliest Refine Stage`, `Continue From`, `Refinement Targets`, and `Research Optimization Targets` from the peer-review output.
2. If the output does not identify an `earliest_refine_stage`, infer the earliest owner from optimization targets. If none can be inferred, stop with `gate_failed` and report the blocking review.
3. Rerun stages from the earliest affected stage through the resolved research end stage, passing `refine_mode: true`, `reason: <peer review failure summary plus optimization targets>`, the same `research_context_path`, and the same per-stage workspace/output paths.
4. When executable optimization targets exist, pass them explicitly through `parameters` to the relevant stages, along with project paths, dataset/model roots, HFD script path, execution flags, and the requirement to use screen-managed execution for long runs. For `idea_refinement` or `hypothesis_reformulation`, pass the negative evidence, failed assumption, stronger ablations, acceptance condition, `Failure Analysis For Refinement`, and `Targeted Literature Repair Needed` for the refined idea. The goal is to improve the actual research direction and evidence artifacts, not merely improve prose.
   - For `formulation_reframing`, include the seed method, stated mechanism, optimized proxy/interface, actual information path, failed assumption, negative evidence, preserved lineage anchors, and required controls. Route to `research-formulation-reframer` before method generation when those fields are available.
   - For `idea_refinement`, include `core_idea_is_seed_not_constraint: true` and `targeted_failure_literature_search: true` unless the user explicitly forbids changing the idea or forbids literature search. Require substantive new candidates or pivots when the current method fails to exceed SOTA/strong baselines.
   - Require the resulting method-candidate report to show how the recommended candidate follows from both experimental failure analysis and literature/prior-work diagnosis.
5. Treat all downstream stages from the earliest affected stage as potentially stale and regenerate their owned core sections and output files.
6. Run `research-context-peer-reviewer` again with `review_scope: targeted_review`, `reason: <previous review failure summary>`, and `previous_review_path: <peer_review_output_path>`.
7. Continue this review-optimize-rerun loop until the review gate passes. Stop only if an explicit finite `max_peer_review_refine_attempts` was reached, a stage fails after its allowed controller-level recovery, or optimization is blocked by an unrecoverable external dependency.

Unrecoverable optimization blockers:

- Stop with `needs_results` or `research_optimization_blocked` only after at least one appropriate execution owner has attempted or concretely planned the missing work and recorded why it cannot proceed.
- Do not mark an idea/hypothesis failure as unrecoverable until `research-method-candidate-generator` and `research-hypothesis-formulator` have attempted a refinement or pivot grounded in both the negative evidence and targeted literature/prior-work diagnosis. If literature search is unavailable, record the concrete reason and the local-only risk. If that refined idea still fails the targeted peer review, report the refined failure and next research owner rather than implying the controller never attempted recovery.
- Failure to exceed SOTA/strong baselines is not itself an unrecoverable blocker when refine attempts are unlimited; it is an `idea_refinement` plus `experiment_execution` optimization target.
- Valid blockers include unavailable credentials/license, insufficient storage or GPU memory/time, broken upstream repository, required private data, or a user-disallowed download/env setup.
- The pipeline report must record attempted commands, asset paths, logs, missing resources, and the exact next command or resource needed. Do not silently downgrade the claim or proceed to paper writing after an executable optimization blocker.

If `peer_review_recovery_mode: refine_only`, use the older text-refinement behavior: rerun from `earliest_refine_stage` through the research end stage without forcing asset prep or experiment execution. If `disabled`, do not recover from failed peer review.

When final peer review fails in any recovery mode:

1. Read `Earliest Refine Stage`, `Continue From`, `Refinement Targets`, and `Research Optimization Targets` from the peer-review output.
2. If the output does not identify an `earliest_refine_stage`, infer it from optimization target execution owners in optimize mode. If no earliest stage can be inferred, stop with `gate_failed` and report the blocking review.
3. Rerun stages from `earliest_refine_stage` through the resolved research end stage, passing `refine_mode: true`, `reason: <peer review failure summary>`, the same `research_context_path`, and the same per-stage workspace/output paths. In optimize mode, include parsed optimization targets and execution flags in `parameters`.
4. Treat all downstream stages from `earliest_refine_stage` as potentially stale and regenerate their owned core sections and output files.
5. Run `research-context-peer-reviewer` again with `review_scope: targeted_review`, `reason: <previous review failure summary>`, and `previous_review_path: <peer_review_output_path>`.
6. Continue this review-optimize/refine-rerun loop until the review gate passes. Stop only if an explicit finite `max_peer_review_refine_attempts` was provided and reached, if a stage gate still fails after its own allowed controller-level recovery, or if the reviewer reports or the execution stages prove an unrecoverable blocker.

The pipeline gate passes only when requested stages pass, the latest final venue calibration passes, if enabled the final peer-review gate passes at the weak-accept-or-better acceptance bar, and if enabled the paper-writing phase writes a traceable output report. A paper-writing failure does not permit rewriting the shared Research Context; report the paper blockers in the pipeline report and the paper-writing output file.

Because venue calibration is mandatory and now owns the strong A-class readiness gate, the pipeline cannot mark final peer review or paper writing as passed unless the latest `research-venue-calibration` report has `Gate Status: pass` and `A-Class Readiness Verdict: pass`. A missing report stops with `venue_calibration_required`; a failed readiness report records `venue_calibration_failed` and must trigger executable research optimization or stop, but it cannot be bypassed by claim narrowing or draft-only paper writing.

## Venue-Calibration Recovery Loop

Venue calibration has its own recovery loop, independent of peer-review refinement:

1. On `research-venue-calibration` fail, parse `Venue-Calibrated Optimization Targets`.
2. Infer `earliest_refine_stage` from the earliest executable target owner. Common mappings:
   - benchmark coverage, dataset/evaluator mismatch, second-backbone scope -> `research-benchmark-discoverer`
   - asset preparation, environment setup, runnable command gaps -> `research-experiment-decomposer`
   - seed-method formulation mismatch, overcomplete proxy/interface, or mechanism-vs-objective mismatch -> `research-formulation-reframer`
   - idea-level mechanism evidence gaps, missing diagnostic probes, premature smoke-test-only validation -> `research-idea-explorer`
   - missing training feasibility, compute/data budget, minimal training plan, or trained-vs-proxy boundary -> `research-training-feasibility-planner`
   - baseline, experiment, ablation, efficiency, statistics, result analysis -> `research-claim-verifier`
   - real-image/token-map mechanism gaps -> `research-qualitative-evidence-visualizer`
   - claim/evidence scope mismatch after new evidence -> `research-conclusion-synthesizer`
3. Rerun from `earliest_refine_stage` through `research-conclusion-synthesizer`, passing `refine_mode: true`, the venue failure summary, the optimization targets, project paths, dataset/model roots, HFD script path, and execution flags.
   - For seed-method formulation, mechanism-vs-proxy, or minimal-reparameterization failures, route through `research-formulation-reframer` first and pass the active reframing handoff downstream. For method, mechanism, novelty, or claim-superiority failures, also pass `targeted_failure_literature_search: true` and require the refined method/hypothesis to cite or record literature/prior-work anchors for the failure diagnosis.
4. Rerun final `research-venue-calibration`.
5. Continue until venue calibration passes, an explicit finite `max_venue_calibration_refine_attempts` is reached, `venue_calibration_recovery_mode: disabled`, or an unrecoverable blocker is recorded.

Workload size, expected runtime, or "more experiments are needed" is not an unrecoverable blocker. Valid blockers include gated/private data, unavailable credentials, insufficient disk/GPU memory after attempted mitigation, repeated download corruption, broken upstream code after attempted repair, or an explicit user stop.

## Machine-Readable Pipeline State

The controller must write a JSON state file at `pipeline_state_path` after every gate, after every optimization attempt, and before any user-visible final response. The default location is `<project_path>/pipeline_state.json` so the state travels with the concrete project.

Required fields:

```json
{
  "project_path": "<absolute project path>",
  "research_context_path": "<absolute context path>",
  "pipeline_output_path": "<absolute report path>",
  "latest_gate": "research-venue-calibration",
  "gate_status": "fail",
  "venue_calibration": "fail",
  "venue_calibration_evidence_status": "complete",
  "a_class_readiness_verdict": "fail",
  "earliest_refine_stage": "research-experiment-decomposer",
  "remaining_optimization_targets": [],
  "attempt_counters": {
    "venue_calibration": 1,
    "peer_review": 0
  },
  "can_continue": true,
  "blocker": null,
  "next_stage": "research-experiment-decomposer",
  "updated_at": "ISO-8601 timestamp"
}
```

Before finalizing, read `pipeline_state_path`. If `can_continue` is `true`, `gate_status` is `fail`, and `blocker` is `null`, do not final. Continue the recovery loop from `next_stage`. A final response is allowed only when `can_continue` is `false` because the pipeline passed, the user explicitly stopped, a finite attempt cap was reached, or a concrete unrecoverable blocker is recorded.

## Paper Writing Phase

Paper writing is optional. Enable it with `enable_paper_writing: true`, `RESEARCH_PIPELINE_ENABLE_PAPER_WRITING=true`, `end_stage: paper-writing-pipeline-loop`, or legacy `end_stage: paper-writing-pipeline`.

The controller invokes `paper-writing-pipeline-loop` as a non-core artifact phase:

1. Ensure requested research stages passed.
2. Ensure the latest final `research-venue-calibration` gate passed.
3. If `enable_peer_review=true` and `peer_review_mode` requires a final gate, ensure the final peer-review gate passed.
4. Read `../paper-writing-pipeline-loop/SKILL.md`; that wrapper will read `../paper-writing-pipeline/SKILL.md` and `../paper-writing-venue-calibration/SKILL.md`.
5. Pass the shared `research_context_path` as read-only input.
6. Pass upstream output files from the shared `Artifact Index` when available.
7. Pass `paper_workspace_path`, `paper_dir`, `skill_workspace_path`, `stage_output_path`, and `loop_state_path` using the defaults above.
8. Inspect the paper-writing loop report and final `paper-writing-venue-calibration` report, then record their gate status in the pipeline report.

Paper-writing output ownership:

- `paper-writing-pipeline-loop` may write only its own loop report/state and may allow the wrapped `paper-writing-pipeline` and downstream `paper-writing-*` skills to write their reports, paper artifacts, generated figures/tables/slides/posters when requested, and auxiliary files under the resolved paper workspace or explicit paper output directories.
- It must not edit the shared Research Context, research core sections, shared Evidence/Open Questions/Stage Log, or any research stage output.
- It may recommend additional research or experiments in its own handoff report, but the controller must not treat those recommendations as shared-context updates.

## Shared Context Contract

The shared context must keep these section-owned areas:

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

## Gate

Pass only if all requested research stages up to the resolved core `end_stage` pass after allowed controller-level refine attempts; the latest venue calibration has `Gate Status: pass` and `A-Class Readiness Verdict: pass`; when peer review is enabled, the final top-conference peer-review gate passes with overall assessment `weak accept`, `accept`, or `strong accept` after allowed peer-review refinement attempts; and when paper writing is enabled, `paper-writing-pipeline-loop` writes a traceable output report with `gate_status: pass` and its final `paper-writing-venue-calibration` gate passes. A paper draft produced after failed research venue calibration or failed paper venue alignment is `draft_only`, not a pipeline pass.

If a research stage still fails after refinement, the pipeline gate fails with that stage's `why_fail` and blocking questions. If peer review still fails, or returns `borderline`, `weak reject`, or `strong reject`, the pipeline gate fails with the reviewer's fatal flaws, major weaknesses, earliest refine stage, and blocking questions. If paper writing fails, the pipeline gate fails only for the requested paper-writing phase and must report the paper blockers without modifying shared research context.

## Request Template

```markdown
# Research Skill Pipeline Request

## Direct Request
[Brief generic research request or broad direction to scope.]

## Parameters
env_file_path: <project-root>/.env
research_context_path: <optional; defaults under RESEARCH_PIPELINE_PROJECTS_PATH>
start_stage:
end_stage:
refine_mode: false
max_refine_attempts: unlimited
enable_peer_review: true
peer_review_mode: final
max_peer_review_refine_attempts: unlimited
peer_review_recovery_mode: optimize
max_venue_calibration_refine_attempts: unlimited
venue_calibration_recovery_mode: optimize
target_venues:
target_years:
min_comparable_papers: 8
calibration_search_mode: hybrid
pipeline_state_path:
enable_paper_writing: true
paper_workspace_path:
paper_dir:
reason:
[Optional free-form parameters or stage-specific overrides.]
```

## Output File Template

```markdown
# Research Skill Pipeline Report

## Gate Status
pass | fail

## Executed Stages
| Stage | Gate | Output File | Notes |
|---|---|---|---|
| ... | ... | ... | ... |

## Gate Refinement Attempts
| Stage | Attempt | Reason | Gate After Refine | Notes |
|---|---:|---|---|---|
| ... | ... | ... | ... | ... |

## Research Optimization Attempts
| Attempt | Triggering Review | Action Types | Executed Owner Stages | Result Artifacts | Gate After Optimization | Notes |
|---:|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... | ... |

## Idea Refinement Attempts
| Attempt | Failed Idea/Hypothesis | Earliest Owner | Refined Idea/Hypothesis | Evidence Used or New Runs | Targeted Review Gate | Notes |
|---:|---|---|---|---|---|---|
| ... | ... | ... | ... | ... | pass/fail | ... |

## Idea Exploration Gate
| Attempt | Idea | Decision | Output File | Next Owner | Notes |
|---:|---|---|---|---|---|
| ... | ... | proceed_to_experiment/needs_mechanism_probe/revise_method/blocked | ... | ... | ... |

## Training Feasibility Gate
| Attempt | Idea | Training Decision | Output File | Next Owner | Proxy Boundary | Notes |
|---:|---|---|---|---|---|---|
| ... | ... | train_now/train_after_probe/proxy_only_debug/do_not_train_pivot/blocked_by_budget | ... | ... | ... | ... |

## Venue Calibration Gate
| Gate | Output File | Target Venues | Comparable Papers | Notes |
|---|---|---|---:|---|
| pass/fail | ... | ... | ... | ... |

## Pipeline State
| State File | Latest Gate | Can Continue | Next Stage | Blocker |
|---|---|---|---|---|
| `<project_path>/pipeline_state.json` | ... | true/false | ... | ... |

## Peer Review Gate
| Attempt | Gate | Output File | Overall Assessment | Earliest Refine Stage | Notes |
|---:|---|---|---|---|---|
| ... | ... | ... | ... | ... | ... |

## Paper Writing Phase
| Enabled | Gate | Loop Output File | Loop State | Venue Alignment | Paper Workspace | Paper Dir | Notes |
|---|---|---|---|---|---|---|---|
| true/false | pass/fail/skipped | ... | ... | pass/fail/missing | ... | ... | ... |

## Stop Reason
[completed | gate_failed | needs_results | venue_calibration_required | venue_calibration_failed | research_optimization_blocked | paper_writing_failed | user_scope_end]

## Blocking Questions
- [question]

## Next Stage
[stage or none]
```

## Reply Template

```markdown
# Research Skill Pipeline Update Summary

- context_file: [path]
- output_file: [pipeline report path]
- pipeline_state_path: [project-local pipeline_state.json path]
- gate_status: pass | fail
- executed_stages: [stage names]
- stop_reason: [completed | gate_failed | needs_results | venue_calibration_required | venue_calibration_failed | research_optimization_blocked | paper_writing_failed | user_scope_end]
- venue_calibration: [pass | fail | missing]
- venue_calibration_evidence_status: [complete | partial | unavailable | missing]
- paper_writing: [disabled | pass | fail]
- paper_writing_loop_output_file: [path or none]
- paper_writing_loop_state_path: [path or none]
- paper_venue_alignment: [pass | fail | missing | disabled]
- can_continue: true | false
- refinement_attempts: [stage=count]
- peer_review: [disabled | pass | fail]
- peer_review_refinement_attempts: [count or until_pass]
- peer_review_optimization_attempts: [count or none]
- next_stage: [stage or none]
- blocking_questions: [only if stopped]
```
