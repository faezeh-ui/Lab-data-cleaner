"""Create a messy SAMPLE (synthetic) heat-exchanger dataset."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 60
flow = rng.uniform(0.05, 0.30, n)                  # kg/s
t_in = rng.normal(20, 0.8, n)                      # degC
t_out = t_in + 6 / (flow * 4.18) + rng.normal(0, 0.4, n)
df = pd.DataFrame({"flow_kg_s": flow, "T_in_C": t_in, "T_out_C": t_out}).round(3)

# add typical problems: missing values, a typo, sensor spikes, duplicates
df = df.astype(object)
df.loc[[4, 17], "T_out_C"] = None
df.loc[9, "flow_kg_s"] = "err"
df.loc[[23, 41], "T_out_C"] = 250.0
df = pd.concat([df, df.iloc[[2, 30]]], ignore_index=True)
df.to_csv("sample_data.csv", index=False)
