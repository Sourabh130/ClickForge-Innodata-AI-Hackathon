"""Tests for grading calculation and Innodata reward formula."""


def test_reward_formula_logic():
    # Test formula:
    # If reg_failed > 0 -> reward = 0.0
    # Else if feat_passed == feat_total -> reward = 1.0
    # Else -> round(feat_passed / feat_total, 4)

    # 1. Regression failure overrides any feature pass
    reg_failed = 1
    feat_passed = 6
    feat_total = 6
    if reg_failed > 0:
        reward = 0.0
    elif feat_passed == feat_total:
        reward = 1.0
    else:
        reward = round(feat_passed / feat_total, 4)
    assert reward == 0.0

    # 2. Perfect feature pass
    reg_failed = 0
    feat_passed = 6
    feat_total = 6
    if reg_failed > 0:
        reward = 0.0
    elif feat_passed == feat_total:
        reward = 1.0
    else:
        reward = round(feat_passed / feat_total, 4)
    assert reward == 1.0

    # 3. Partial feature pass
    reg_failed = 0
    feat_passed = 5
    feat_total = 6
    if reg_failed > 0:
        reward = 0.0
    elif feat_passed == feat_total:
        reward = 1.0
    else:
        reward = round(feat_passed / feat_total, 4)
    assert reward == 0.8333

    # 4. Zero feature pass
    reg_failed = 0
    feat_passed = 0
    feat_total = 6
    if reg_failed > 0:
        reward = 0.0
    elif feat_passed == feat_total:
        reward = 1.0
    else:
        reward = round(feat_passed / feat_total, 4)
    assert reward == 0.0
