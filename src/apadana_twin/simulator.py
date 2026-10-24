"""SYNTHETIC data generator (from the SRS section 3). No plant data: used only to exercise and validate components in the lab."""
import numpy as np
import pandas as pd


def simulate(n=10000, seed=0, start="2026-09-14 08:00", freq="min"):
    rng = np.random.default_rng(seed)
    idx = np.arange(n)
    t = np.linspace(0, 20 * np.pi, n)
    tube_t = 880 + 15 * np.sin(t * 0.1) + 0.003 * idx + rng.normal(0, 3, n)
    creep = np.clip(0.0001 * idx / 100 + rng.normal(0, 0.002, n), 0, 1.2)
    act = np.clip(100 - 0.0007 * idx + rng.normal(0, 0.4, n), 55, 100)
    ratio = 2.05 + 0.05 * np.sin(t * 0.05) + rng.normal(0, 0.01, n)
    yld = 195 - 0.3 * (100 - act) - 5 * np.abs(ratio - 2.05) + rng.normal(0, 2, n)
    energy = 30.5 + 0.05 * (100 - act) + rng.normal(0, 0.3, n)
    df = pd.DataFrame({"timestamp": pd.date_range(start, periods=n, freq=freq), "tube_skin_temp_c": tube_t,
                       "creep_strain_percent": creep, "catalyst_activity_percent": act, "syngas_module_ratio": ratio,
                       "methanol_yield_tph": yld, "specific_energy_gj_per_ton": energy})
    df["tube_critical_risk"] = (df.creep_strain_percent > 0.8).astype(int)
    df["catalyst_replace_flag_90d"] = (df.catalyst_activity_percent < 65).astype(int)
    return df
