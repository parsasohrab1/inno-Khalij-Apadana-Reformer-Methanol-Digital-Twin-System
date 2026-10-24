import numpy as np
import pytest

from apadana_twin import alerts, catalyst, creep, simulator, syngas


def test_higher_temperature_shortens_life():
    law = creep.RuptureLaw()
    assert law.rupture_hours(900, 20) < law.rupture_hours(850, 20)
    assert law.rupture_hours(880, 30) < law.rupture_hours(880, 20)


def test_fit_recovers_law_from_noise_free_tests():
    true = creep.RuptureLaw(A=31000.0, B=-5500.0, C=19.0)
    T = np.array([820, 850, 880, 900, 930, 860, 890.0]); S = np.array([40, 30, 25, 20, 15, 35, 22.0])
    fit = creep.fit_rupture_law(T, S, true.rupture_hours(T, S))
    assert fit.rupture_hours(880, 25) == pytest.approx(true.rupture_hours(880, 25), rel=1e-6)


def test_robinson_rule_and_remaining_life():
    law = creep.RuptureLaw()
    tr = float(law.rupture_hours(880, 20))
    d = creep.damage_fraction(law, np.full(10, 880.0), np.full(10, 20.0), np.full(10, tr / 20))
    assert d == pytest.approx(0.5)
    assert creep.remaining_life_hours(law, d, 880, 20) == pytest.approx(tr * 0.5)
    assert creep.remaining_life_hours(law, 1.2, 880, 20) == 0.0


def test_catalyst_time_to_threshold_and_interval():
    t = np.arange(0, 2000.0)
    act = 100 - 0.0035 * t + np.random.default_rng(1).normal(0, 0.3, t.size)
    est, early, late = catalyst.hours_to_threshold(t, act, 65.0)
    true = (100 - 65) / 0.0035 - t[-1]
    assert early <= est <= late and abs(est - true) < 0.1 * true
    assert catalyst.hours_to_threshold(t, np.full(t.size, 90.0)) is None
    noise = 90 + np.random.default_rng(5).normal(0, 0.5, t.size)             # flat signal with noise: no significant decline
    assert catalyst.hours_to_threshold(t, noise) is None
    assert catalyst.hours_to_threshold(t, 80 + 0.001 * t) is None             # increasing


def test_arrhenius_increases_with_temperature():
    assert catalyst.arrhenius_rate(1e6, 8e4, 260) > catalyst.arrhenius_rate(1e6, 8e4, 240)


def test_module_ratio_formula_and_band():
    assert syngas.module_ratio(70, 20, 8) == pytest.approx(62 / 28)
    assert bool(syngas.in_band(2.05)) and not bool(syngas.in_band(2.3))


def test_alert_tiers():
    assert alerts.tube_alert(100).level == "critical" and alerts.tube_alert(2000).level == "warning" and alerts.tube_alert(1e5).level == "info"
    assert alerts.catalyst_alert(None).level == "info" and alerts.catalyst_alert(100).level == "critical"


def test_simulator_labels_consistent():
    df = simulator.simulate(2000, seed=3)
    assert len(df) == 2000 and set(["tube_critical_risk", "catalyst_replace_flag_90d"]) <= set(df.columns)
    assert (df.tube_critical_risk == (df.creep_strain_percent > 0.8)).all()
    assert simulator.simulate(100, seed=1).equals(simulator.simulate(100, seed=1))


def test_validation_on_synthetic_stream_mape_under_target():
    """Component validation (synthetic): catalyst time-to-threshold from the first 5,000 min vs the generator's own trend."""
    df = simulator.simulate(10000, seed=0)
    est, _, _ = catalyst.hours_to_threshold(np.arange(5000) / 60.0, df.catalyst_activity_percent.iloc[:5000], 65.0)
    true = (100 - 65) / (0.0007 * 60) - 5000 / 60.0                      # generator slope is 0.0007 %/min
    assert abs(est - true) / true < 0.15
