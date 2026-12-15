import numpy as np
import pytest
from project import (
    natural_frequency,
    damping_ratio,
    simulate_bump,
    rms_acceleration,
)


def test_natural_frequency():
    # Known analytical check: (1 / 2pi) * sqrt(20000 / 250) ≈ 1.4235 Hz
    assert natural_frequency(250.0, 20000.0) == pytest.approx(1.4235, rel=1e-3)
    assert natural_frequency(1.0, (2 * np.pi) ** 2) == pytest.approx(1.0, rel=1e-6)

    with pytest.raises(ValueError):
        natural_frequency(0.0, 20000.0)
    with pytest.raises(ValueError):
        natural_frequency(250.0, -500.0)


def test_damping_ratio():
    # Critical damping: c_crit = 2 * sqrt(k * m) = 2 * sqrt(20000 * 250) ≈ 4472.136
    c_crit = 2.0 * np.sqrt(20000.0 * 250.0)
    assert damping_ratio(250.0, 20000.0, c_crit) == pytest.approx(1.0, rel=1e-6)
    assert damping_ratio(250.0, 20000.0, 0.0) == 0.0
    assert damping_ratio(250.0, 20000.0, 1500.0) == pytest.approx(0.3354, rel=1e-3)

    with pytest.raises(ValueError):
        damping_ratio(-10.0, 20000.0, 1000.0)
    with pytest.raises(ValueError):
        damping_ratio(250.0, 20000.0, -1.0)


def test_simulate_bump():
    params = {
        "m_s": 250.0,
        "m_u": 35.0,
        "k_s": 20000.0,
        "c_s": 1500.0,
        "k_t": 180000.0,
    }
    t, disp = simulate_bump(params, bump_height=0.05)

    assert len(t) == len(disp)
    assert len(t) == 1500
    assert disp[0] == 0.0
    # Body should deflect positively after hitting a 5 cm bump and settle near 0
    assert np.max(disp) > 0.01
    assert abs(disp[-1]) < 1e-3

    # Zero bump height should yield zero displacement everywhere
    _, flat_disp = simulate_bump(params, bump_height=0.0)
    assert np.allclose(flat_disp, 0.0)


def test_rms_acceleration():
    assert rms_acceleration(np.array([3.0, -3.0, 3.0, -3.0])) == pytest.approx(3.0)
    assert rms_acceleration(np.array([0.0, 0.0, 0.0])) == 0.0
    # RMS of a pure sine wave of amplitude A is A / sqrt(2)
    t = np.linspace(0, 2 * np.pi, 10000)
    assert rms_acceleration(4.0 * np.sin(t)) == pytest.approx(4.0 / np.sqrt(2), rel=1e-3)

    with pytest.raises(ValueError):
        rms_acceleration(np.array([]))
