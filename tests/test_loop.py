from apadana_twin import loop


def test_critical_tube_lowers_module_ratio():
    s = loop.PlantState(module_ratio=2.08, tube_remaining_h=40.0, catalyst_remaining_h=10_000.0)
    r = loop.recommend(s, band=(2.0, 2.1))
    assert r.tube_level == "critical"
    assert r.module_ratio == 2.0
    assert r.in_band