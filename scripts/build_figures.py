#!/usr/bin/env python3
"""Build manuscript figures from outputs/results.json and public CSVs."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from apadana_twin import creep

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "public"
OUT = ROOT / "outputs" / "figures"
OUT.mkdir(parents=True, exist_ok=True)


def fig_creep():
    df = pd.read_csv(DATA / "Creep_Data.csv", skiprows=1)
    df = df.dropna(subset=["Stress (Mpa)", "Temperature of Creep Test (C)", "Creep Rupture Life (h)"])
    df = df[(df["Alloy Group"].isin(["Inconel", "Stainless Steel"])) & (df["Creep Rupture Life (h)"] > 0)]
    law = creep.fit_rupture_law(df["Temperature of Creep Test (C)"], df["Stress (Mpa)"], df["Creep Rupture Life (h)"])
    pred = law.rupture_hours(df["Temperature of Creep Test (C)"], df["Stress (Mpa)"])
    plt.figure(figsize=(5, 4))
    plt.loglog(df["Creep Rupture Life (h)"], pred, "o", alpha=0.4, markersize=3)
    lim = [df["Creep Rupture Life (h)"].min(), df["Creep Rupture Life (h)"].max()]
    plt.plot(lim, lim, "k--", lw=1)
    plt.xlabel("Measured creep rupture life (h)")
    plt.ylabel("Fitted law prediction (h)")
    plt.title("Public creep tests — Inconel / austenitic")
    plt.tight_layout()
    plt.savefig(OUT / "fig1_creep_parity.png", dpi=200)
    plt.close()


def fig_catalyst():
    import zipfile

    conv = []
    t = []
    with zipfile.ZipFile(DATA / "Fig2-5.zip") as zf:
        name = sorted(n for n in zf.namelist() if n.endswith(".xlsx") and "__MACOSX" not in n)[0]
        tmp = OUT / "_tmp.xlsx"
        tmp.write_bytes(zf.read(name))
        df = pd.read_excel(tmp, sheet_name="Data")
    plt.figure(figsize=(5, 4))
    plt.plot(df["Time on Stream (hr)"], df["CO2 Conversion (%)"], lw=1.5)
    plt.xlabel("Time on stream (h)")
    plt.ylabel("CO₂ conversion (%)")
    plt.title("Example public deactivation trajectory")
    plt.tight_layout()
    plt.savefig(OUT / "fig2_catalyst_deactivation.png", dpi=200)
    plt.close()


def main():
    fig_creep()
    fig_catalyst()
    print("Wrote figures to", OUT)


if __name__ == "__main__":
    main()