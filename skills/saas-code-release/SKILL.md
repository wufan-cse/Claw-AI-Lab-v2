---
name: saas-code-release
description: "Create a sanitized code release package for ResearchHub SaaS research projects. Use when the user asks to package project code, prepare a repo/release tarball, write or clean a release README, remove sensitive paths, strip agent/research artifacts, or make a frontend-safe/public code bundle from a completed research workspace."
---

# SaaS Code Release

Package a ResearchHub project into a minimal, sanitized code release. The release should contain only the reusable implementation, configs, reproduction scripts, result summaries, and a public-facing README. It must not expose local infrastructure paths, agent internals, research-pipeline artifacts, credentials, logs, or workspace identifiers.

## Inputs

Accept any of these from the user or caller:

```yaml
project_path: Absolute project workspace.
release_name: Optional package/repo name. Default from project or method name.
release_root: Optional output directory. Default <project_path>/release.
output_tarball: Optional tarball path. Default <release_root>/<release_name>-code.tar.gz.
method_name: Optional method display name.
baseline_name: Optional baseline display name.
results_path: Optional result JSON/CSV/markdown to summarize.
include_paths: Optional explicit code/config/script files to include.
exclude_paths: Optional additional files or directories to exclude.
```

When paths are absent, infer the smallest useful release from project artifacts. Do not copy a whole project tree by default.

## Release Contents

Prefer this minimal layout:

```text
<release_name>/
├── README.md
├── code/
├── configs/
├── results/
└── scripts/
```

Include only:

- Core implementation files needed to reproduce the method.
- Runner and aggregation scripts.
- Public protocol/config files with placeholders instead of local paths.
- Sanitized result summary files with metrics and task names.
- README explaining method, experiment setting, results, layout, and reproduction commands.

Exclude by default:

- `research-pipeline-artifacts/`
- `reports/` containing agent-generated claim/conclusion/review reports
- `probes/` and probe outputs
- `.ipynb_checkpoints/`, caches, hidden notebooks checkpoints
- logs, raw rollout videos, wandb/tensorboard runs
- checkpoints, model weights, datasets, private downloaded assets
- `.env`, credential files, tokens, API keys, SSH keys
- full sibling codebases unless explicitly requested

## Workflow

1. Identify the release boundary before copying files.
2. Create a staging directory under `release_root`.
3. Copy only whitelisted implementation/config/script/result files into staging.
4. Rewrite README for public release use:
   - describe the final method, not the agent process;
   - summarize experiment setting and measured results;
   - cite external papers, benchmarks, checkpoints, datasets, and upstream repositories used by the method or experiments;
   - use placeholders such as `/path/to/project`, `/path/to/checkpoint`, `<SIMPLER_ENV_ROOT>`;
   - avoid mentioning ResearchHub, platform internals, agent iterations, pipeline stages, or local workspace history.
5. Sanitize configs and scripts:
   - replace absolute local paths with env vars or placeholders;
   - use `PROJECT_DIR`, `CHECKPOINT_DIR`, `DATA_DIR`, `LOG_DIR`, or similar overrides;
   - avoid hard-coded `/root`, `/home`, `/mnt`, `autodl-tmp`, `research-workspace`, `research-projects`, and user/project UUID paths.
6. Sanitize result files:
   - keep method names, task names, metrics, seeds, episode counts, and aggregate results;
   - remove `record_dir`, `metrics_path`, `log_path`, raw local file paths, run IDs, timing traces, and internal artifact paths unless specifically needed and already sanitized.
7. Remove agent/research artifacts from staging.
8. Run a targeted sensitive scan before packaging.
9. Create the tarball from the sanitized staging directory.

## Sensitive Scan

Before final packaging, scan the staging directory for common leaks:

```bash
rg -n "(/root|/home|/mnt|autodl-tmp|research-workspace|research-projects|research-pipeline-artifacts|research-|agent|personal-[0-9a-f-]+|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|token|api[_-]?key|secret|password|passwd|Bearer|hf_[A-Za-z0-9_]+|sk-[A-Za-z0-9_]+)" <release_dir>
```

Interpret results carefully:

- Path, credential, run-id, ResearchHub, and agent artifact hits must be removed or replaced.
- Benign code identifiers such as `task_key`, `norm_stats_keys`, or dictionary `key` are not secrets.
- If a hit is intentionally public, keep it only when it is documented and not tied to local infrastructure.

Also inspect tarball contents before sharing when the user requests verification:

```bash
tar -tzf <output_tarball>
```

## README Rules

Write README as a repo-facing document, not a project diary.

Include:

- Method overview.
- Exact evaluation setting: tasks, seeds, episodes, metric, baseline, checkpoint identifier.
- Main results table.
- Citations for prior methods, benchmark environments, datasets, checkpoints, and upstream repositories.
- Package layout.
- Reproduction commands with placeholder paths.
- Environment variables accepted by scripts.

Avoid:

- Local absolute paths.
- Agent process history.
- Research pipeline stage names.
- Internal run IDs or workspace IDs.
- Claims not supported by the included result summary.
- User-specific infrastructure names.

If the user requests specific wording, follow it while still removing sensitive details.

## Citation Rules

README citations should make the release self-contained and attributable without exposing internal artifacts.

Add citations when the release mentions:

- A baseline or upstream method, for example MVP-LAM.
- A benchmark or simulator, for example SIMPLER/SimplerEnv or ManiSkill.
- A dataset, checkpoint, model card, or Hugging Face repository.
- External code repositories copied, patched, or required for reproduction.
- Any paper-reported result used for comparison or context.

Preferred formats:

- Use a compact `References` section in Markdown.
- Include paper title, authors or project name, venue/arXiv year when known, and URL.
- For checkpoints/model cards, cite the hosting URL or model identifier plus URL.
- For upstream code, cite repository URL and commit/tag if available.

Do not cite:

- Internal research pipeline reports.
- Local logs, local workspace paths, or agent-generated artifacts.
- Private mirrors unless they are the only user-approved source.

If exact bibliographic metadata is not locally available and browsing is not requested, use a clear placeholder such as `TODO: add official citation URL for <name>` rather than inventing details. If the user asks for final/public release quality, browse or inspect upstream files as needed to fill citations accurately.

## Packaging Commands

Use ordinary shell tools for staging and tar creation. Example pattern:

```bash
mkdir -p <release_root>/<release_name>/{code,configs,results,scripts}
cp <implementation_file> <release_root>/<release_name>/code/
cp <config_file> <release_root>/<release_name>/configs/
cp <script_file> <release_root>/<release_name>/scripts/
tar -czf <output_tarball> -C <release_root> <release_name>
```

Prefer rewriting small text files with `apply_patch`. Use shell copy/remove commands for staging and cleanup. Do not modify the original project code unless the user explicitly asks; sanitize the release staging copy instead.

## Final Reply

Reply with:

```markdown
# SaaS Code Release

- release_dir: [path]
- tarball: [path]
- sanitized: yes | needs-review
- removed: [short list of removed sensitive categories]
- notes: [short reproduction or scan note]
```

If a sensitive scan was not run because the user did not ask for validation, say so plainly and offer to run it.
