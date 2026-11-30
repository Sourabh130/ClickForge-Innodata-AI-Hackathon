# Innodata AI Hackathon 2026 — Presentation Deck Content
**Track 1: Coding Task Factory**  
**Project:** ClickForge — Automated Coding Task Factory for Harbor v0.25.x  
**Author:** Sourabh Rajput  
**Target Repository:** `pallets/click` @ `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1` (`8.5.1`)  

---

### Slide 1: Title Slide
- **Title:** ClickForge — Automated Coding Task Factory for Harbor v0.25.x
- **Subtitle:** Production-Grade Feature Benchmark Generation & 4-Gate Verification for AI Coding Evaluators
- **Track:** Track 1: Coding Task Factory | Innodata AI Hackathon 2026
- **Author:** Sourabh Rajput
- **Target Repository:** `https://github.com/pallets/click` (Tag: `8.5.1`, SHA: `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`)
- **Key Badge:** 6/6 Tasks Fully Verified (Nop = 0.0, Oracle = 1.0, Mutation Kill Rate = 100%)

---

### Slide 2: The Benchmarking Crisis: Why Current Task Factories Fail
- **Problem 1: The Bug-Fix & PR Scraping Trap:** Most synthetic benchmarks scrape historical GitHub issues. AI models with recent training cutoffs memorize the patches. Evaluators measure data recall rather than genuine engineering capabilities.
- **Problem 2: Brittle Task Packages & Docker Mount Failure:** Shell scripts with CRLF line endings, unpinned Docker base images, and hardcoded relative paths cause `null` rewards and verifier crashes in automated frameworks like Harbor.
- **Problem 3: The Untested Verifier (Zero Sensitivity Testing):** Verifier test suites are rarely subjected to mutation testing. A benchmark test that passes flawed solutions invalidates all downstream model leaderboards.

---

### Slide 3: Proposed Solution: The ClickForge Pipeline
- **Strict New-Feature Scope:** Zero bug-fix tasks. ClickForge analyzes AST and generates 6 substantive feature enhancements across distinct subsystems (Option Parsing, Custom Types, Group Resolution, Config Precedence, Help Formatting, and Execution Middleware).
- **Official Harbor v0.25.x Standard:** Emits clean 5-component task folders (`task.toml`, `instruction.md`, `environment/Dockerfile`, `solution/solve.sh` + `reference.patch`, `tests/`) passing `harbor lint` with 0 findings.
- **Automated 4-Gate Verification Engine:** Uses isolated Git worktrees to validate every task against Baseline, Nop (reward = 0.0), Oracle (reward = 1.0), and Mutation Kill Gates.
- **Hermetic & Offline Execution:** Pre-installs dependencies in `python:3.11-slim@sha256:...` and strips remote git histories to prevent agent cheating.

---

### Slide 4: Target Repository & Baseline Integrity
- **Repository:** `pallets/click` (Python 3.11+, pytest).
- **Pinned Release Tag:** `8.5.1` (latest stable release).
- **Exact Base Commit SHA:** `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1` (40 characters).
- **License:** `BSD-3-Clause`.
- **Pytest Suite Baseline:** 2,350 passed, 108 skipped, 1 xfailed (0 failures, 0 errors).
- **AST Collision Verification:** AST analysis confirms 0 upstream feature collisions for all 6 target features at `base_commit`.

---

### Slide 5: The 6 Distinct Feature Benchmark Tasks
1. **`click-option-mutually-exclusive` (Easy | Option Parsing & Validation):** Adds `mutually_exclusive_group: str | None = None` on `click.Option`. Rejects conflicting flags with `click.UsageError`. Formats `[mutually exclusive: <group>]` in `--help`.
2. **`click-duration-param-type` (Easy | Custom Parameter Type):** Implements `class Duration(ParamType)` supporting compound strings (`1h30m`, `45s`, `500ms`), bounds checking (`min_seconds`, `max_seconds`), and `as_timedelta` conversion.
3. **`click-group-command-aliases` (Medium | Command Resolution & Help):** Adds `aliases: Sequence[str] | None = None` on `@group.command`. Resolves aliases, detects collisions with `ValueError`, and renders aliases in `--help`.
4. **`click-envvar-prefix-precedence` (Medium | Context & Config Precedence):** Adds `envvar_prefix: str | None = None` on `Context` / `Command`. Enforces strict precedence: `CLI arg > explicit envvar > prefixed envvar > default_map > default`.
5. **`click-option-groups-help` (Medium | Help Formatting & CLI UX):** Adds `option_group: str | None = None` on `click.Option`. Formats categorized options into dedicated titled sections in `--help`.
6. **`click-group-lifecycle-hooks` (Hard | Execution Pipeline & Middleware):** Implements `@group.before_invoke` and `@group.after_invoke` lifecycle hooks with context metadata sharing and `finally:` teardown safety.

