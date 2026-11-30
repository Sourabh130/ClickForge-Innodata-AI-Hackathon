# Feature Specification: Mutually Exclusive Option Groups

## Context & Motivation
Command-line applications frequently define flags and options that cannot be used simultaneously (e.g. `--json` vs `--yaml`, `--verbose` vs `--quiet`). In the current version of Click, developers are forced to write repetitive custom validation inside each command callback or attempt to hook into internal parser structures. We require native, declarative support for mutually exclusive option groups on `click.Option`.

## Public API & Exact Behavior

1. **`click.Option` and `@click.option` Parameter**:
   - Add parameter `mutually_exclusive_group: str | None = None` to `click.Option.__init__` and forward it from `@click.option`.
   - Store this parameter as an instance attribute `self.mutually_exclusive_group` on `click.Option`.

2. **Mutual Exclusion Validation**:
   - When two or more options associated with the same non-empty `mutually_exclusive_group` string are provided by the user in the same command execution, raise `click.UsageError`.
   - The error message must specify the group name and list the conflicting option names/flags, formatted as:
     `Mutually exclusive group '<group>': options <opt1>, <opt2> cannot be used together.`
   - Only options explicitly supplied by the user (via CLI arguments or environment variables) participate in conflict detection. Options retaining their default values without user invocation must not trigger a conflict.

3. **Help Page Formatting**:
   - In `Option.get_help_extra(ctx)`, if `self.mutually_exclusive_group` is defined, append `"mutually exclusive: <group>"` to the extra help descriptors.
   - When generating `--help`, the option line must show `[mutually exclusive: <group>]`.

4. **Backward Compatibility**:
   - Existing options where `mutually_exclusive_group is None` must behave without any change.
   - All standard Click parsing, flag handling, and type conversions must remain completely intact.
