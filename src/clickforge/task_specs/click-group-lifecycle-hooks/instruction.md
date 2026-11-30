# Feature Specification: Group Lifecycle Hooks (Middleware)

## Context & Motivation
Complex CLI applications often require middleware-like lifecycle controls around subcommand execution — for telemetry setup, database connection pooling, permission checks, and reliable teardown/cleanup. Currently, Click lacks hook decorators on `Group`. We require `@group.before_invoke` and `@group.after_invoke` lifecycle hook decorators.

## Public API & Exact Behavior

1. **Lifecycle Hook Decorators on `Group`**:
   - Add `@group.before_invoke` decorator to register callables executed before subcommand invocation.
   - Add `@group.after_invoke` decorator to register callables executed after subcommand invocation.
   - Both decorators must support registering multiple hooks, executing in the exact order they were registered.

2. **Execution Semantics**:
   - In `Group.invoke(ctx)`:
     * Execute all registered `before_invoke` hooks in order prior to invoking any subcommand.
     * Hooks may either take no parameters or accept `ctx` as a parameter.
     * Execute all registered `after_invoke` hooks inside a `finally` block so teardown occurs even if a subcommand raises an unhandled exception.

3. **Context & Metadata Sharing**:
   - Hooks have full access to `ctx` and `ctx.meta`.
   - Any state set in `ctx.meta` by a `before_invoke` hook must be accessible to child commands and to `after_invoke` hooks.

4. **Compatibility Guarantees**:
   - Must operate transparently with standard single subcommand groups and chained groups (`chain=True`).
   - Must not alter return values or disrupt `result_callback` handling.
