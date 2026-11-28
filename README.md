# Secure coding for development agents

Maintain the company's [security rules](securityrules.md) and [skills](skills) once and build a package for the agent your team uses. The rules are pilot proposals.

[securityrules-company.md](securityrules-company.md) is an example of a company adaptation for self-hosted GitLab, Nexus, and SSO. The build reads only `securityrules.md`; to adopt the example, copy its content there, replace the example hosts, and list every internal system in its table.

## Build and try a package

Run the build with Python 3. Choose `claude`, `copilot`, `codex`, or `kiro`, and give it a new output directory.

```sh
python3 scripts/build.py codex /tmp/secure-coding-codex
```

| Target | Use the build in a product repository |
|---|---|
| Claude Code ([plugins](https://code.claude.com/docs/en/plugins)) | Start `claude --plugin-dir /path/to/build/plugins/secure-coding`. Plugin hooks add the entry instruction and rules at session and subagent start. The build also contains a marketplace manifest. |
| GitHub Copilot ([instructions](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions), [skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills)) | Copy `.github/skills/` into the repository. Add the content of `.github/copilot-instructions.md` to its repository instructions. |
| Codex ([AGENTS.md](https://developers.openai.com/codex/guides/agents-md/), [skills](https://developers.openai.com/codex/skills/)) | Copy `.agents/skills/` into the repository. Add the content of `AGENTS.md` to its root instructions. If the root contains an `AGENTS.override.md`, Codex ignores the root `AGENTS.md`, so add the content to the override file. |
| Kiro ([steering](https://kiro.dev/docs/steering/), [skills](https://kiro.dev/docs/skills/)) | Copy `.kiro/skills/` and `.kiro/steering/secure-development.md` into the workspace. The steering file is always included. |

In Claude Code, `security-code-review` runs in a separate subagent. The other targets run it in the implementing session, so it reviews that session's own work.

Merge the package with the project's existing instructions and skills. On updates, replace the previously generated content and keep the project's own guidance.

To try it, start a fresh session and ask “Add a CSV export for invoices.” `secure-development` should list the applicable SEC rule IDs before the first edit. The [implementation plan](docs/implementation-plan.md) lists the remaining pilot cases.

Threat modeling writes feature requirements to `docs/threat-models/<feature>.md` in the product repository, in the [threat model format](skills/threat-modeling/FORMAT.md). Later sessions find the file through its affected paths. A rule exception needs acceptance by a code owner of the affected code, so assign code owners in each product repository and require their review on the default branch.

## Enforce what the rules assume

The rules steer the agent but enforce nothing. Back them with controls in each product's platform.

| Rule | Control |
|---|---|
| SEC-05 | Secret scanning that rejects pushes. CI secrets stored masked; those used to deploy or publish available only on protected branches. |
| SEC-06, SEC-10 | Read-only registry credentials for build jobs. Where an internal registry is the only allowed source, package manager configuration and blocked egress to public registries. |
| SEC-08 | Branch protection, and code owner review for CI configuration. |
| SEC-11 | Dependency audit in CI that fails on known vulnerabilities. |
| TASK-02 | Managed agent settings for sandbox, permissions, and hooks that users cannot override. |
| TASK-05 | Restricted roles for merging, deploying, and publishing. Approval rules in the agent's permission settings. |

## Release the Claude Code plugin

1. Set the new `version` in `adapters/claude/plugins/secure-coding/.claude-plugin/plugin.json`. Claude Code updates an installed plugin only when its version changes.
2. Push the tag `vX.Y.Z` with the same version. The [publish workflow](.github/workflows/publish-claude.yml) runs `scripts/check.py`, builds the plugin, commits it to the `dist/claude` branch, and tags that commit `claude-vX.Y.Z`. It refuses a tag that does not match the version or already exists.

The plugin's hooks run commands on every machine that installs it, so whoever can change the distribution can run code there. Allow only release managers to push `v*` tags. Allow only the workflow to write `dist/claude` and `claude-v*` tags. Require reviewed pull requests for the default branch.

## Roll out with managed settings

Deliver this as `managed-settings.json` through device management: `/etc/claude-code/` on Linux, `/Library/Application Support/ClaudeCode/` on macOS, `C:\Program Files\ClaudeCode\` on Windows.

```json
{
  "extraKnownMarketplaces": {
    "engineering": {
      "source": { "source": "git", "url": "https://github.com/your-org/secure-development.git", "ref": "claude-v0.1.0" },
      "autoUpdate": true
    }
  },
  "enabledPlugins": { "secure-coding@engineering": true }
}
```

Managed settings take precedence, so users cannot turn the plugin off. To roll out a release, change `ref`. A pilot group can receive a newer `ref` first.

## Security review in CI

Copy [the workflow template](templates/github/security-review.yml) to `.github/workflows/` in the product repository and replace the repository and release tag. It needs the `ANTHROPIC_API_KEY` secret, and the Claude GitHub App posts the comments. The workflow prepares the diff itself, so the model gets no shell. It reads untrusted pull request content and may only read the workspace and post inline comments. Treat its result as advice, not as a merge gate.
