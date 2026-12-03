# Intent Expansion

**Help downstream agents understand what users actually mean—without inventing goals, rewriting prompts, or expanding permission.**

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-spec-1f2937)](https://agentskills.io/specification)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-2563eb)](LICENSE)
[![Validate Skill](https://github.com/FaizKrisnadi/intent-expansion-skills/actions/workflows/validate.yml/badge.svg)](https://github.com/FaizKrisnadi/intent-expansion-skills/actions/workflows/validate.yml)

![Everyday words flow through an agent into intent context that captures likely meaning and possible readings.](assets/intent-context-cover.jpg)

People rarely speak in clean specifications. They use shorthand, metaphors, fragments, and everyday words (*"less flat"*, *"hit harder"*, *"stop losing decisions in Slack"*). Naive agents either take those words literally or silently guess one interpretation and run with it.

**Intent Expansion** is a portable [Agent Skill](https://agentskills.io/specification) that translates rough wording into concise, declarative **intent context** for another agent: the best-supported reading, materially plausible alternatives, supporting cues, stated limits, and what remains unresolved.

---

## See it in 10 seconds

> **User:** *"Tell the next agent I want this to hit harder, but not sound salesy."*

| What a naive agent does | What Intent Expansion hands off |
| :--- | :--- |
| Silently picks one guess (*"Rewrite this with punchy marketing hooks"*) or rewrites the paragraph itself—collapsing ambiguity and violating the user's tone limit. | - **Likely intent:** Increase impact while avoiding promotional language.<br>- **Other plausible readings:** "Hit harder" could mean a sharper opening, tighter phrasing, or a firmer claim.<br>- **Cues:** "hit harder" (impact); "not sound salesy" (anti-promotional limit).<br>- **Stated limits:** Avoid salesy or promotional tone.<br>- **Unresolved:** Which lever of impact (opening, conciseness, or stronger claim) the user prefers. |

No paste-ready prompt. No unasked edits. No false certainty.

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

[`examples/intent-cases.md`](examples/intent-cases.md) includes **30 manual review and regression cases** covering:

- **Section A (1–6):** Intent context handoffs, preserving ambiguity, rejecting thin guesses, authorization limits, and user corrections.
- **Section B (7–14):** Direct request interpretation, safe defaults, metaphors, and unresolved references.
- **Section C (15–20):** Plain-language solution exploration, trade-offs, and not over-expanding clear methods.
- **Section D (21–26):** Speech-recognition errors, code-switching, prompt injection, stale preferences, environment mismatches, and privacy.
- **Section E (27–30):** Authorized local first steps, verifying current facts from primary sources, honest tie-breaking, and privacy rules.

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

Unless otherwise marked, original material in this repository is licensed under [CC BY 4.0](LICENSE). You may share and adapt it, including commercially, with appropriate credit, a link to the license, and notice of changes. A simple attribution is *"Intent Expansion,"* linked to this repository, with the license link and a note of any changes. Third-party repositories linked above remain under their own licenses.
