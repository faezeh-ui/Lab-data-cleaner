"""Clean heat-exchanger lab data, compute heat duty, save a report and a chart.

Usage: python clean_and_report.py [input.csv]
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

CP_WATER = 4.18  # kJ/(kg.K)
COLUMNS = ["flow_kg_s", "T_in_C", "T_out_C"]


def clean(raw):
    """Remove duplicates, unreadable values and physically impossible rows."""
    df = raw.drop_duplicates()
    duplicates = len(raw) - len(df)

    df = df[COLUMNS].apply(pd.to_numeric, errors="coerce").dropna()
    unreadable = len(raw) - duplicates - len(df)

    valid = (df.flow_kg_s > 0) & df.T_in_C.between(0, 100) & df.T_out_C.between(0, 100)
    invalid = int((~valid).sum())

    stats = {"input rows": len(raw), "duplicates": duplicates,
             "missing/unreadable": unreadable, "out of range": invalid,
             "clean rows": int(valid.sum())}
    return df[valid].copy(), stats


def main(path):
    df, stats = clean(pd.read_csv(path))
    if df.empty:
        sys.exit("No valid rows left after cleaning.")

    df["Q_kW"] = df.flow_kg_s * CP_WATER * (df.T_out_C - df.T_in_C)
    df.to_csv("clean_data.csv", index=False)

    with open("report.txt", "w", encoding="utf-8") as f:
        for key, value in stats.items():
            f.write(f"{key}: {value}\n")
        f.write(f"mean heat duty: {df.Q_kW.mean():.2f} kW\n")
        f.write(f"std heat duty: {df.Q_kW.std():.2f} kW\n")

    plt.figure(figsize=(7, 4.5))
    plt.scatter(df.flow_kg_s, df.T_out_C - df.T_in_C)
    plt.xlabel("Mass flow rate (kg/s)")
    plt.ylabel("Temperature rise (K)")
    plt.title("Temperature rise vs. flow rate")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig("chart.png", dpi=150)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "sample_data.csv")
