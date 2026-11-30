# ClickForge — Automated Coding Task Factory for Harbor v0.25.x

[![Innodata AI Hackathon 2026](https://img.shields.io/badge/Innodata%20Hackathon-Track%201%3A%20Coding%20Task%20Factory-blue.svg)](https://github.com/pallets/click)
[![Harbor Specification](https://img.shields.io/badge/Harbor-v0.25.x%20Compliant-green.svg)](https://github.com/laude-ai/harbor)
[![Target Repo](https://img.shields.io/badge/Target-pallets%2Fclick%20%40%20cf19179e-orange.svg)](https://github.com/pallets/click)
[![Validation Status](https://img.shields.io/badge/4--Gate%20Validation-6%2F6%20PASSED%20(100%25)-brightgreen.svg)](reports/validation_report.md)
[![Mutation Kill Rate](https://img.shields.io/badge/Mutation%20Kill%20Rate-100.0%25%20(8%2F8)-success.svg)](reports/validation_report.md)

Production-grade automated coding benchmark task factory built for the **Innodata AI Hackathon 2026 (Track 1: Coding Task Factory)**. ClickForge analyzes, generates, validates, and packages benchmark feature-development tasks for `pallets/click` conforming strictly to official Harbor v0.25.x specifications.

---

## 1. Pinned Baseline Commit & Target Repository
- **Target Repository:** `https://github.com/pallets/click`
- **Release Tag:** `8.5.1` (latest stable release)
- **Base Commit Hash (40-char SHA):** `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`
- **License:** `BSD-3-Clause`
- **Baseline Pytest Suite:** 2,350 passed, 108 skipped, 1 xfailed (0 failures, 0 errors)
- **Upstream Feature Collisions:** 0 across all 6 target feature subsystems (verified by AST analysis)

---

## 2. The 6 Substantive Feature Benchmark Tasks

ClickForge enforces a **strict new-feature-only scope** (zero bug fixes, zero security vulnerabilities, zero runtime network dependencies) spanning 6 distinct subsystems and difficulty tiers:

| Task ID | Difficulty | Subsystem | Files Changed | Fail-to-Pass Tests | Status |
|---|---|---|---|:---:|:---:|
| `click-option-mutually-exclusive` | Easy | Option Parsing & Validation | `src/click/core.py` | 6 | **PASSED (4/4)** |
| `click-duration-param-type` | Easy | Custom Parameter Type | `src/click/types.py`, `src/click/__init__.py` | 6 | **PASSED (4/4)** |
| `click-group-command-aliases` | Medium | Command Resolution & Help | `src/click/core.py` | 6 | **PASSED (4/4)** |
| `click-envvar-prefix-precedence` | Medium | Context & Config Precedence | `src/click/core.py` | 6 | **PASSED (4/4)** |
| `click-option-groups-help` | Medium | Help Formatting & CLI UX | `src/click/core.py` | 5 | **PASSED (4/4)** |
| `click-group-lifecycle-hooks` | Hard | Execution Pipeline & Middleware | `src/click/core.py` | 6 | **PASSED (4/4)** |

---

## 3. Strict Harbor v0.25.x Package Standard

Every generated task folder in `generated_tasks/<task_id>/` contains exactly 5 compliant components:
1. `task.toml`: Harbor v0.25.x schema (`version = "1.0"`, `[metadata]` with pinned 40-char `base_commit`, `[verifier]`, `[agent]`, `[environment]`).
2. `instruction.md`: Unambiguous feature specification (Context, Public API, Edge Cases, Acceptance Criteria) with **zero leaks** of test or solution code.
3. `environment/Dockerfile`: `python:3.11-slim` container setup with pinned checkout, stripped git remotes/history, and completely offline execution.
4. `solution/solve.sh` + `reference.patch`: Unix LF line endings, robust directory resolution (`$(dirname "${BASH_SOURCE[0]}")`), and clean reference patch.
5. `tests/`: SWE-bench style `fail_to_pass.json`, `pass_to_pass.json`, `test_feature_<id>.py`, `grade.py` implementing official Innodata reward formula, and executable `test.sh`.

Static lint verification via `harbor lint generated_tasks/*` reports **0 findings** across all 6 tasks.

---

## 4. Four-Gate Verification & Mutation Engine

All tasks are verified in isolated Git worktrees against four rigorous gates:
1. **Gate 1 (Baseline Regression):** Verifies the original test suite passes without regressions.
2. **Gate 2 (Nop Verifier):** Verifies unpatched code receives strictly `reward == 0.0`.
3. **Gate 3 (Oracle Reference):** Verifies reference solution receives strictly `reward == 1.0`.
4. **Gate 4 (Mutation Sensitivity):** Verifies deliberately faulty mutants are killed:
   - **8 / 8 mutants killed (100.0% kill rate)**
   - Fractional reward scoring proven: `reward == 0.6667` when 4/6 feature tests pass
   - Zero-reward enforcement proven: `reward == 0.0000` when regression tests fail despite feature tests passing

---

## 5. Quickstart & CLI Commands

### Installation
```bash
# Clone and create virtual environment
python -m venv .venv
.\.venv\Scripts\activate   # Or source .venv/bin/activate on Linux

# Install dependencies and editable ClickForge package
pip install -e .
```

### Pipeline Execution
```bash
# 1. Initialize and verify pallets/click pinned commit
clickforge init-repo

# 2. Analyze AST for upstream symbol collisions
clickforge analyze

# 3. Generate and lint Harbor v0.25.x task packages
clickforge generate

# 4. Run 4-Gate verification sequence
clickforge validate

# 5. Run mutation testing suite (kill rate + fractional + regression proof)
clickforge mutate

# 6. Generate JSON, Markdown, and HTML validation reports
clickforge report

# 7. Package standalone task bundle ZIP
clickforge export

# Or execute full end-to-end pipeline in one command
clickforge run-all
```

---

## 6. Official Harbor Container Reproduction Commands

To run official evaluation via Harbor inside Docker containers:

```bash
# Verify harbor installation and lint task packages
harbor --version
harbor lint generated_tasks/*

# Nop evaluation on all 6 tasks (expected reward: 0.0)
harbor run -p generated_tasks/click-option-mutually-exclusive -a nop -k 1 -o harbor_runs/nop_task1 -y
harbor run -p generated_tasks/click-duration-param-type -a nop -k 1 -o harbor_runs/nop_task2 -y
harbor run -p generated_tasks/click-group-command-aliases -a nop -k 1 -o harbor_runs/nop_task3 -y
harbor run -p generated_tasks/click-envvar-prefix-precedence -a nop -k 1 -o harbor_runs/nop_task4 -y
harbor run -p generated_tasks/click-option-groups-help -a nop -k 1 -o harbor_runs/nop_task5 -y
harbor run -p generated_tasks/click-group-lifecycle-hooks -a nop -k 1 -o harbor_runs/nop_task6 -y

# Oracle evaluation on all 6 tasks (expected reward: 1.0)
harbor run -p generated_tasks/click-option-mutually-exclusive -a oracle -k 1 -o harbor_runs/oracle_task1 -y
harbor run -p generated_tasks/click-duration-param-type -a oracle -k 1 -o harbor_runs/oracle_task2 -y
harbor run -p generated_tasks/click-group-command-aliases -a oracle -k 1 -o harbor_runs/oracle_task3 -y
harbor run -p generated_tasks/click-envvar-prefix-precedence -a oracle -k 1 -o harbor_runs/oracle_task4 -y
harbor run -p generated_tasks/click-option-groups-help -a oracle -k 1 -o harbor_runs/oracle_task5 -y
harbor run -p generated_tasks/click-group-lifecycle-hooks -a oracle -k 1 -o harbor_runs/oracle_task6 -y
```

---

## 7. Project Structure

```
ClickForge-Innodata/
├── config/
│   └── baseline.json              # Pinned commit, tag, repo URL, license, test stats
├── docs/
│   ├── SUBMISSION_KIT.md          # Portal fields (Brief & Tech Stack <= 1024 chars), summary
│   ├── TECHNICAL_EXPLANATION.md   # Complete architectural deep dive and diagrams
│   └── DECK_CONTENT.md            # 11 hackathon presentation slides
├── generated_tasks/               # 6 Harbor v0.25.x benchmark task packages
│   ├── click-option-mutually-exclusive/
│   ├── click-duration-param-type/
│   ├── click-group-command-aliases/
│   ├── click-envvar-prefix-precedence/
│   ├── click-option-groups-help/
│   └── click-group-lifecycle-hooks/
├── exports/
│   └── clickforge_tasks.zip       # Standalone distribution archive
├── reports/
│   ├── validation_report.json     # Machine-readable validation & mutation metrics
│   ├── validation_report.md       # Formatted Markdown audit report
│   └── dashboard.html             # Interactive HTML/CSS health dashboard
├── src/clickforge/                # Core factory pipeline implementation
│   ├── analyzer.py                # AST inspection & symbol collision detection
│   ├── cli.py                     # Rich-powered command-line interface
│   ├── config.py                  # Pinned constants & Pydantic data schemas
│   ├── export.py                  # Task packaging and ZIP export utility
│   ├── harbor_runner.py           # Harbor environment inspection & command generator
│   ├── mutator.py                 # Mutation testing suite & sensitivity analysis
│   ├── packager.py                # Harbor v0.25.x file layout generator
│   ├── reporter.py                # JSON, Markdown, and HTML report generator
│   ├── tasks.py                   # 6 substantive feature definitions
│   └── validator.py               # 4-Gate isolated worktree verification engine
└── tests/                         # ClickForge unit test suite
    ├── test_cli.py
    ├── test_grade.py
    ├── test_mutator.py
    ├── test_packager.py
    ├── test_tasks.py
    └── test_validator.py
```
