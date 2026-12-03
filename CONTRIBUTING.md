# Contributing

Thanks for helping improve Intent Expansion. The aim is to help agents understand what result a user wants and, once that is clear, show practical ways to achieve it. Keep those two jobs distinct.

## Useful contributions

A strong change addresses a specific failure or makes a behavior easier to apply. Please describe what the user asked for, what went wrong or remained unclear, whether the gap was about interpreting the request, exploring routes, or respecting a boundary, and what a better response should do.

Avoid changes that merely add more options to clear requests, turn every goal into a brainstorming exercise, or treat an agent’s inference as permission to act.

## Add or update a review case

When a change affects general behavior, add a case to [`examples/intent-cases.md`](examples/intent-cases.md) with the relevant context and request, an expected behavior that explains the important judgment, and a clear failure condition. Keep each case focused on one main behavior. Use fictional or carefully anonymized details. Do not include private prompts, personal data, credentials, customer records, or confidential workplace information.

## Review before proposing a change

Check that the skill does not conflict with another rule or override the user’s explicit limits. Explain domain terms in plain language and include meaningful trade-offs when routes differ. Verify current facts when a case depends on changing prices, features, rules, or technical details. Run the available format validator for the skill, then review every case in `examples/intent-cases.md`. Structural validation does not test behavior. Keep the README, skill instructions, and review cases consistent.

The cases are manual checks. They support careful review but do not prove broad reliability.

## License for contributions

Unless a contribution is marked otherwise, by submitting material for inclusion you confirm that you have the right to share it and agree that it may be distributed under the repository’s [CC BY 4.0 license](LICENSE), on the same terms as the project.
