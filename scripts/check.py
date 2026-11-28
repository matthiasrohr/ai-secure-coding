"""Check skills and rules, then build every target into a temporary directory."""

import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
TARGETS = ("claude", "copilot", "codex", "kiro")
RULE_ID = re.compile(r"\b[A-Z]+-\d{2}\b")
SKILL_REF = re.compile(r"`([a-z]+(?:-[a-z]+)+)`")


def check_sources(errors):
    rule_ids = re.findall(r"^- ([A-Z]+-\d{2}) ", (ROOT / "securityrules.md").read_text(encoding="utf-8"), re.M)
    errors += [f"securityrules.md: duplicate rule ID {i}" for i in sorted(set(rule_ids)) if rule_ids.count(i) > 1]

    skills = {path.parent.name: path for path in ROOT.glob("skills/*/SKILL.md")}
    for name, path in skills.items():
        text = path.read_text(encoding="utf-8")
        header = re.match(r"---\n(.*?)\n---\n", text, re.S)
        fields = dict(line.split(": ", 1) for line in header.group(1).splitlines() if ": " in line) if header else {}
        description = fields.get("description", "")
        if fields.get("name") != name or not description or ": " in description:
            errors.append(f"{path.relative_to(ROOT)}: needs name {name} and a description without ': '")
        for link in re.findall(r"\]\(([^)]+)\)", text):
            if "://" not in link and not (path.parent / link).exists():
                errors.append(f"{path.relative_to(ROOT)}: broken link {link}")

    for path in [*skills.values(), ROOT / "instructions/entrypoint.md"]:
        for ref in sorted(set(SKILL_REF.findall(path.read_text(encoding="utf-8"))) - skills.keys()):
            errors.append(f"{path.relative_to(ROOT)}: unknown skill {ref}")

    for path in [*skills.values(), ROOT / "instructions/entrypoint.md", *ROOT.glob("*.md"), *ROOT.glob("docs/*.md")]:
        for rule_id in sorted(set(RULE_ID.findall(path.read_text(encoding="utf-8"))) - set(rule_ids)):
            errors.append(f"{path.relative_to(ROOT)}: unknown rule ID {rule_id}")
    return len(skills)


def check_claude(errors, output):
    plugin = output / "plugins/secure-coding"
    manifests = [output / ".claude-plugin/marketplace.json", plugin / ".claude-plugin/plugin.json"]
    for path in [*manifests, plugin / "hooks/hooks.json", plugin / "subagent-context.json"]:
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            errors.append(f"build claude: {path.relative_to(output)}: {error}")
    hooks = (plugin / "hooks/hooks.json").read_text(encoding="utf-8")
    for name in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\"\\]+)", hooks):
        if not (plugin / name).exists():
            errors.append(f"build claude: hook reads missing file {name}")
    names = {skill.parent.name for skill in (plugin / "skills").glob("*/SKILL.md")}
    context = (plugin / "context.md").read_text(encoding="utf-8")
    for ref in sorted(set(SKILL_REF.findall(context)) & names):
        errors.append(f"build claude: context.md names {ref} without the plugin prefix")


def check_builds(errors, skill_count):
    with tempfile.TemporaryDirectory() as tmp:
        for target in TARGETS:
            output = Path(tmp) / target
            build = [sys.executable, ROOT / "scripts/build.py", target, output]
            run = subprocess.run(build, capture_output=True, text=True)
            if run.returncode:
                errors.append(f"build {target}: {run.stderr.strip()}")
                continue
            built = list(output.rglob("SKILL.md"))
            if len(built) != skill_count:
                errors.append(f"build {target}: {len(built)} of {skill_count} skills")
            if built:
                skills_dir = built[0].parents[1]
                errors += [f"build {target}: hidden file {p.relative_to(output)}" for p in skills_dir.rglob(".*")]
            if target == "claude":
                check_claude(errors, output)


def main():
    errors = []
    check_builds(errors, check_sources(errors))
    if errors:
        sys.exit("\n".join(errors))
    print("All checks passed.")


if __name__ == "__main__":
    main()
