"""Build an agent-specific package from shared skills and security rules."""

import argparse
import json
from pathlib import Path
import shutil
import tempfile


ROOT = Path(__file__).resolve().parents[1]
PROJECT_TARGETS = {
    "copilot": (".github/skills", ".github/copilot-instructions.md"),
    "codex": (".agents/skills", "AGENTS.md"),
    "kiro": (".kiro/skills", ".kiro/steering/secure-development.md"),
}
CLAUDE_SKILL_FRONTMATTER = {
    # Review in a fresh subagent and wait for its result.
    "security-code-review": "context: fork\nbackground: false\n",
}


def build(target, package):
    entry = (ROOT / "instructions/entrypoint.md").read_text(encoding="utf-8")
    rules = (ROOT / "securityrules.md").read_text(encoding="utf-8")
    context = entry + "\n" + rules
    if target == "claude":
        shutil.copytree(ROOT / "adapters/claude", package, dirs_exist_ok=True)
        project = package / "plugins/secure-coding"
        skills = project / "skills"
        for skill in (ROOT / "skills").glob("*/SKILL.md"):
            name = skill.parent.name
            context = context.replace(f"`{name}`", f"`secure-coding:{name}`")
        (project / "context.md").write_text(context, encoding="utf-8")
        # SubagentStart reads JSON only, so subagents get the same context in this form.
        hook = {"hookSpecificOutput": {"hookEventName": "SubagentStart", "additionalContext": context}}
        (project / "subagent-context.json").write_text(json.dumps(hook) + "\n", encoding="utf-8")
    else:
        project = package
        skill_dir, instruction_file = PROJECT_TARGETS[target]
        skills = project / skill_dir
        instructions = project / instruction_file
        instructions.parent.mkdir(parents=True, exist_ok=True)
        prefix = "---\ninclusion: always\n---\n\n" if target == "kiro" else ""
        instructions.write_text(prefix + context, encoding="utf-8")

    # Skip hidden files such as editor swap files.
    shutil.copytree(ROOT / "skills", skills, ignore=shutil.ignore_patterns(".*"))
    if target == "claude":
        for skill in skills.glob("*/SKILL.md"):
            body = skill.read_text(encoding="utf-8")
            for sibling in skills.iterdir():
                if sibling.is_dir():
                    body = body.replace(f"`{sibling.name}`", f"`secure-coding:{sibling.name}`")
            extra = CLAUDE_SKILL_FRONTMATTER.get(skill.parent.name)
            if extra:
                end = body.index("\n---\n", 3) + 1
                body = body[:end] + extra + body[end:]
            skill.write_text(body, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=["claude", *PROJECT_TARGETS])
    parser.add_argument("output", type=Path, help="New output directory")
    args = parser.parse_args()
    output = args.output.parent.resolve() / args.output.name
    sources = ("skills", "instructions", "adapters")
    if any(ROOT / source in output.parents for source in sources):
        parser.error("Choose an output directory outside the package sources")
    if output.exists() or output.is_symlink():
        parser.error(f"Output already exists: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        package = Path(tmp) / "package"
        package.mkdir()
        build(args.target, package)
        package.rename(output)


if __name__ == "__main__":
    main()
