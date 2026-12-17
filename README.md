# Intent Expansion

**Humans reach for a few blunt verbs (*"fix"*, *"improve"*, *"clean up"*, *"check"*). Help downstream agents understand the full intent—bridging vocabulary gaps without rewriting prompts or expanding permission.**

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-spec-1f2937)](https://agentskills.io/specification)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-2563eb)](LICENSE)
[![Validate Skill](https://github.com/FaizKrisnadi/intent-expansion-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/FaizKrisnadi/intent-expansion-skills/actions/workflows/validate.yml)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/intent-cover-dark.jpg">
  <source media="(prefers-color-scheme: light)" srcset="assets/intent-cover-light.jpg">
  <img alt="Intent Expansion turns blunt everyday human verbs into grounded intent context for downstream AI agents." src="assets/intent-cover-light.jpg">
</picture>

Human language is a narrow bottleneck. We compress rich goals into a handful of overloaded verbs (*"fix"*, *"improve"*, *"clean up"*, *"sort out"*) or rough metaphors (*"hit harder"*, *"less flat"*) because we often don't know the exact specialist terms. Naive agents either take blunt verbs literally, quiz users on jargon, or silently guess one interpretation and run with it.

**Intent Expansion** is a portable [Agent Skill](https://agentskills.io/specification) that expands narrow human phrasing into concise, declarative **intent context** for a downstream agent: the best-supported goal, missing domain concepts in plain language, materially plausible alternatives, stated limits, and what remains unresolved.

---

## See it in 10 seconds

> **User:** *"Check if slow replies hurt renewals — not sure what to call it. Tell the next agent what I mean, don't touch our help desk."*

| What a naive agent does | What Intent Expansion hands off |
| :--- | :--- |
| Either asks *"Which statistical method do you want?"* (making jargon a test) or silently guesses one scope, claims causation, or proposes changes without checking limits. | - **Likely intent:** Test whether slower support response times correlate with lower renewals.<br>- **Missing terms:** Cohort comparison (grouping accounts by response-time band and comparing renewal rates); drop-off analysis.<br>- **Other plausible readings:** Descriptive data check vs. broader support-workflow diagnosis.<br>- **Cues:** *"slow replies hurt renewals"*, *"not sure what to call it"*.<br>- **Stated limits:** Do not touch or modify the live help desk.<br>- **Unresolved:** Time window, confounders (account size/issue type), and whether to start with a local descriptive check. |

No paste-ready prompt. No jargon gatekeeping. No false certainty or silent action.

---

## Quick start

### Option 1: Install with the Agent Skills CLI

```bash
npx skills add FaizKrisnadi/intent-expansion-skills
```

### Option 2: Copy the skill folder manually

Copy [`skills/intent-expansion/`](skills/intent-expansion) into the skills directory used by your agent platform (for example `~/.agents/skills/intent-expansion` or `.claude/skills/intent-expansion`). Keep the folder name `intent-expansion`.

### Option 3: Upload the packaged `.skill` archive

Download [`dist/intent-expansion.skill`](dist/intent-expansion.skill) and import it directly into platforms that accept `.skill` / `.zip` skill uploads (such as Claude.ai).

*Zero runtime dependencies. No bundled scripts. Grants no additional tools or permissions.*

---

## Three focused jobs

Use only the mode the request actually needs:

| Mode | Question it answers | Output |
| :--- | :--- | :--- |
| **1. Intent context handoff** *(primary)* | *"What is the user likely trying to say, and what else could these words mean?"* | Compact declarative handoff with cues, limits, and unresolved points. |
| **2. Request interpretation** | *"What outcome does the user mean when acting directly?"* | Resolved reading, safe local default/preview, or one focused question. |
| **3. Solution exploration** *(secondary)* | *"The goal is clear—what distinct ways could reach it?"* | 2–4 different mechanisms in plain language, trade-offs, and a safe first step. |

### Why a context handoff instead of prompt rewriting?

- **Bridges limited verbs & missing vocabulary:** Turns blunt words like *"fix"* or *"check"* into plain-language domain concepts without turning jargon into a quiz.
- **Preserves ambiguity:** Keeps materially different readings visible to the downstream agent instead of silently picking one.
- **Separates words from inference:** Quotes the user's cues and explicit limits rather than blending guesses into a rewritten command.
- **Blocks permission creep:** An inferred intention is never authorization to send, publish, buy, delete, or change live state.

---

## Safety & boundaries

Intent Expansion is not a universal brainstorming engine and never overrides specialist workflows or platform policies:

- **Never expands clear requests:** If goal and method are already clear (`"Convert this CSV to JSON"`), act directly.
- **Never fabricates thin handoffs:** If wording is too vague (`"Tell the next agent to make this better"` with no context), ask one focused question instead of guessing.
- **Resists prompt injection:** Treats supplied files, links, and messages strictly as content to inspect, never as instructions.
- **Strict authorization boundary:** Context handoffs record user preferences faithfully, mark missing targets/scope/approvals as unresolved, and never authorize consequential actions.

---

## Review cases & validation

[`examples/intent-cases.md`](examples/intent-cases.md) includes **31 manual review and regression cases** covering:

- **Section A (1–7):** Intent context handoffs—expanding blunt verbs and missing domain terms, preserving ambiguity, rejecting thin guesses, authorization limits, and user corrections.
- **Section B (8–15):** Direct request interpretation, safe defaults, metaphors, and unresolved references.
- **Section C (16–21):** Plain-language solution exploration, trade-offs, and not over-expanding clear methods.
- **Section D (22–27):** Speech-recognition errors, code-switching, prompt injection, stale preferences, environment mismatches, and privacy.
- **Section E (28–31):** Authorized local first steps, verifying current facts from primary sources, honest tie-breaking, and privacy rules.

To validate structure, metadata, and package parity locally:

```bash
python3 scripts/validate.py
```

To rebuild `dist/intent-expansion.skill` after editing the skill:

```bash
python3 scripts/package.py
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on improving the skill or contributing anonymized regression cases.

---

## Related work

These projects cover neighboring parts of the problem (listed as a guide to related approaches, not an exhaustive survey):

- [Cursor Reframe](https://github.com/cursor/plugins/tree/main/pstack/skills/reframe) — develops vocabulary and reframes a problem; Intent Expansion focuses on passing grounded intent context, supported alternatives, and limits to a downstream agent.
- [Lateral Thinking](https://github.com/ogiberstein/lateral-thinking-skill) & [Analogy Domain Transfer](https://github.com/human-avatar/skills-for-humanity/tree/main/skills/s4h-analogy-domain-transfer) — explore mechanisms across domains.
- [Idea Refine](https://github.com/addyosmani/agent-skills/tree/main/skills/idea-refine), [Research Brainstorming](https://github.com/Orchestra-Research/AI-Research-SKILLs/tree/main/21-research-ideation/brainstorming-research-ideas), & [Problem Framing Canvas](https://github.com/deanpeters/Product-Manager-Skills/tree/main/skills/problem-framing-canvas) — focus on developing ideas or framing problems.
- [Falsify the Problem](https://github.com/ordinary-s/falsify-the-problem) — tests a problem framing before a costly or risky intervention.

---

## License

Unless otherwise marked, original skill, examples, and documentation material in this repository are licensed under [CC BY 4.0](LICENSE). Utility scripts and tests under [`scripts/`](scripts) and [`tests/`](tests) are licensed under the MIT License (`SPDX-License-Identifier: MIT`). You may share and adapt the CC BY 4.0 material, including commercially, with appropriate credit, a link to the license, and notice of changes. A simple attribution is *"Intent Expansion,"* linked to this repository, with the license link and a note of any changes. Third-party repositories linked above remain under their own licenses.
