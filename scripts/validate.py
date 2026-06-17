"""Structure validator for the ara-from-context skill package.

Parses every skills/*/SKILL.md, flattens its dependency lists, and asserts
every referenced skill is either a sibling skill directory or a known
external skill (ARA compiler/rigor-reviewer + reused north-star dialogue SOPs).
Run: python validate.py <skills_dir>   (skills_dir REQUIRED, no default)
"""
import sys
from pathlib import Path
import yaml

EXTERNAL_ALLOW = {"compiler", "rigor-reviewer",
                  "present-and-ask", "present-candidates"}
_DEP_SUBKEYS = ("campaigns", "strategies", "tactics", "sops", "skills")


def parse_frontmatter(md_text: str) -> dict:
    if not md_text.startswith("---"):
        return {}
    end = md_text.find("\n---", 3)
    if end == -1:
        return {}
    block = md_text[3:end]
    return yaml.safe_load(block) or {}


def collect_deps(fm: dict) -> set:
    deps = set()
    for sub in _DEP_SUBKEYS:
        for name in (fm.get("dependencies", {}) or {}).get(sub, []) or []:
            deps.add(name)
    return deps


def check_repo(skills_dir: str) -> list:
    root = Path(skills_dir)
    local = {p.name for p in root.iterdir() if p.is_dir()}
    errors = []
    for d in sorted(local):
        skill_md = root / d / "SKILL.md"
        if not skill_md.exists():
            errors.append(f"{d}: missing SKILL.md")
            continue
        fm = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        if fm.get("name") != d:
            errors.append(f"{d}: frontmatter name '{fm.get('name')}' != dir")
        for dep in sorted(collect_deps(fm)):
            if dep not in local and dep not in EXTERNAL_ALLOW:
                errors.append(f"{d}: unresolved dependency '{dep}'")
    return errors


def main(argv):
    if len(argv) != 2:
        print("usage: python validate.py <skills_dir>", file=sys.stderr)
        return 2
    errs = check_repo(argv[1])
    if errs:
        for e in errs:
            print("ERROR:", e)
        return 1
    n = sum(1 for p in Path(argv[1]).iterdir() if p.is_dir())
    print(f"OK: {n} skills, closure clean")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
