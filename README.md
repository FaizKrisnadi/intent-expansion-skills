# Intent Expansion

**Help agents work out what result a user wants and find practical ways to reach it, even when the user does not know the method’s name.**

People often describe an effect (“make this less robotic”), a result (“stop losing decisions”), or an unfinished thought rather than a named task. An agent can misunderstand the request, or understand it but fail to show useful ways forward. Intent Expansion is a skill for handling both gaps without asking users to supply specialist terminology first.

![A user's unclear ask flows through an agent to a clear goal and practical routes.](assets/intent-expansion-cover.jpg)

## What the skill does

It has two connected jobs:

1. **Interpret the request.** Work out what result the user means when their words are incomplete or could lead to materially different work. Separate what the user said from what the agent infers.
2. **Explore solutions.** Once the goal is clear enough, surface a few different ways to reach it. Explain useful terms, when each route fits, its trade-offs, and a safe first step.

The first job asks, **“What result does the user mean?”** The second asks, **“What different routes could produce that result?”** They are not a synonym list. If the goal is unclear, resolve it before proposing methods. If both the goal and method are clear, do the task without unnecessary options.

## Use it

The core skill is [`skills/intent-expansion/SKILL.md`](skills/intent-expansion/SKILL.md). To try it, place the whole `skills/intent-expansion` folder in a skills directory scanned by an agent that supports the [Agent Skills format](https://agentskills.io/specification). Keep the folder name `intent-expansion`. How skills are installed, discovered, or invoked depends on the agent platform; check that platform’s own instructions.

A ready-to-import package is available at [`dist/intent-expansion.skill`](dist/intent-expansion.skill). It contains the skill instructions and a copy of the license. The skill has no bundled scripts or software dependencies and does not grant additional tools or permissions.

## Boundaries

Intent Expansion is not a universal brainstorming engine and does not replace specialist workflows. It should not expand a clear request just because other interpretations are imaginable. A useful idea or route is not permission to publish, send, buy, delete, submit, disclose information, or change a live system. Applicable safety, privacy, legal, platform, and tool rules still apply.

## Review the examples

[`examples/intent-cases.md`](examples/intent-cases.md) contains manual review cases for request interpretation, solution exploration, safe action, current research, evidence-based recommendations, and privacy boundaries.

To review a case, give an agent the stated context and request, ask it to use the skill, then compare its response with the **Expected** and **Fail if** sections. Judge the behavior, not exact wording. Rerun the full set after changing the skill. These examples are hand-written checks, not an automated test suite or proof of reliability.

For ways to suggest changes or add privacy-safe examples, see [CONTRIBUTING.md](CONTRIBUTING.md).

## Related work

These projects cover neighboring parts of the problem. This list is a guide to related approaches, not a claim of complete originality or an exhaustive survey.

- [Cursor Reframe](https://github.com/cursor/plugins/tree/main/pstack/skills/reframe) develops vocabulary and reframes a problem. Intent Expansion also connects a clear goal to practical routes.
- [Lateral Thinking](https://github.com/ogiberstein/lateral-thinking-skill) and [Analogy Domain Transfer](https://github.com/human-avatar/skills-for-humanity/tree/main/skills/s4h-analogy-domain-transfer) explore mechanisms across domains.
- [Idea Refine](https://github.com/addyosmani/agent-skills/tree/main/skills/idea-refine), [Research Brainstorming](https://github.com/Orchestra-Research/AI-Research-SKILLs/tree/main/21-research-ideation/brainstorming-research-ideas), and [Problem Framing Canvas](https://github.com/deanpeters/Product-Manager-Skills/tree/main/skills/problem-framing-canvas) focus on developing ideas or framing problems.
- [Falsify the Problem](https://github.com/ordinary-s/falsify-the-problem) tests a problem framing before a costly or risky intervention.

Intent Expansion draws on these neighboring methods without replacing them or copying their specialist workflows wholesale.

## License

Unless otherwise marked, the original material in this repository is licensed under [CC BY 4.0](LICENSE). You may share and adapt it, including commercially, with appropriate credit, a link to the license, and notice of changes. A simple attribution is “Intent Expansion,” linked to this project, with the license link and a note of any changes. The license applies to original project material, not third-party work linked above.
