# Agentic Engineering Marketplace

Cross-tool, AI-first full-stack engineering skills and lean Spec-Driven Delivery (SDD) bundles built on the open [Agent Skills](https://agentskills.io) standard.

Designed to work identically across **Claude Code**, **OpenAI Codex**, and **Google Gemini CLI / Antigravity** from self-contained, zero-symlink plugin bundles.

## Plugin Bundles (6 bundles · 31 skills)

| Bundle | Skills | Focus |
| --- | :---: | --- |
| `core-engineering` | 5 | `agentic-engineer-it` (+ multi-layer routing), `sdd`, `architecture`, `adr`, `evals-scaffold` |
| `quality-gates` | 6 | `pr-review`, `pr-create` (+ `--resolve` mode), `design-gate`, `feature-e2e-test`, `test-gate`, `perf-audit` |
| `product-planning` | 2 | `project-evaluate`, `project-planning` (`--product`/`--ux`/`--engineering`/`--ai` progressive slices) |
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

# Or list and pick interactively (auto-discovers all 31 skills)
npx skills add hannder92/agentic-engineering-marketplace
```

### Antigravity (Local or Workspace Plugin Bundle)

Each directory under `plugins/<bundle>/` is self-contained and ships a compliant `plugin.json` manifest:

```bash
# Workspace-scoped plugin
cp -r plugins/core-engineering <your-repo>/.agents/plugins/core-engineering
```

## Repository Architecture

```text
.
├── .claude-plugin/marketplace.json   # Claude Code / Codex marketplace catalog
├── plugins/<bundle>/                 # 6 self-contained bundles (zero symlinks; Windows & cache safe)
│   ├── plugin.json                   # Antigravity plugin manifest
│   ├── .claude-plugin/plugin.json    # Claude Code / Codex plugin manifest
│   ├── README.md
│   └── skills/<name>/SKILL.md        # Canonical skill source (auto-discovered by npx skills)
├── scripts/validate.py               # Deterministic CI & local validator
├── tests/test_validate.py            # Validator unit tests
├── evals/                            # Fixed trigger & workflow eval suite (E1–E10)
└── .github/workflows/ci.yml          # Validation + unit tests + gitleaks
```

## Validation

Run before committing or opening a PR:

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
gitleaks git --staged
```

## License

[MIT](LICENSE)
