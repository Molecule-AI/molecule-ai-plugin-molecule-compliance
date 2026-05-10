"""Tests for molecule-compliance plugin (skills-based, no runtime hooks)."""
import os
import sys
import yaml
import json

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)


# ---- plugin.yaml validation ----

def test_plugin_yaml_exists_and_valid():
    """plugin.yaml is present and valid YAML."""
    path = os.path.join(PROJECT_ROOT, "plugin.yaml")
    assert os.path.isfile(path), f"plugin.yaml not found at {path}"
    with open(path) as f:
        data = yaml.safe_load(f)
    assert data is not None


def test_plugin_yaml_required_fields():
    """plugin.yaml has required fields: name, version, description."""
    with open(os.path.join(PROJECT_ROOT, "plugin.yaml")) as f:
        data = yaml.safe_load(f)
    for field in ["name", "version", "description"]:
        assert field in data, f"Missing required field: {field}"
        assert data[field], f"Field '{field}' must not be empty"


def test_plugin_yaml_version_format():
    """version field is numeric (e.g. 1.0.0)."""
    with open(os.path.join(PROJECT_ROOT, "plugin.yaml")) as f:
        data = yaml.safe_load(f)
    v = str(data["version"])
    assert all(c in "0123456789." for c in v), f"Invalid version format: {v}"


def test_plugin_yaml_runtimes_list():
    """runtimes is a list."""
    with open(os.path.join(PROJECT_ROOT, "plugin.yaml")) as f:
        data = yaml.safe_load(f)
    runtimes = data.get("runtimes", [])
    assert isinstance(runtimes, list), f"runtimes must be list, got {type(runtimes).__name__}"
    assert len(runtimes) > 0, "At least one runtime must be declared"


def test_plugin_yaml_supports_claude_code():
    """runtimes includes claude_code."""
    with open(os.path.join(PROJECT_ROOT, "plugin.yaml")) as f:
        data = yaml.safe_load(f)
    runtimes = data.get("runtimes", [])
    assert "claude_code" in runtimes, "Must support claude_code runtime"


def test_plugin_yaml_has_owasp_tag():
    """tags include 'owasp' or 'compliance'."""
    with open(os.path.join(PROJECT_ROOT, "plugin.yaml")) as f:
        data = yaml.safe_load(f)
    tags = data.get("tags", [])
    assert any(t in tags for t in ["owasp", "compliance", "security"]), \
        f"Tags should include owasp/compliance/security; got: {tags}"


def test_plugin_yaml_has_skills_defined():
    """skills list is present and references owasp-agentic."""
    with open(os.path.join(PROJECT_ROOT, "plugin.yaml")) as f:
        data = yaml.safe_load(f)
    skills = data.get("skills", [])
    assert isinstance(skills, list), f"skills must be list, got {type(skills).__name__}"
    assert "owasp-agentic" in skills, "Must reference owasp-agentic skill"


# ---- No hooks/ or adapters/ by design ----

def test_no_hooks_directory():
    """No hooks/ directory — compliance is a config+skills plugin, not a hooks plugin."""
    hooks_dir = os.path.join(PROJECT_ROOT, "hooks")
    assert not os.path.isdir(hooks_dir), \
        "compliance plugin should not have hooks/ — remove if accidentally added"


def test_no_adapters_directory():
    """No adapters/ directory — compliance activates via config, not runtime installer."""
    adapters_dir = os.path.join(PROJECT_ROOT, "adapters")
    assert not os.path.isdir(adapters_dir), \
        "compliance plugin should not have adapters/ — remove if accidentally added"


# ---- skills/ directory exists ----

def test_skills_directory_exists():
    """skills/ directory is present."""
    skills_dir = os.path.join(PROJECT_ROOT, "skills")
    assert os.path.isdir(skills_dir), "skills/ directory must exist"


def test_owasp_agentic_skill_exists():
    """skills/owasp-agentic/ directory and SKILL.md are present."""
    skill_dir = os.path.join(PROJECT_ROOT, "skills", "owasp-agentic")
    assert os.path.isdir(skill_dir), "skills/owasp-agentic/ must be a directory"
    skill_md = os.path.join(skill_dir, "SKILL.md")
    assert os.path.isfile(skill_md), "skills/owasp-agentic/SKILL.md must exist"


