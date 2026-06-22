# Generate trading data for simulation purposes


import numpy as np
import pandas as pd

def make_trades(n=300, seed=42):
    rng = np.random.default_rng(seed)

    strategies = ["Momentum", "MeanReversion", "Spread", "Imbalance"]
    assets     = ["GB Baseload", "GB Peak", "Wind Farm A", "Solar B"]

    df = pd.DataFrame({
        "timestamp":       pd.to_datetime("2026-01-01")
                           + pd.to_timedelta(rng.integers(0, 30*24*60, n), unit="m"),
        "strategy":        rng.choice(strategies, n),
        "asset":           rng.choice(assets, n),
        "delivery_period": rng.integers(1, 49, n),              # GB half-hourly period 1–48
        "side":            rng.choice(["Buy", "Sell"], n),
        "volume":          rng.integers(1, 50, n).astype(float), # MWh
        "entry_price":     rng.normal(80, 15, n).round(2),       # £/MWh
        "status":          rng.choice(["Closed", "Open"], n, p=[0.7, 0.3]),
    })

    # market has moved since entry
    df["current_price"] = (df["entry_price"] + rng.normal(0, 8, n)).round(2)

    # +1 if long (bought), -1 if short (sold)
    direction = np.where(df["side"] == "Buy", 1, -1)
    pnl = (df["current_price"] - df["entry_price"]) * df["volume"] * direction

    # closed trades -> realized; open trades -> unrealized (mark-to-market)
    df["realized_pnl"]   = np.where(df["status"] == "Closed", pnl, 0.0).round(2)
    df["unrealized_pnl"] = np.where(df["status"] == "Open",   pnl, 0.0).round(2)
    df["total_pnl"]      = (df["realized_pnl"] + df["unrealized_pnl"]).round(2)

    return df.sort_values("timestamp").reset_index(drop=True)
