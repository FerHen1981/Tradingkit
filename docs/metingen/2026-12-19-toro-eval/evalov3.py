"""Eval-overlay op El Toro-trades: rolling starts, EOD-trailing met lock, soft DLL, min dagen, consistency.
Regels per firma (FN / MFFU) + Ferry's aanname (2 dagen, 30%)."""
import pickle, sys, numpy as np, pandas as pd
T = pickle.load(open("toro_trades.pkl", "rb"))
START, TARGET, TRAIL = 50_000.0, 3_000.0, 2_000.0
HORIZON = 60  # handelsdagen

def session_date(ts):  # CME-dag rolt 18:00 ET
    return (ts + pd.Timedelta(hours=6)).date()

def simulate(tr, qty, rules, max_wins, start_idx, days):
    """tr: trades gesorteerd op exit; days: lijst van sessiedagen; start_idx: index in days."""
    bal, peak, floor = START, START, START - TRAIL
    locked = False; best_day = 0.0; ndays = 0
    for di in range(start_idx, min(start_idx + HORIZON, len(days))):
        d = days[di]; day_pnl = 0.0; wins = 0; stopped = False
        for net in tr.get(d, ()):
            if stopped: break
            pnl = net * qty
            bal += pnl; day_pnl += pnl
            if bal < floor: return "breach", di - start_idx + 1
            if pnl > 0:
                wins += 1
                if max_wins and wins >= max_wins: stopped = True
            if rules["dll"] and day_pnl <= -rules["dll"]: stopped = True   # soft: dag dicht
        ndays += 1
        best_day = max(best_day, day_pnl)
        # EOD trailing
        if bal > peak:
            peak = bal
            if not locked and peak - START >= rules["lock_at"]:
                locked = True; floor = START + rules["lock_floor"]
            if not locked: floor = peak - TRAIL
        cum = bal - START
        if cum >= TARGET and ndays >= rules["min_days"] and (rules["cons"] is None or best_day <= rules["cons"] * cum):
            return "pass", di - start_idx + 1
    return "timeout", HORIZON

RULES = {
 "FN-registry (0d, geen cons)":   dict(dll=0,    lock_at=2100, lock_floor=100, min_days=0, cons=None),
 "MFFU-registry (2d, 50%)":       dict(dll=1000, lock_at=2000, lock_floor=0,   min_days=2, cons=0.50),
 "Ferry-aanname FN (2d, 30%)":    dict(dll=0,    lock_at=2100, lock_floor=100, min_days=2, cons=0.30),
 "Ferry-aanname MFFU (2d, 30%)":  dict(dll=1000, lock_at=2000, lock_floor=0,   min_days=2, cons=0.30),
}
WINDOW_FROM = pd.Timestamp(sys.argv[1]).date() if len(sys.argv) > 1 else None
rows = []
for tp, df in T.items():
    if WINDOW_FROM: df = df[pd.to_datetime(df["exit"]).apply(session_date) >= WINDOW_FROM]
    df = df.sort_values("exit"); df["day"] = df["exit"].apply(session_date)
    by_day = {d: list(g["net"]) for d, g in df.groupby("day")}
    days = sorted(set(pd.Series(pd.to_datetime(df["exit"]).apply(session_date)).unique()))
    # alle sessiedagen in de data (ook zonder trade) → gebruik trade-dagen als dagas; ok voor dagen-telling
    for rname, rules in RULES.items():
        for qty in (1, 2, 3, 4):
            for mw in (0, 1):
                outcomes = [simulate(by_day, qty, rules, mw, i, days) for i in range(0, len(days) - HORIZON, 1)]
                o = pd.DataFrame(outcomes, columns=["res", "days"])
                p = (o.res == "pass").mean() * 100
                rows.append(dict(rules=rname, tp=tp, qty=qty, maxwins=("∞" if mw == 0 else "1"),
                                 pass_pct=round(p, 1), breach_pct=round((o.res == "breach").mean() * 100, 1),
                                 timeout_pct=round((o.res == "timeout").mean() * 100, 1),
                                 med_days=int(o.loc[o.res == "pass", "days"].median()) if p > 0 else None,
                                 n=len(o)))
R = pd.DataFrame(rows)
pd.set_option("display.width", 200); pd.set_option("display.max_rows", 500)
for rname in RULES:
    sub = R[R.rules == rname].sort_values("pass_pct", ascending=False)
    print(f"\n=== {rname} ===")
    print(sub[["tp", "qty", "maxwins", "pass_pct", "breach_pct", "timeout_pct", "med_days"]].head(8).to_string(index=False))
R.to_csv("eval_results.csv", index=False)
