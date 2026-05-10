# Known Issues — molecule-compliance

---

## Compliance plugin has no hooks/ or adapters/ (by design)

**State**: accepted — not a bug.

The plugin activates OWASP compliance primitives (`sanitize_input`,
`check_agency_limits`) via workspace config in `config.yaml`. It ships
no Claude Code hooks (`hooks/`) or runtime installers (`adapters/`).
This is intentional: compliance is a config+skills plugin, not a
runtime-hooks plugin.

The CI (`validate-plugin.yml`) passes because the plugin contains
`skills/owasp-agentic/`, which satisfies the "plugin must contain at
least one of: SKILL.md, hooks/, skills/, rules/" check.

No action needed. Documented here to prevent future cleanup PRs from
removing this as "unused boilerplate."

---

## Gitea Actions CI runner not yet available

**State**: acknowledged. See molecule-ai-plugin-molecule-freeze-scope
tracker issue.

The `.github/workflows/ci.yml` declares the `validate-plugin.yml`
workflow (from `molecule-ai/molecule-ci`), but the Gitea Actions runner
is not yet provisioned in this installation. CI will not run on push/PR
until the runner is set up by the ops team.

Working locally: run `python3 .molecule-ci/scripts/validate-plugin.py`
from the repo root (requires `pip install pyyaml`).

---

## Reporting

Use the Molecule-AI/internal issue tracker. Tag with `plugin-molecule-compliance`.