---

### Slide 6: Harbor v0.25.x Task Package Interface
- **`task.toml`:** Conforms to Harbor schema `version = "1.0"`, complete `[metadata]`, `[verifier]` (`timeout_sec = 300.0`, `environment_mode = "separate"`), `[agent]` (`timeout_sec = 600.0`), and `[environment]` (`build_timeout_sec = 600.0`, `cpus = 2`, `memory_mb = 2048`, `storage_mb = 4096`).
- **`instruction.md`:** Spec-grade documentation (Context, Exact API, Edge Cases, Acceptance Criteria). Zero reference code leakage.
- **`environment/Dockerfile`:** Pinned `python:3.11-slim` digest, checks out 40-char SHA, removes origin remotes, installs dependencies, runs offline.
- **`solution/solve.sh`:** Unix LF endings, executable, resolves dynamic directory path, applies `reference.patch`.
- **`tests/grade.py`:** Computes exact Innodata reward formula, outputs `/logs/verifier/reward.txt`, `reward.json`, and `details.json`.

---

### Slide 7: The Four-Gate Automated Verification Pipeline
Every generated task must pass 4 consecutive gates:
1. **Gate 1 (Baseline Pass-to-Pass):** Unpatched repository passes all regression tests (`pass_to_pass.json`). (Result: 6/6 PASS).
2. **Gate 2 (Nop Verifier Check):** Evaluates unpatched repository against verifier. Feature tests must fail, regression tests pass -> **`reward == 0.0000`**. (Result: 6/6 PASS).
3. **Gate 3 (Oracle Verifier Check):** Evaluates repository patched with `reference.patch`. All feature and regression tests must pass -> **`reward == 1.0000`**. (Result: 6/6 PASS).
4. **Gate 4 (Mutation Sensitivity Check):** Applies flawed candidate mutant. Tests must detect the defect -> **`reward < 1.0000`**. (Result: 6/6 KILLED).

---

### Slide 8: Mutation Testing & Scoring Verification
- **Total Mutants Evaluated:** 8 realistic flawed implementations across all 6 tasks.
- **Mutants Killed:** 8 / 8.
- **Mutation Kill Rate:** **100.0%**.
- **Proof of Fractional Scoring ($0 < \text{reward} < 1$):** Tested `mutant_fractional_partial_pass` on `click-duration-param-type` (5 of 6 tests passed) -> yielded exact fractional reward **`0.8333`**.
- **Proof of Regression Failure Enforcement ($\text{reward} = 0.0$):** Tested `mutant_regression_breaker` (breaks existing click core) -> yielded exact reward **`0.0000`** despite feature tests passing.

---

### Slide 9: Local Worktree Speed vs Dockerized Harbor Parity
- **Dual Execution Engine:**
  - **Local Worktree Runner:** High-speed development and CI loop using isolated Git worktrees. Validates 6 tasks across 4 gates in ~45 seconds without Docker overhead.
  - **Harbor Docker Runner:** Produces official Dockerized container runs (`harbor run -p generated_tasks/<id> -a nop -k 1 -o ...` and `-a oracle`).
- **Resilience Guarantees:** Strict Unix LF endings on all scripts, POSIX-safe `/logs/verifier/` creation, and relative script directory fallback prevent host-dependent failures.

---

### Slide 10: Scalability & Generalization Beyond Click
- **Modular Pipeline Design:** `clickforge` is organized into clean, reusable modules (`analyzer`, `tasks`, `packager`, `validator`, `mutator`, `harbor_runner`, `reporter`).
- **Pluggable Repository Adapters:** The AST analyzer and 4-gate engine can be extended to other Python ecosystems (`flask`, `jinja2`, `requests`, `fastapi`, `pydantic`).
- **Continuous Benchmark Refreshment:** Rather than hand-authoring benchmarks, automated task factories enable dynamic regeneration of task suites with varied specifications and random parameter seeds to prevent LLM benchmark overfitting.

---

### Slide 11: Hackathon Deliverables & Impact Summary
- **100% Innodata Specification Compliance:**
  - Pinned commit SHA `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1` (`8.5.1`).
  - 6 substantive new-feature tasks (exceeding 5-task minimum).
  - 0 static lint findings via `harbor lint`.
  - 100% 4-gate verification pass rate (`nop == 0.0`, `oracle == 1.0`).
  - 100% mutation kill rate with fractional and regression-break proof.
- **Deliverable Artifacts:**
  - `generated_tasks/` (6 complete Harbor v0.25.x packages)
  - `reports/validation_report.json`, `reports/validation_report.md`, and `reports/dashboard.html`
  - `docs/TECHNICAL_EXPLANATION.md`, `docs/DECK_CONTENT.md`, `docs/SUBMISSION_KIT.md`
  - Full test suite passing with 0 errors via `pytest` and `ruff`.
