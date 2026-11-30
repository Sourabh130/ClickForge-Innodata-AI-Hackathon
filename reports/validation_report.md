# ClickForge Benchmark Validation & Health Report

**Generated:** 2026-11-30 17:49:07 UTC  
**Track:** Innodata AI Hackathon 2026 — Track 1: Coding Task Factory  
**Target Repository:** `pallets/click`  
**Base Commit:** `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1` (Tag: `8.5.1`)  
**Harbor Specification Version:** `v0.25.x` (`harbor==0.25.0`)  

---

## 1. Executive Summary & Verification Gates

| Task ID | Difficulty | Subsystem | Gate 1 (Baseline) | Gate 2 (Nop: 0.0) | Gate 3 (Oracle: 1.0) | Gate 4 (Mutant Killed) | Status |
|---|---|---|:---:|:---:|:---:|:---:|:---:|
| `click-option-mutually-exclusive` | Easy | Option Mutually Exclusive | PASS | PASS (0.0) | PASS (1.0) | PASS (KILLED) | **PASSED (4/4)** |
| `click-duration-param-type` | Easy | Duration Param Type | PASS | PASS (0.0) | PASS (1.0) | PASS (KILLED) | **PASSED (4/4)** |
| `click-group-command-aliases` | Medium | Group Command Aliases | PASS | PASS (0.0) | PASS (1.0) | PASS (KILLED) | **PASSED (4/4)** |
| `click-envvar-prefix-precedence` | Medium | Envvar Prefix Precedence | PASS | PASS (0.0) | PASS (1.0) | PASS (KILLED) | **PASSED (4/4)** |
| `click-option-groups-help` | Medium | Option Groups Help | PASS | PASS (0.0) | PASS (1.0) | PASS (KILLED) | **PASSED (4/4)** |
| `click-group-lifecycle-hooks` | Hard | Group Lifecycle Hooks | PASS | PASS (0.0) | PASS (1.0) | PASS (KILLED) | **PASSED (4/4)** |

---

## 2. AST Subsystem Analysis

- **Repository Path:** `E:\ClickForge-Innodata\repo\click`
- **HEAD Commit Verified:** `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1` (Matches baseline: `True`)
- **Syntax & AST Valid:** `True`
- **Upstream Feature Collisions:** `0`
- **Summary:** AST Analysis PASSED: Commit cf19179e verified against 8.5.1. All 6 target feature symbols are absent upstream (0 collisions).

### Target Feature Symbol Checks
| Subsystem File | Target Symbol | Upstream Collision? | Assessment |
|---|---|:---:|---|
| `src/click/core.py` | `mutually_exclusive_group` | NO (Clean) | Option parsing parameter: NOT upstream (clean for new feature) |
| `src/click/types.py` | `Duration` | NO (Clean) | Duration ParamType class: NOT upstream (clean for new feature) |
| `src/click/core.py` | `aliases` | NO (Clean) | Group command aliases: NOT upstream (clean for new feature) |
| `src/click/core.py` | `envvar_prefix` | NO (Clean) | Command/Context envvar prefix: NOT upstream (clean for new feature) |
| `src/click/core.py` | `option_group` | NO (Clean) | Option grouping parameter: NOT upstream (clean for new feature) |
| `src/click/core.py` | `before_invoke` | NO (Clean) | Group lifecycle before_invoke hook: NOT upstream (clean for new feature) |
| `src/click/core.py` | `after_invoke` | NO (Clean) | Group lifecycle after_invoke hook: NOT upstream (clean for new feature) |

---

## 3. Mutation Testing & Sensitivity Gate

- **Total Mutants Tested:** 8
- **Mutants Successfully Killed:** 8
- **Mutation Kill Rate:** **100.0%**
- **Fractional Scoring Proven (0 < reward < 1):** `True` (Sample reward: `0.6667`)
- **Zero-Reward Regression Break Proven:** `True`

