# Innodata AI Hackathon 2026 — Submission Kit
**Track 1: Coding Task Factory**  
**Project:** ClickForge — Automated Coding Task Factory for Harbor v0.25.x  
**Repository Target:** `https://github.com/pallets/click` (base commit: `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`, Tag: `8.5.1`)  

---

## 1. Prototype Brief (Mandatory Portal Field — Max 1024 Characters)

ClickForge is an automated benchmark task factory that synthesizes, validates, and packages production-grade coding tasks for the official Harbor v0.25.x benchmark framework. Target: pallets/click (Python 3.11+, pytest).

Unlike traditional synthetic benchmarks that generate fragile bug-fix tasks, ClickForge enforces a strict new-feature-only scope spanning 6 distinct Click subsystems: mutually exclusive options, human duration parsing, group command aliases, envvar prefix precedence, categorized option groups, and group lifecycle middleware.

ClickForge executes an automated 4-Gate verification engine in isolated Git worktrees: Gate 1 (clean baseline regression), Gate 2 (Nop verifier: reward = 0.0), Gate 3 (Oracle verifier: reward = 1.0), and Gate 4 (mutation kill rate = 100%). It produces complete, Dockerized Harbor v0.25.x task packages (task.toml, instruction.md, Dockerfile, solve.sh, grade.py, test.sh, fail_to_pass.json, pass_to_pass.json) with 0 static lint findings.

---

## 2. Tech Stack (Mandatory Portal Field — Max 1024 Characters)

- Python 3.11 / 3.12 (core pipeline runtime, AST parsing, subprocess automation)
- pallets/click (target benchmark repository, CLI framework, AST inspection)
- Harbor v0.25.x (official evaluation framework, task.toml v1.0 schema, linter, test runner)
- Pytest 9.2.x (test execution, SWE-bench style node ID selectors, JUnit XML grading)
- Git & Git Worktrees (isolated headless verification, baseline checkout, patch synthesis)
- Pydantic v2 (task schema validation, metadata guarantees, Harbor TOML models)
- Rich & Click (production CLI with table outputs, status pills, and pipeline commands)
- Jinja2 & HTML5/CSS3 (interactive responsive validation dashboard generation)
- Docker & python:3.11-slim (reproducible container builds, pinned SHA-256 digests, offline execution)
- Ruff (code style, static analysis, PEP 8 linting)

---

## 3. Pinned Baseline Commit Verification
- **Target Repository:** `https://github.com/pallets/click`
- **Release Tag:** `8.5.1`
- **Base Commit Hash (40-char SHA):** `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`
- **License:** `BSD-3-Clause`
- **Existing Pytest Suite:** 2350 passed, 108 skipped, 1 xfailed (0 failures, 0 errors)
- **Upstream Feature Collisions:** 0 across all 6 target feature subsystems

---

## 4. 6 Generated & Verified Benchmark Tasks Summary

| Task ID | Difficulty | Subsystem | Files Changed | Fail-to-Pass Tests | Status |
|---|---|---|---|:---:|:---:|
| `click-option-mutually-exclusive` | Easy | Option Parsing & Validation | `src/click/core.py` | 6 | PASSED (4/4) |
| `click-duration-param-type` | Easy | Custom Parameter Type | `src/click/types.py`, `src/click/__init__.py` | 6 | PASSED (4/4) |
| `click-group-command-aliases` | Medium | Command Resolution & Help | `src/click/core.py` | 6 | PASSED (4/4) |
| `click-envvar-prefix-precedence` | Medium | Context & Config Precedence | `src/click/core.py` | 6 | PASSED (4/4) |
| `click-option-groups-help` | Medium | Help Formatting & CLI UX | `src/click/core.py` | 5 | PASSED (4/4) |
| `click-group-lifecycle-hooks` | Hard | Execution Pipeline & Middleware | `src/click/core.py` | 6 | PASSED (4/4) |

---

## 5. Exact Harbor v0.25.x Reproduction Commands

```bash
# Verify harbor version and lint all 6 generated task packages
harbor --version
harbor lint generated_tasks/*

# Execute Nop check on all tasks (confirms reward == 0.0)
harbor run -p generated_tasks/click-option-mutually-exclusive -a nop -k 1 -o harbor_runs/nop_task1 -y
harbor run -p generated_tasks/click-duration-param-type -a nop -k 1 -o harbor_runs/nop_task2 -y
harbor run -p generated_tasks/click-group-command-aliases -a nop -k 1 -o harbor_runs/nop_task3 -y
harbor run -p generated_tasks/click-envvar-prefix-precedence -a nop -k 1 -o harbor_runs/nop_task4 -y
harbor run -p generated_tasks/click-option-groups-help -a nop -k 1 -o harbor_runs/nop_task5 -y
harbor run -p generated_tasks/click-group-lifecycle-hooks -a nop -k 1 -o harbor_runs/nop_task6 -y

# Execute Oracle check on all tasks (confirms reward == 1.0)
harbor run -p generated_tasks/click-option-mutually-exclusive -a oracle -k 1 -o harbor_runs/oracle_task1 -y
harbor run -p generated_tasks/click-duration-param-type -a oracle -k 1 -o harbor_runs/oracle_task2 -y
harbor run -p generated_tasks/click-group-command-aliases -a oracle -k 1 -o harbor_runs/oracle_task3 -y
harbor run -p generated_tasks/click-envvar-prefix-precedence -a oracle -k 1 -o harbor_runs/oracle_task4 -y
harbor run -p generated_tasks/click-option-groups-help -a oracle -k 1 -o harbor_runs/oracle_task5 -y
harbor run -p generated_tasks/click-group-lifecycle-hooks -a oracle -k 1 -o harbor_runs/oracle_task6 -y
```
