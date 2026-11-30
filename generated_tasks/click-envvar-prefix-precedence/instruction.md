# Feature Specification: Environment Variable Prefix & Precedence Resolution

## Context & Motivation
Large CLI applications often configure an environment variable prefix (e.g. `APP_`) so that all command options automatically resolve values from corresponding environment variables (such as `APP_PORT` or `APP_HOST`) without requiring explicit `envvar=...` annotations on every single option definition. We require support for `envvar_prefix` on `Command` and `Context` that guarantees deterministic configuration precedence.

## Public API & Exact Behavior

1. **`envvar_prefix` Configuration**:
   - Add parameter `envvar_prefix: str | None = None` to `Command.__init__`.
   - Add parameter `envvar_prefix: str | None = None` to `Context.__init__`.
   - If `envvar_prefix` is omitted when creating a `Context`, inherit it from `command.envvar_prefix` (if set) or from `parent.envvar_prefix`. Uppercase and normalize hyphens to underscores.

2. **Option Resolution via Prefix**:
   - In `Option.resolve_envvar_value(self, ctx)`:
     * First evaluate the option's explicitly declared `envvar` (if any).
     * If absent and `ctx.envvar_prefix` is defined, look up `<PREFIX>_<OPTION_NAME>` in `os.environ` (where prefix and option name are uppercased and hyphens replaced with underscores).
     * If present and non-empty, return the environment variable value.

3. **Strict Evaluation Precedence**:
   - The final resolved option value must strictly obey this hierarchy:
     1. Command-line argument (`ParameterSource.COMMANDLINE`)
     2. Explicit `Option.envvar` (`ParameterSource.ENVIRONMENT`)
     3. Prefixed envvar `<PREFIX>_<OPTION_NAME>` (`ParameterSource.ENVIRONMENT`)
     4. `ctx.default_map` entry (`ParameterSource.DEFAULT_MAP`)
     5. Default value (`ParameterSource.DEFAULT`)

4. **Parameter Source Inspection**:
   - Whenever an option resolves its value through `envvar_prefix`, `ctx.get_parameter_source(param_name)` must return `click.core.ParameterSource.ENVIRONMENT`.
