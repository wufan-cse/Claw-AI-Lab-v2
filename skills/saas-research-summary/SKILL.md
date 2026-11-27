---
name: saas-research-summary
description: "Extract an idea-level takeaway from a completed ResearchHub SaaS research project. Use after saas-research-pipeline-loop finishes to produce one decision-oriented takeaway, evidence chips, optional technical details, and a final method Mermaid flowchart for frontend display."
---

# Idea-Level Research Takeaway

Create an idea-level research takeaway after a SaaS research run finishes. The output is consumed directly by the frontend, so the default user-facing output must be one clear sentence about whether the research idea is promising, blocked, weak, or inconclusive. Technical details are secondary.

## Inputs

Read `input.json` first and treat it as authoritative. Accept:

```yaml
project_path: Absolute ResearchHub project workspace.
researchhub_workspace_path: Optional alias for project_path; prefer this when present.
research_context_path: Optional path. Default <project_path>/research-context.md.
pipeline_state_path: Optional path. Default <project_path>/pipeline_state.json.
loop_state_path: Optional path. Default <project_path>/pipeline_loop_state.json.
loop_output_path: Optional path. Default <project_path>/research-pipeline-artifacts/saas-research-pipeline-loop/saas-research-pipeline-loop.md.
skill_workspace_path: Optional path. Default <project_path>/research-pipeline-artifacts/saas-research-summary.
summary_json_path: Optional path. Default <skill_workspace_path>/saas-research-summary.json.
summary_markdown_path: Optional path. Default <skill_workspace_path>/saas-research-summary.md.
mermaid_path: Optional path. Default <skill_workspace_path>/final-method.mmd.
source_run_id: Optional ResearchHub run id.
project_name: Optional project slug.
project_title: Optional display title.
```

Only read files under `project_path` unless a caller path explicitly points elsewhere. Do not modify pipeline state, experiments, code, datasets, or source results.

## What To Read

Prioritize these files when they exist:

- `loop_state_path`
- `research_context_path`
- `pipeline_state_path`
- `loop_output_path`
- stage outputs, experiment logs, result tables, figures, and reports under `project_path`

Ignore generated caches, checkpoints, hidden folders, `.ipynb_checkpoints`, `wandb`, large datasets, and unrelated sibling projects.

## Output Contract

Create `skill_workspace_path` and write three files:

1. `summary_json_path`: strict JSON matching this shape.

```json
{
  "project_name": "project-slug",
  "project_title": "Project title",
  "status": "ready",
  "headline": "Same meaning as idea_takeaway.one_liner, <= 24 words.",
  "idea_takeaway": {
    "one_liner": "One sentence answering whether the idea is worth pursuing, with core result and scope.",
    "decision": "promising | weak | blocked | inconclusive | validated",
    "confidence": "supported | partial | blocked | inconclusive",
    "why_it_matters": "One sentence explaining the idea-level value, not implementation progress.",
    "evidence": [
      {
        "label": "Compute saved",
        "value": "18.36%",
        "detail": "Optional short evidence qualifier."
      }
    ],
    "scope": "One sentence describing where the takeaway applies.",
    "next_question": "One sentence naming the next scientific question."
  },
  "dashboard_summary": {
    "answer": "Same meaning as idea_takeaway.one_liner, <= 24 words.",
    "confidence": "supported | partial | blocked | inconclusive",
    "why": "Why this matters or what changed in <= 22 words.",
    "best_evidence": [
      {
        "result": "Evidence label in <= 12 words.",
        "metric": "accuracy",
        "value": "99.1%"
      }
    ],
    "next_step": "Optional limitation-driven next experiment in <= 18 words."
  },
  "technical_report": {
    "title": "Short technical title.",
    "abstract": "Two to three sentences stating the problem, method, and main result.",
    "problem": "One sentence defining the technical problem.",
    "method": "Two to four sentences explaining the final method, not the project history.",
    "experimental_setup": "One to three sentences describing datasets, baselines, metrics, and evaluation scope.",
    "results": [
      {
        "finding": "One-sentence technical finding.",
        "metric": "accuracy",
        "value": "99.1%",
        "comparison": "vs. 98.8% baseline"
      }
    ],
    "conclusion": "Two to three sentences stating the supported claim and its scope.",
    "limitations": ["One-sentence limitation."],
    "takeaway_bullets": ["One-sentence reader takeaway."]
  },
  "research_process_summary": null,
  "final_method": {
    "name": "Final method name",
    "summary": "Short method description.",
    "mermaid": "flowchart LR\\n  A[Input data] --> B[Preprocessing]\\n  B --> C[Core method module]\\n  C --> D[Internal refinement or variant block]\\n  D --> E[Training or inference]\\n  E --> F[Prediction or measured output]"
  },
  "key_results": [
    {
      "claim": "Supported claim.",
      "metric": "accuracy",
      "value": "99.1%",
      "baseline": "98.8%",
      "delta": "+0.3 pp",
      "source_path": "relative/path/to/result"
    }
  ],
  "limitations": ["Concise limitation."],
  "artifact_paths": {
    "research_context_path": "/abs/path/research-context.md",
    "loop_state_path": "/abs/path/pipeline_loop_state.json",
    "summary_markdown_path": "/abs/path/saas-research-summary.md",
    "mermaid_path": "/abs/path/final-method.mmd"
  },
  "updated_at": "ISO-8601 timestamp"
}
```

