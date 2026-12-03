# Contributing

Thanks for helping improve Intent Expansion. Its primary aim is to expand blunt everyday verbs, rough phrasing, or missing specialist vocabulary into declarative context for a downstream agent. It captures likely intent, missing domain terms in plain language, plausible alternatives, cues, stated limits, and unresolved questions—without producing a paste-ready prompt or granting permission to act.

## Useful contributions

A strong change fixes a concrete failure mode or makes an instruction easier for an agent to follow. Please describe:

- What the user asked for and the relevant context
- What went wrong or remained unclear
- Which mode or boundary failed (intent context handoff, request interpretation, solution exploration, or authorization/policy)
- What a better response should do

Avoid changes that expand clear requests, turn every goal into a brainstorming session, bloat `SKILL.md` with repetitive prose, or treat inferred intent as authorization.

## Add or update a review case

When a change affects general behavior, add or update a case in [`examples/intent-cases.md`](examples/intent-cases.md) with:

- Relevant context and request
- Expected behavior describing the judgment (not exact wording)
- A clear **Fail if** condition

Keep each case focused on one behavior and use fictional or anonymized details only—never include private user wording, personal data, credentials, customer records, or confidential workplace information.

## Validate before opening a PR

1. If you edited `skills/intent-expansion/`, rebuild the packaged archive:
   ```bash
   python3 scripts/package.py
   ```
2. Run the repository validator to check frontmatter, length limits, license parity, local links, and `.skill` archive layout:
   ```bash
   python3 scripts/validate.py
   ```
3. Review the manual regression cases in [`examples/intent-cases.md`](examples/intent-cases.md). Structural validation does not test agent behavior.
4. Keep `README.md`, `skills/intent-expansion/SKILL.md`, and `examples/intent-cases.md` consistent.

## License for contributions

Unless marked otherwise, by submitting material for inclusion you confirm that you have the right to share it and agree that it may be distributed under the repository’s [CC BY 4.0 license](LICENSE), on the same terms as the project.
