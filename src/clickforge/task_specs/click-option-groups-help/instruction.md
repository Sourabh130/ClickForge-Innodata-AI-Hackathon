# Feature Specification: Option Groups in Help Formatting

## Context & Motivation
Commands with extensive parameter surfaces (such as database credentials, networking timeouts, and authentication tokens) become hard to navigate when all options are dumped into a single generic `Options:` list. We require support for grouping related options into titled sections in the `--help` output via an `option_group` parameter on `click.Option`.

## Public API & Exact Behavior

1. **`option_group` Parameter**:
   - Add parameter `option_group: str | None = None` to `click.Option.__init__` and forward it from `@click.option`.
   - Store as `self.option_group = option_group` on the `Option` instance.

2. **Help Formatting**:
   - In `Command.format_options(ctx, formatter)`:
     * Partition options into ungrouped options (`option_group is None`) and grouped options (`option_group is not None`).
     * Preserve the declaration/insertion order of option groups.
     * Render ungrouped options (including built-in `--help`) under the standard section title: `Options:`.
     * For each defined option group, render a separate titled section: `<Group Name>:` containing the help lines for options assigned to that group.
     * If all user-defined options belong to groups, `--help` remains in `Options:` while the categorized groups follow.