| Task ID | Mutation ID | Target Flaw | Outcome | Reward | Killed? |
|---|---|---|---|:---:|:---:|
| `click-option-mutually-exclusive` | `faulty_no_error` | Mutation faulty_no_error verifying test failure detection | `fail_feature` | `0.6667` | YES (Killed) |
| `click-duration-param-type` | `faulty_no_timedelta` | Mutation faulty_no_timedelta verifying test failure detection | `fail_feature` | `0.6667` | YES (Killed) |
| `click-group-command-aliases` | `faulty_no_collision` | Mutation faulty_no_collision verifying test failure detection | `fail_feature` | `0.5000` | YES (Killed) |
| `click-envvar-prefix-precedence` | `faulty_no_prefix` | Mutation faulty_no_prefix verifying test failure detection | `fail_feature` | `0.3333` | YES (Killed) |
| `click-option-groups-help` | `faulty_no_groups` | Mutation faulty_no_groups verifying test failure detection | `fail_feature` | `0.2000` | YES (Killed) |
| `click-group-lifecycle-hooks` | `faulty_no_teardown` | Mutation faulty_no_teardown verifying test failure detection | `fail_feature` | `0.5000` | YES (Killed) |
| `click-duration-param-type` | `mutant_fractional_partial_pass` | Proves fractional reward formula when 5/6 feature tests pass | `partial_feature` | `0.6667` | YES (Killed) |
| `click-option-mutually-exclusive` | `mutant_regression_breaker` | Proves strict reward == 0.0 enforcement when regression tests fail | `fail_regression` | `0.0000` | YES (Killed) |

---

## 4. Docker & Harbor Execution Mode

- **Harbor Version:** `0.25.0`
- **Docker Active:** `False`
- **Environment Message:** Docker CLI executable not found on host PATH.

### Official Harbor v0.25.x Execution Commands
```bash
# Nop check (expected reward == 0.0)
harbor run -p generated_tasks/click-option-mutually-exclusive -a nop -k 1 -o harbor_runs/nop_click-option-mutually-exclusive --no-delete -y
# Oracle check (expected reward == 1.0)
harbor run -p generated_tasks/click-option-mutually-exclusive -a oracle -k 1 -o harbor_runs/oracle_click-option-mutually-exclusive --no-delete -y
# Nop check (expected reward == 0.0)
harbor run -p generated_tasks/click-duration-param-type -a nop -k 1 -o harbor_runs/nop_click-duration-param-type --no-delete -y
# Oracle check (expected reward == 1.0)
harbor run -p generated_tasks/click-duration-param-type -a oracle -k 1 -o harbor_runs/oracle_click-duration-param-type --no-delete -y
# Nop check (expected reward == 0.0)
harbor run -p generated_tasks/click-group-command-aliases -a nop -k 1 -o harbor_runs/nop_click-group-command-aliases --no-delete -y
# Oracle check (expected reward == 1.0)
harbor run -p generated_tasks/click-group-command-aliases -a oracle -k 1 -o harbor_runs/oracle_click-group-command-aliases --no-delete -y
# Nop check (expected reward == 0.0)
harbor run -p generated_tasks/click-envvar-prefix-precedence -a nop -k 1 -o harbor_runs/nop_click-envvar-prefix-precedence --no-delete -y
# Oracle check (expected reward == 1.0)
harbor run -p generated_tasks/click-envvar-prefix-precedence -a oracle -k 1 -o harbor_runs/oracle_click-envvar-prefix-precedence --no-delete -y
# Nop check (expected reward == 0.0)
harbor run -p generated_tasks/click-option-groups-help -a nop -k 1 -o harbor_runs/nop_click-option-groups-help --no-delete -y
# Oracle check (expected reward == 1.0)
harbor run -p generated_tasks/click-option-groups-help -a oracle -k 1 -o harbor_runs/oracle_click-option-groups-help --no-delete -y
# Nop check (expected reward == 0.0)
harbor run -p generated_tasks/click-group-lifecycle-hooks -a nop -k 1 -o harbor_runs/nop_click-group-lifecycle-hooks --no-delete -y
# Oracle check (expected reward == 1.0)
harbor run -p generated_tasks/click-group-lifecycle-hooks -a oracle -k 1 -o harbor_runs/oracle_click-group-lifecycle-hooks --no-delete -y
```