# ---- SKILL.md content checks ----

def test_skill_md_starts_with_heading():
    """SKILL.md contains a markdown heading (#) after frontmatter."""
    skill_md = os.path.join(PROJECT_ROOT, "skills", "owasp-agentic", "SKILL.md")
    with open(skill_md) as f:
        lines = f.readlines()
    # Skip frontmatter (lines between opening and closing ---)
    idx = 0
    if lines and lines[0].strip() == "---":
        idx = 1
        while idx < len(lines) and lines[idx].strip() != "---":
            idx += 1
        idx += 1  # skip closing ---
    # Now find first non-blank line
    while idx < len(lines):
        stripped = lines[idx].strip()
        if stripped.startswith("#"):
            return  # found heading
        if stripped:  # non-blank, non-heading
            break
        idx += 1
    assert False, "SKILL.md should contain a '#' heading after frontmatter"


def test_skill_md_covers_owasp_table():
    """SKILL.md contains an OWASP coverage table."""
    skill_md = os.path.join(PROJECT_ROOT, "skills", "owasp-agentic", "SKILL.md")
    with open(skill_md) as f:
        content = f.read()
    assert "OWASP" in content or "oa-01" in content.lower() or "OA-01" in content, \
        "SKILL.md should reference OWASP coverage"


def test_skill_md_documents_prompt_injection():
    """SKILL.md documents prompt injection detection."""
    skill_md = os.path.join(PROJECT_ROOT, "skills", "owasp-agentic", "SKILL.md")
    with open(skill_md) as f:
        content = f.read().lower()
    assert "prompt" in content and "inject" in content, \
        "SKILL.md should document prompt injection handling"


def test_skill_md_documents_agency_limits():
    """SKILL.md documents agency/loop limits."""
    skill_md = os.path.join(PROJECT_ROOT, "skills", "owasp-agentic", "SKILL.md")
    with open(skill_md) as f:
        content = f.read().lower()
    assert "agency" in content or "loop" in content or "tool call" in content, \
        "SKILL.md should document excessive agency limits"


def test_skill_md_has_when_to_install_section():
    """SKILL.md has a 'When to install' or equivalent guidance section."""
    skill_md = os.path.join(PROJECT_ROOT, "skills", "owasp-agentic", "SKILL.md")
    with open(skill_md) as f:
        content = f.read()
    assert "when to install" in content.lower() or "install" in content.lower(), \
        "SKILL.md should explain when to activate the plugin"


# ---- known-issues.md ----

def test_known_issues_md_exists():
    """known-issues.md is present."""
    ki = os.path.join(PROJECT_ROOT, "known-issues.md")
    assert os.path.isfile(ki), "known-issues.md must exist"


def test_known_issues_md_has_ci_note():
    """known-issues.md mentions the CI runner gap."""
    ki = os.path.join(PROJECT_ROOT, "known-issues.md")
    with open(ki) as f:
        content = f.read().lower()
    assert "ci" in content or "runner" in content or "gitea actions" in content, \
        "known-issues.md should document CI runner status"


# ---- README.md ----

def test_readme_exists():
    """README.md is present."""
    readme = os.path.join(PROJECT_ROOT, "README.md")
    assert os.path.isfile(readme), "README.md must exist"


def test_readme_has_install_section():
    """README.md has an install/config section."""
    readme = os.path.join(PROJECT_ROOT, "README.md")
    with open(readme) as f:
        content = f.read().lower()
    assert "install" in content or "config" in content or "compliance" in content, \
        "README.md should explain how to install/enable compliance"


# ---- CI validate-plugin.py ----

def test_validate_plugin_script_passes():
    """validate-plugin.py (from molecule-ci) passes for this repo."""
    import subprocess
    result = subprocess.run(
        ["python3", os.path.join(PROJECT_ROOT, "..", "molecule-ci", ".molecule-ci", "scripts", "validate-plugin.py")],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"validate-plugin.py failed:\nstdout: {result.stdout}\nstderr: {result.stderr}"


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])