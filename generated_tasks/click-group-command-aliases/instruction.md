# Feature Specification: Group Command Aliases

## Context & Motivation
CLI tools frequently provide short command aliases to accelerate user workflows (e.g., `checkout` -> `co`, `status` -> `st`, `branch` -> `br`). Currently, Click requires developers to create custom `Group` subclasses that override `get_command` and `resolve_command`. We require built-in support for command aliases directly in `click.Group`.

## Public API & Exact Behavior

1. **`Group.add_command` and `@group.command` Support**:
   - Add parameter `aliases: cabc.Sequence[str] | None = None` to `Group.add_command(cmd, name=None, aliases=None)`.
   - Add parameter `aliases: cabc.Sequence[str] | None = None` to `@group.command(name=None, aliases=None, ...)`.
   - Store registered aliases in an instance dictionary `self.aliases: dict[str, str]` mapping each alias to its target primary command name.

2. **Command Resolution**:
   - In `Group.get_command(ctx, cmd_name)`:
     * If `cmd_name` matches a primary command in `self.commands`, return that command.
     * If `cmd_name` matches an alias in `self.aliases`, return the corresponding primary command from `self.commands`.
   - Invoking a command through any of its aliases must execute the exact same command callback, arguments, options, and context.

3. **Collision Detection & Validation**:
   - If an alias name collides with an existing primary command name in `self.commands`, raise `ValueError(f"Alias '{alias}' conflicts with existing command or alias.")`.
   - If an alias collides with an already registered alias pointing to a different command, raise `ValueError(f"Alias '{alias}' conflicts with existing command or alias.")`.
   - If an alias is identical to the command's primary name, raise `ValueError(f"Cannot alias command '{name}' to itself.")`.

4. **Help Page Formatting**:
   - In `Group.format_commands(ctx, formatter)`:
     * When listing commands in `--help`, commands with aliases must display their aliases alphabetically sorted alongside the primary name:
       `<primary_name> (<alias1>, <alias2>)`
