# Feature Specification: Duration Parameter Type

## Context & Motivation
CLI tools that configure timeouts, intervals, or caching periods frequently require durations specified in human-readable units (e.g. `10s`, `1h30m`, `500ms`, `2d`). In the current version of Click, developers are forced to accept raw numbers (leaving unit ambiguity to the user) or write custom parameter types for every application. We require a built-in `click.Duration` parameter type.

## Public API & Exact Behavior

1. **`click.Duration` Class**:
   - Implement `class Duration(ParamType)` in `src/click/types.py`.
   - Export `Duration` and a singleton instance `DURATION` from `src/click/__init__.py`.
   - Constructor: `Duration(min_seconds: float | None = None, max_seconds: float | None = None, as_timedelta: bool = False)`.
   - Class attribute `name = "duration"`.

2. **Parsing Rules**:
   - Parses compound human duration strings containing one or more components:
     * Days: `d`, `day`, `days` (1 day = 86400 seconds)
     * Hours: `h`, `hour`, `hours` (1 hour = 3600 seconds)
     * Minutes: `m`, `min`, `mins`, `minute`, `minutes` (1 minute = 60 seconds)
     * Seconds: `s`, `sec`, `secs`, `second`, `seconds` (1 second = 1.0 second)
     * Milliseconds: `ms`, `millisecond`, `milliseconds` (1 ms = 0.001 seconds)
   - Accepts compound formats with or without whitespace, e.g. `"1h30m"`, `"45s"`, `"2d"`, `"500ms"`, `"1h 30m 10s"`, `"1.5h"`.
   - Accepts plain numeric input (integers or floats, e.g. `"120"` -> 120.0s) and existing `datetime.timedelta` / `int` / `float` values.

3. **Validation & Errors**:
   - If the input cannot be parsed as a valid duration, fail with `click.BadParameter`:
     `'<val>' is not a valid duration.`
   - If `min_seconds` is configured and the parsed duration is strictly less than `min_seconds`, fail with `click.BadParameter`:
     `Duration <val>s is less than minimum <min_seconds>s.`
   - If `max_seconds` is configured and the parsed duration is strictly greater than `max_seconds`, fail with `click.BadParameter`:
     `Duration <val>s is greater than maximum <max_seconds>s.`

4. **Return Types**:
   - When `as_timedelta=True`, returns `datetime.timedelta(seconds=total_seconds)`.
   - When `as_timedelta=False` (default), returns `float(total_seconds)`.
