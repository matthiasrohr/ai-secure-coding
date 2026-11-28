# Repository guidance

Maintain portable security rules and skills for Claude Code, GitHub Copilot, Codex, and Kiro. Write in English.

- Keep the [security rules](securityrules.md) few and testable. Rules get stable IDs. Add a rule only if it names a company mechanism or corrects a known agent default. The rules are pilot proposals.
- Keep the [skills](skills) tool-neutral. They refer to the security rules and feature requirements, which the [entry instruction](instructions/entrypoint.md) introduces. Threat models in product repositories follow the [threat model format](skills/threat-modeling/FORMAT.md).
- The build delivers the entry instruction and rules through each target's always-loaded context. Put vendor paths and invocation syntax in the [build](scripts/build.py) or [adapters](adapters).
- Run `python3 scripts/check.py` after each change. After changing a Claude manifest, also run `claude plugin validate <path> --strict` on the marketplace and the plugin of a fresh Claude build.
- Record pilot results in the [implementation plan](docs/implementation-plan.md).
- Release steps are in the [README](README.md#release-the-claude-code-plugin).
