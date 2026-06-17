from pathlib import Path
import validate


def test_parse_frontmatter_reads_yaml():
    md = "---\nname: foo\ndescription: 'SOP: bar'\n---\n# body\n"
    fm = validate.parse_frontmatter(md)
    assert fm["name"] == "foo"
    assert fm["description"] == "SOP: bar"


def test_parse_frontmatter_no_block_returns_empty():
    assert validate.parse_frontmatter("# just a heading\n") == {}


def test_collect_deps_flattens_all_subkeys():
    fm = {"dependencies": {"tactics": ["t1"], "sops": ["s1", "s2"],
                           "skills": ["compiler"]}}
    assert validate.collect_deps(fm) == {"t1", "s1", "s2", "compiler"}


def test_check_repo_clean(tmp_path):
    skills = tmp_path / "skills"
    _mk(skills, "campaign-x", {"name": "campaign-x", "type": "campaign",
        "dependencies": {"tactics": ["tactic-y"], "sops": ["present-and-ask"]}})
    _mk(skills, "tactic-y", {"name": "tactic-y", "type": "tactic",
        "dependencies": {"sops": ["sop-z"]}})
    _mk(skills, "sop-z", {"name": "sop-z", "type": "sop", "dependencies": {}})
    assert validate.check_repo(str(skills)) == []


def test_check_repo_flags_missing_local_dep(tmp_path):
    skills = tmp_path / "skills"
    _mk(skills, "tactic-y", {"name": "tactic-y", "type": "tactic",
        "dependencies": {"sops": ["does-not-exist"]}})
    errs = validate.check_repo(str(skills))
    assert any("does-not-exist" in e for e in errs)


def test_check_repo_external_name_is_allowed(tmp_path):
    skills = tmp_path / "skills"
    _mk(skills, "wrap", {"name": "wrap", "type": "sop",
        "dependencies": {"skills": ["compiler", "rigor-reviewer"]}})
    assert validate.check_repo(str(skills)) == []


def _mk(skills_dir, name, fm):
    import yaml
    d = skills_dir / name
    d.mkdir(parents=True)
    (d / "SKILL.md").write_text(
        "---\n" + yaml.safe_dump(fm, sort_keys=False) + "---\n# " + name + "\n",
        encoding="utf-8")