2. `summary_markdown_path`: start with `# Idea Takeaway`, then the one-line takeaway, decision, evidence chips as bullets, scope, next question, and finally a compact technical appendix with Method, Experimental Setup, Results, Conclusion, and Limitations. Do not make the markdown read like a progress report.

3. `mermaid_path`: only the final method Mermaid flowchart. No Markdown fences. It must match `final_method.mermaid`.

If the project is incomplete or blocked, still write JSON with `status: "blocked"` or `status: "incomplete"`, summarize what is known, and include the concrete missing evidence in `limitations`.

## Summary Rules

- Do not invent metrics, baselines, datasets, or conclusions.
- Use relative `source_path` values when possible.
- Keep frontend text concise: short paragraphs, short table values, no raw logs.
- Optimize for idea-level decision-making: idea value first, evidence second, scope third, technical details last.
- `idea_takeaway.one_liner` is the primary product output. It must answer: "Is this research idea worth pursuing, and under what evidence/scope?"
- `idea_takeaway.one_liner` should be useful to a non-expert product user while still scientifically honest.
- Do not make `idea_takeaway.one_liner` a metric-only result. It must name the research idea or direction and its implication.
- Good pattern: "[Idea/direction] looks promising/weak/blocked because [main evidence], but [scope or caveat]."
- Bad pattern: "Accuracy improved by 0.3 pp." This is a result, not an idea-level takeaway.
- `idea_takeaway.decision` must be one of: `promising`, `weak`, `blocked`, `inconclusive`, `validated`.
- Use `validated` only when the evidence supports the idea beyond a narrow toy or proxy setup.
- `idea_takeaway.evidence` should contain 2-3 chips. Each chip must be scannable without reading the report.
- `dashboard_summary.answer` must mirror `idea_takeaway.one_liner`. Avoid vague phrases such as "scoped result" unless immediately quantified.
- `dashboard_summary.best_evidence` should contain 2-3 scannable evidence chips. Each `result` is a short label, `metric` is the displayed label, and `value` is the displayed value.
- If the result is negative or blocked, say that plainly in `idea_takeaway.one_liner`, set `confidence` to `blocked` or `inconclusive`, and state the technical blocker in `technical_report.limitations`.
- Do not generate `idea_evolution`, `idea_evolution_steps`, or any iteration history. The frontend no longer needs idea evolution in this skill.
- `idea_takeaway` is the main output. `technical_report` is secondary detail for expert users. Do not output `short_report` unless the caller explicitly asks for backward compatibility.
- Do not write a progress report. Avoid phrases like "the project moved from", "then refined", "next step", "pipeline", "stage", "iteration", "workflow completed", "this run", "the project", or "ResearchHub".
- Do not mention chronology, process history, project management, what the agent did, or what remains to be done unless it is a scientific limitation.
- Write in technical-report style: define the problem, describe the method, state the experimental setup, report measured results, then give the conclusion and limitations.
- The abstract should be 2-3 sentences, not bullets.
- `technical_report.method` should explain the final method only. Do not narrate how the idea evolved.
- `technical_report.results` should contain 2-5 result objects. Each `finding` must be a one-sentence technical claim tied to a metric, value, and comparison when available.
- `technical_report.conclusion` should say exactly what claim is supported and what claim is not supported.
- `technical_report.takeaway_bullets` should contain 2-4 memorable one-sentence takeaways for a technical reader.
- Set `research_process_summary` to null unless the caller explicitly requests project/process history.
- The Mermaid graph should describe the final method I/O and its internal structure, not the whole research pipeline.
- Do not output a trivial `Input -> Method -> Output` graph. Expand the method into 6-10 meaningful nodes.
- Include the most important internal method components, such as preprocessing, backbone/model variant, added module, training objective, calibration/evaluation logic, inference path, and final measured output when those exist in the project.
- Use `subgraph` only when it improves readability, for example to group "Core Method" internals. Keep labels short enough for a dashboard card.
- Do not include ResearchHub, platform internals, skill names, file paths, peer-review stages, or pipeline stages as Mermaid nodes.
- Use plain Mermaid flowchart syntax that renders without external assets.

## Final Reply

After writing all outputs, reply concisely with:

```markdown
# Idea-Level Research Takeaway

- summary_json_path: [path]
- summary_markdown_path: [path]
- mermaid_path: [path]
- status: ready | incomplete | blocked
```
