"""Unit tests for ComputeMesh NodeOS 24/7 Standalone Thermal & Fan Guard Daemon."""
from __future__ import annotations

from tools.appliance.thermal_guard_daemon import compute_safe_fan_pwm


def test_protective_fan_curve_monotonic_and_fail_safe():
    p30 = compute_safe_fan_pwm(30)
    p45 = compute_safe_fan_pwm(45)
    p60 = compute_safe_fan_pwm(60)
    p70 = compute_safe_fan_pwm(70)
    p75 = compute_safe_fan_pwm(75)
    assert 75 <= p30 < p45 < p60 < p70 <= p75 == 255
    # Hung/faulted thermal sensor (e.g. 511 C or 0 C or None) MUST fail-safe to 100% fan PWM
    assert compute_safe_fan_pwm(511) == 255
    assert compute_safe_fan_pwm(0) == 255
    assert compute_safe_fan_pwm(None) == 255
