---
name: paper-writing-formula-derivation
description: 'Organize assumptions, notation, and derivations into paper-ready math content.'
---

# Paper Writing Formula Derivation

## Goal

Organize assumptions, notation, and derivations into paper-ready math content.

Use the shared Research Context, upstream stage output files, explicit paper artifacts, and prior `paper-writing-*` outputs as source material.

## Inputs

```yaml
research_context_path: Optional read-only Research Context path
project_path: Optional concrete project directory
paper_workspace_path: Optional root for paper-writing outputs; default `<project_path>/paper-writing-artifacts` or `<directory-of-research_context_path>/paper-writing-artifacts`
skill_workspace_path: Optional workspace for this skill; default `<paper_workspace_path>/paper-writing-formula-derivation/`
stage_output_path: Optional report path; default `<skill_workspace_path>/paper-writing-formula-derivation.md`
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
6. Produce a lightweight theory/formula package with assumptions, notation, objectives/losses, claimed mechanisms, rationale limits, and experiment-closure notes. Add proof obligations only if the paper introduces formal statements.
7. Write a concise handoff section listing generated files, assumptions, unresolved blockers, and recommended next `paper-writing-*` skill.

## Lightweight Theory/Formula Contract

- Start from the paper's central mechanism, not from implementation artifacts. Define the objects, actions, data, model outputs, scores, constraints, and optimization target using paper-ready notation.
- Convert heuristic method choices into explicit objectives or design constraints when the evidence supports it: margins, preference losses, retention constraints, regularizers, calibration terms, or selection criteria.
- State assumptions separately from claims. If assumptions are only plausible rather than proven, label them as rationale assumptions.
- For main-conference empirical method papers, produce lightweight paper-facing theory by default: notation, assumptions, objective/loss, selection or training criterion, a short derivation or mechanism rationale, and a sentence linking each term to an experiment or ablation.
- A design-rationale derivation is acceptable when a proposition/lemma would overstate the evidence. Do not fail solely because no theorem-like statement is defensible.
- Do not use a prose-only method story as a substitute for formula packaging. At minimum, provide the equations and definitions needed for `paper-writing-draft` to write a self-contained Methodology subsection.
- When a proposition, lemma, theorem, corollary, bound, or guarantee-like statement is introduced, create explicit proof obligations for `paper-writing-proof-writer` and require `paper-writing-proof-checker` before drafting treats it as paper-ready.
- Separate placement in the handoff: Methodology gets notation, assumptions, objectives, lightweight derivations, formal statements if any, and short implications; the appendix gets complete proofs only when formal proof obligations exist.
- Close the theory-experiment loop: for each objective term or assumption, name the experiment, ablation, diagnostic, or metric that tests it.
- Do not invent theory for unsupported results. If a mechanism lacks evidence, write it as a hypothesis or limitation and route missing validation to `paper-writing-review` or the upstream research owner.
- Avoid local pipeline language, artifact names, script names, run IDs, and implementation logs in derivations. Put only the reproducible mathematical or algorithmic content in the manuscript handoff.

## Draft Insertion Contract

- The output report must include a `Draft Insertion Contract` that `paper-writing-draft`, `paper-writing-review`, venue calibration, and content review can check mechanically.
- Specify the intended manuscript location and label, such as `Methodology / Theoretical Motivation`, `Methodology / Design Rationale`, `Methodology / Mechanistic Insight`, or a domain-specific equivalent.
- Provide the exact paper-facing ingredients to insert: assumptions, notation table or inline definitions, objective/loss or selection criterion, central insight, derivation or design rationale, term-to-role explanation, rationale limits, and experiment/ablation closure.
- State whether formal statements are included. If yes, list proof obligations and downstream proof skills; if no, state that the content is a rationale rather than a guarantee.
- Mark the contract as `blocked` instead of `pass` when any ingredient would require unsupported theory or missing research evidence.

## Legacy Name Map

- `paper-writing` -> `paper-writing-pipeline`
- `paper-plan` -> `paper-writing-plan`
- `paper-write` -> `paper-writing-draft`
- `paper-table` -> `paper-writing-table`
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

Pass only if this skill writes its output report, the requested deliverable is traceable to the shared context, upstream outputs, explicit inputs, or prior `paper-writing-*` outputs, and the report includes a complete `Draft Insertion Contract` or a concrete blocker explaining why theory/story packaging is unsupported. Fail with `why_fail` when required source files, evidence, paper artifacts, tools, credentials, compilation results, or contract ingredients are missing.

## Output File Template

```markdown
# Paper Writing Formula Derivation Output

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

## Draft Insertion Contract
- target_section:
- subsection_label:
- assumptions:
- notation:
- objective_or_selection_criterion:
- central_insight:
- derivation_or_design_rationale:
- term_roles:
- rationale_limits:
- experiment_or_ablation_closure:
- formal_statements: none | [list]
- proof_obligations:
- contract_status: pass | blocked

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
# Paper Writing Formula Derivation Update Summary

- output_file: [independent output file path]
- paper_workspace: [path]
- gate_status: pass | fail
- generated_or_modified_files: [paths]
- next_skill: [recommended next paper-writing-* skill, if any]
- blocking_questions: [only if gate fails]
```
