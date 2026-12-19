"""Draai El Toro (deploy-inputs 25-11: FVG 19–27, confirm 4) op NQ 1m voor meerdere TP's, 1 contract,
Research-mode (geen account-halts), en schrijf de trades per TP weg."""
import sys, time, pickle, dataclasses
sys.path.insert(0, "/home/user/Tradingkit")
from backtest import data as data_mod, indicators as ind_mod
from backtest.config import EL_TORO, contract
from backtest.engine import Engine
import pandas as pd
csv = "/tmp/claude-0/s/091876653058/scratchpad/eval/NQ_norm.csv"
df = data_mod.load(csv)
print("bars", len(df), df["et"].iloc[0], "->", df["et"].iloc[-1], flush=True)
out = {}
for tp in [int(x) for x in sys.argv[1:]] or [90, 122, 155, 180]:
    cfg = EL_TORO.with_(name=f"TORO_TP{tp}", contract=dataclasses.replace(contract("NQ"), slippage_ticks=1),
                        contract_size=1.0, gap_min_ticks=19.0, gap_max_ticks=27.0, confirm_bars=4,
                        tp_fixed_ticks=float(tp), phase="Research",
                        stop_swing=False, fixed_stop_ticks=90.0, max_stop_ticks=90.0, expiry_bars=9, use_recov_trail=False)
    t0 = time.time(); ind = ind_mod.compute(df, cfg)
    res = Engine(cfg, df, ind, research_mode=True).run()
    tr = pd.DataFrame([{"entry": t.entry_time, "exit": t.exit_time, "dir": t.dir, "net": t.net, "gross": t.gross,
                        "comm": t.commission, "reason": t.reason} for t in res.trades])
    out[tp] = tr
    print(f"TP{tp}: trades={len(tr)} net1c=${tr.net.sum():,.0f} win%={(tr.net>0).mean()*100:.1f} "
          f"avgWin=${tr.net[tr.net>0].mean():.0f} avgLoss=${tr.net[tr.net<=0].mean():.0f} ({time.time()-t0:.0f}s)", flush=True)
pickle.dump(out, open("/tmp/claude-0/s/091876653058/scratchpad/eval/toro_trades.pkl", "wb"))
