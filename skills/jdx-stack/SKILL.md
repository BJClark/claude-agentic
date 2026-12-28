---
name: jdx-stack
description: >-
  Rewrites legacy shell commands and config patterns (nvm, pyenv, rbenv, asdf,
  direnv, .envrc, Makefile, npm/yarn scripts, nohup, &, kill $(lsof ...),
  docker compose up -d, plaintext .env secrets, npm install -g) into jdx stack
  equivalents using mise, pitchfork, and fnox. Use when constructing dev/build/
  service/env/secret commands or configs in projects using or migrating to the
  jdx stack (e.g. "convert nvm/pyenv to mise", "replace nohup with pitchfork",
  "move .env secrets to fnox"). Do not use for unrelated runtime debugging (use
  debug-issue).
metadata:
  category: specialized
  arguments: "[command-or-config-request]"
---

# jdx Stack Command Guide

Prefer declarative TOML config (`mise.toml`, `pitchfork.toml`, `fnox`) over imperative legacy tooling.

```text
Detect mise.toml / pitchfork.toml → Map legacy command to jdx equivalent → Provide minimal TOML if absent
```

## Rules & Inline Contracts

| Rule | Exact Contract / Why |
|---|---|
| **Detect config first** | Check repo root for `mise.toml`, `.mise.toml`, `mise.local.toml`, and `pitchfork.toml` before recommending commands. |
| **No mixed toolchains** | Consolidate versions, env vars, and tasks inside `mise.toml`—never mix `.envrc`, `.nvmrc`/`.python-version`, or `Makefile` alongside it. |
| **No plaintext secrets** | Keep secrets out of `.env` and `mise.toml [env]`; use `fnox` encrypted/remote references. |
| **No manual daemons** | Manage background dev services with `pitchfork`, never `&`, `nohup`, or `lsof` kills. |

## Substitution Table

| Legacy | jdx equivalent | Notes |
|---|---|---|
| `nvm` / `pyenv` / `rbenv` / `asdf` install/use | `mise use <tool>@<ver>` | Unified pin in `mise.toml [tools]` |
| `asdf global` / `npm install -g` | `mise use --global <tool>@<ver>` | System-wide default |
| `.nvmrc` / `.python-version` / `.ruby-version` | `mise.toml [tools]` | Single config file |
| `.envrc` / `direnv allow` | `mise.toml [env]` | Auto-activates on `cd` |
| `make <t>` / `npm run <t>` / `yarn <t>` / `Makefile` | `mise run <t>` (`[tasks]`) | Inherits mise env & tools |
| `cmd &` / `nohup` / `docker compose up -d` | `pitchfork start [name]` | Managed service lifecycle |
| `kill $(lsof -ti:8080)` / `ps aux \| grep` | `pitchfork stop <name>` / `status` | Clean stop & inspection |
| Plain `.env` secrets / `export AWS_SECRET=...` | `fnox` encrypted / remote refs | Loaded automatically with mise |

## Minimal Templates

**`mise.toml`**:
```toml
[tools]
node = "20"

[env]
NODE_ENV = "development"

[tasks.dev]
run = "node src/index.js"
```

**`pitchfork.toml`**:
```toml
[processes.api]
run = "mise run dev"

[processes.db]
run = "docker compose up postgres"
```
