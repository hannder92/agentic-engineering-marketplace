# Agentic Engineering Marketplace

Cross-tool, AI-first full-stack engineering skills and lean Spec-Driven Delivery (SDD) bundles built on the open [Agent Skills](https://agentskills.io) standard.

Designed to work identically across **Claude Code**, **OpenAI Codex**, and **Google Gemini CLI / Antigravity** from a single canonical source.

## Plugin Bundles (6 bundles · 37 skills)

| Bundle | Skills | Focus |
| --- | :---: | --- |
| `core-engineering` | 6 | `agentic-engineer-it`, `fullstack-orchestration`, `sdd`, `architecture`, `adr`, `evals-scaffold` |
| `quality-gates` | 7 | `pr-review`, `pr-create`, `pr-resolve`, `design-gate`, `feature-e2e-test`, `test-gate`, `perf-audit` |
| `product-planning` | 6 | `project-evaluate`, `project-planning`, `project-planning-product`, `project-planning-ux`, `project-planning-engineering`, `project-planning-ai` |
| `backend-infra` | 7 | `backend-node`, `backend-go`, `backend-jvm`, `api-standards`, `observability-standards`, `deployment`, `ai-engineering` |
| `frontend-web` | 3 | `frontend-engineering`, `frontend-vue`, `astro` |
| `language-standards` | 8 | `typescript-standards`, `python-standards`, `go-standards`, `java-standards`, `kotlin-standards`, `rust-standards`, `sql-standards`, `shell-standards` |

## Installation

### Claude Code (Native Plugin Marketplace)

```bash
/plugin marketplace add hannder92/agentic-engineering-marketplace
/plugin install core-engineering@agentic-engineering
/plugin install quality-gates@agentic-engineering
```

### OpenAI Codex · Gemini CLI · Antigravity · Cursor (`skills.sh` CLI)

```bash
# Install individual skills into your active agent(s)
npx skills add hannder92/agentic-engineering-marketplace --skill sdd
npx skills add hannder92/agentic-engineering-marketplace --skill agentic-engineer-it

# Or list and pick interactively
npx skills add hannder92/agentic-engineering-marketplace
```

### Antigravity (Local or Workspace Plugin Bundle)

Each directory under `plugins/<bundle>/` ships a compliant `plugin.json` manifest:

```bash
# User-global plugin
ln -s /path/to/agentic-engineering-marketplace/plugins/core-engineering \
  ~/.gemini/config/plugins/core-engineering

# Or workspace-scoped plugin
cp -rL plugins/core-engineering <your-repo>/.agents/plugins/core-engineering
```

## Repository Architecture

```text
.
├── .claude-plugin/marketplace.json   # Claude Code / Codex marketplace catalog
├── skills/<name>/SKILL.md            # Canonical source of truth (37 skills, skills.sh compatible)
├── plugins/<bundle>/                 # 6 modular bundles (zero file duplication)
│   ├── plugin.json                   # Antigravity plugin manifest
│   ├── .claude-plugin/plugin.json    # Claude Code / Codex plugin manifest
│   ├── README.md
│   └── skills/<name> -> ../../../skills/<name>
├── scripts/validate.py               # Deterministic CI & local validator
└── .github/workflows/ci.yml          # Validation + gitleaks secret scanning
```

## Validation

Run before committing or opening a PR:

```bash
python3 scripts/validate.py
gitleaks git --staged
```

## License

[MIT](LICENSE)
