# Domain Design

Skills for working out what to build before anyone writes code. They ask you questions, then save what you decide as Markdown and YAML in the folder you're working in.

| Skill | What it does |
|---|---|
| `ddd` | Walks through all seven domain-driven design steps, stopping after each one |
| `ddd-align` to `ddd-plan` | The same steps, one at a time |
| `grill-me` | Stress-tests a plan, spec or ticket, one question at a time |
| `ubiquitous-language` | Builds a glossary and settles terms people use differently |
| `pm`, `pm-synthesize` | Turns a story map from the jeff plugin into a build plan for Linear |
| `write-artifact` | Saves decision records and other documents; the other skills call it |

## Install

- **Claude Desktop and claude.ai:** add the marketplace `BJClark/claude-agentic`, then install Domain Design. Work in a folder, so each step can read what the last one saved.
- **Claude Code:** `/plugin install domain-design --marketplace BJClark/claude-agentic`. Or run `scripts/install.sh` in the repository, which installs these with the rest of the skills. If you also have the plugin on your claude.ai account, turn off the second copy with `claude plugin disable domain-design@synced`.

## Good to know

- Three sub-agents do the heavy reading in the domain-driven design steps. Chat may not load them; Cowork and Claude Code do.
- The glossary checker needs Python 3.
- Some skills suggest `/create-plan`, `/tech-spec` or `/implement-plan` next. Those are coding skills in the same repository, for Claude Code only.
- The plugin sends nothing anywhere itself. It writes files to your folder.
