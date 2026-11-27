---
name: paper-writing-proof-writer
description: 'Draft rigorous theorem, lemma, proposition, or corollary proofs for the paper.'
---

# Paper Writing Proof Writer

## Goal

Draft rigorous theorem, lemma, proposition, or corollary proofs for the paper.

Use the shared Research Context, upstream stage output files, explicit paper artifacts, and prior `paper-writing-*` outputs as source material.

## Inputs

```yaml
research_context_path: Optional read-only Research Context path
project_path: Optional concrete project directory
paper_workspace_path: Optional root for paper-writing outputs; default `<project_path>/paper-writing-artifacts` or `<directory-of-research_context_path>/paper-writing-artifacts`
skill_workspace_path: Optional workspace for this skill; default `<paper_workspace_path>/paper-writing-proof-writer/`
stage_output_path: Optional report path; default `<skill_workspace_path>/paper-writing-proof-writer.md`
previous_outputs: Optional list of prior `paper-writing-*` output files to read; if omitted, inspect logical predecessors under `paper_workspace_path`
parameters: Free-form options such as paper_dir, output_dir, figure_dir, venue, style_ref, section, result_artifacts, tex_entry, bibliography_path, compile_engine, max_rounds, reviewer_profile, sync_direction, dry_run, and allow_network
```

## Read-Only Context Rules

- Treat `research_context_path` as read-only. Do not initialize it, rewrite it, append to it, or update `Artifact Index`, `Evidence`, `Open Questions`, or `Stage Log`.
- Read the shared context sections that matter for writing: `Topic`, `Benchmark`, `Method Candidates`, `Hypothesis`, `Experiment Plan`, `Claim Verification`, `Final Conclusion`, `Evidence`, and the supplied `Artifact Index`.
- Open upstream output files listed in the supplied `Artifact Index` when the shared context summary is too compact.
- Read prior `paper-writing-*` outputs before drafting downstream artifacts. Prefer explicit `previous_outputs`; otherwise use the default paper chain order and files under `paper_workspace_path`.
- If `research_context_path` is missing, proceed from explicit files and parameters only, and record that limitation in this skill's output report.

## Writes

- Write only this skill's report, requested paper artifacts, and auxiliary files under `skill_workspace_path`, `paper_dir`, `figure_dir`, or `output_dir`.
- Do not edit existing research skills or their outputs.
- Before changing an existing paper artifact, inspect it and make targeted edits that preserve user/coauthor changes.
- Put handoff metadata in this skill's output report, not in the shared Research Context.

## Procedure

1. Resolve `paper_workspace_path`, `skill_workspace_path`, and `stage_output_path`.
2. Read the shared context and upstream outputs as read-only inputs.
3. Read prior paper-writing outputs relevant to this skill.
4. Load `references/legacy-skill.md` for the detailed migrated ARIS workflow, but ignore any legacy instruction that says to update shared context, Artifact Index, Stage Log, or Open Questions.
5. Adapt legacy sub-skill names to the prefixed skill names below.
6. Produce proof draft with assumptions, derivations, and unresolved obligations.
7. Write a concise handoff section listing generated files, assumptions, unresolved blockers, and recommended next `paper-writing-*` skill.

## Paper Placement Contract

- Use `paper-writing-formula-derivation` output when available as the source of notation, assumptions, objectives, and proof obligations.
- Keep complete proofs in an appendix or supplement file. The Methodology section should contain only the definitions, assumptions, proposition/lemma/theorem/corollary statements, short proof sketches when useful, and plain-language implications.
- Prefer propositions or lemmas for stylized mechanism arguments. Use theorem/corollary language only when the assumptions and proof genuinely justify that strength.
- State every assumption needed for the proof before the statement it supports. Do not hide bounded-error, Lipschitz, separability, convexity, realizability, or proxy-validity assumptions inside the proof.
- If the result only explains why a design choice is plausible, label it as a rationale or stylized proposition, not as a real-model performance guarantee.
- Include a `Proof Placement` handoff that maps each formal statement to its main-text location, appendix proof location, assumptions, and unresolved proof obligations.

## Legacy Name Map

- `paper-writing` -> `paper-writing-pipeline`
- `paper-plan` -> `paper-writing-plan`
- `paper-write` -> `paper-writing-draft`
- `paper-figure` -> `paper-writing-figure`
- `figure-spec` -> `paper-writing-figure-spec`
- `mermaid-diagram` -> `paper-writing-mermaid-diagram`
- `paper-illustration` -> `paper-writing-illustration`
- `paper-illustration-image2` -> `paper-writing-illustration-image2`
- `paper-compile` -> `paper-writing-compile`
- `auto-paper-improvement-loop` -> `paper-writing-improvement-loop`
- `paper-claim-audit` -> `paper-writing-claim-audit`
- `citation-audit` -> `paper-writing-citation-audit`
- `result-to-claim` -> `paper-writing-result-to-claim`
- `formula-derivation` -> `paper-writing-formula-derivation`
- `proof-writer` -> `paper-writing-proof-writer`
- `proof-checker` -> `paper-writing-proof-checker`
- `writing-systems-papers` -> `paper-writing-systems-papers`
- `kill-argument` -> `paper-writing-kill-argument`
- `rebuttal` -> `paper-writing-rebuttal`
- `resubmit-pipeline` -> `paper-writing-resubmit-pipeline`
- `paper-slides` -> `paper-writing-slides`
- `slides-polish` -> `paper-writing-slides-polish`
- `paper-talk` -> `paper-writing-talk`
- `paper-poster` -> `paper-writing-poster`
- `overleaf-sync` -> `paper-writing-overleaf-sync`

## Legacy Resources

- Full migrated legacy procedure: `references/legacy-skill.md`.
- Shared references used by legacy procedures live in `../shared-references/`.
- Repository helpers should resolve under `/root/autodl-tmp/research-workspace/tools` first, then this skill's `scripts/` directory if present.
- Legacy references to ARIS, Claude Code, or `mcp__codex__codex` mean: preserve the intent of independent review, audit separation, or iterative refinement using the best available Codex mechanism. Record any fallback in this skill's report.

## Gate

Pass only if this skill writes its output report and the requested deliverable is traceable to the shared context, upstream outputs, explicit inputs, or prior `paper-writing-*` outputs. Fail with `why_fail` when required source files, evidence, paper artifacts, tools, credentials, or compilation results are missing.

## Output File Template

```markdown
# Paper Writing Proof Writer Output

## Gate Status
pass | fail

## Inputs Read
| Source | Path/Section | Purpose |
|---|---|---|
| research_context | ... | ... |
| upstream_output | ... | ... |
| previous_paper_output | ... | ... |

## Deliverables
- [artifact path and purpose]

## Actions Taken
- [command/edit/review step]

## Quality Checks
| Check | Result | Evidence |
|---|---|---|
| ... | pass/fail/blocked | ... |

## Handoff
- next_skill:
- files_to_read:
- key_assumptions:
- unresolved_blockers:

## Why Fail
[Only when gate fails]
```

## Reply Template

```markdown
# Paper Writing Proof Writer Update Summary

- output_file: [independent output file path]
- paper_workspace: [path]
- gate_status: pass | fail
- generated_or_modified_files: [paths]
- next_skill: [recommended next paper-writing-* skill, if any]
- blocking_questions: [only if gate fails]
```
