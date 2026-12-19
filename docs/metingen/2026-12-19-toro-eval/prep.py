"""Normaliseer de Ferry-exports naar het formaat dat backtest/data.py verwacht:
DateTime (met offset), Open, High, Low, Close, Volume, Delta — decimale punten."""
import csv, sys
src, dst = sys.argv[1], sys.argv[2]
def num(x):
    x = (x or "").strip().replace('"', '')
    if x == "": return ""
    return x.replace(".", "").replace(",", ".") if ("," in x) else x
with open(src, encoding="utf-8-sig", newline="") as f, open(dst, "w", newline="") as g:
    r = csv.reader(f); hdr = next(r)
    hdr = [h.strip() for h in hdr]
    ix = {h: i for i, h in enumerate(hdr)}
    has_utc = "UTC" in ix
    w = csv.writer(g); w.writerow(["DateTime", "Open", "High", "Low", "Close", "Volume", "Delta"])
    n = 0
    vol_i = ix.get("Volume(from bar)", ix.get("Volume")); delta_i = ix.get("Delta")
    for row in r:
        if len(row) < 6: continue
        dt = row[ix["DateTime"]].strip()
        if has_utc: dt = dt + " " + row[ix["UTC"]].strip()
        o, h, l, c = (num(row[ix[k]]) for k in ("Open", "High", "Low", "Close"))
        if not o: continue
        v = num(row[vol_i]) if vol_i is not None and vol_i < len(row) else "0"
        d = num(row[delta_i]) if delta_i is not None and delta_i < len(row) else "0"
        w.writerow([dt, o, h, l, c, v or "0", d or "0"]); n += 1
print(dst, n, "rows")
