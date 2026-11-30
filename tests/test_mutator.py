"""Tests for mutation data structures and reports."""

from clickforge.mutator import MutationResult, MutationSuiteReport


def test_mutation_report_dict():
    r1 = MutationResult("t1", "m1", "desc", True, 0.0, "fail_feature")
    report = MutationSuiteReport(
        total_mutations=1,
        mutations_killed=1,
        kill_rate_pct=100.0,
        fractional_score_proven=True,
        fractional_reward_sample=0.8333,
        regression_break_proven=True,
        results=[r1],
    )
    d = report.to_dict()
    assert d["total_mutations"] == 1
    assert d["kill_rate_pct"] == 100.0
    assert d["fractional_score_proven"] is True
    assert d["regression_break_proven"] is True
