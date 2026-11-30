"""Tests for validator and mutator components."""

from clickforge.validator import GateResult, TaskValidationReport


def test_validation_report_to_dict():
    g1 = GateResult("Gate 1", True, 1.0, 1.0, 0.5)
    g2 = GateResult("Gate 2", True, 0.0, 0.0, 0.5)
    g3 = GateResult("Gate 3", True, 1.0, 1.0, 0.5)
    g4 = GateResult("Gate 4", True, 0.0, 0.0, 0.5)

    rep = TaskValidationReport(
        task_id="test-task",
        all_passed=True,
        gate_1_baseline=g1,
        gate_2_nop=g2,
        gate_3_oracle=g3,
        gate_4_mutation=g4,
        total_duration_sec=2.0,
    )
    d = rep.to_dict()
    assert d["task_id"] == "test-task"
    assert d["all_passed"] is True
    assert d["gates"]["gate_1_baseline"]["passed"] is True
    assert d["gates"]["gate_2_nop"]["reward"] == 0.0
    assert d["gates"]["gate_3_oracle"]["reward"] == 1.0
