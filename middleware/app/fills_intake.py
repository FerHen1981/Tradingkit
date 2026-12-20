"""Fills-intake: geef een geüploade Tradovate Fills-CSV de canonieke naam uit de INHOUD.

Ferry (20-12): *"De bestanden bevatten toch account id etc?! Dan moet de logica iets slimmer,
want ik wil niet iedere keer de namen aanpassen."*

De keten verwacht `<YYYYMMDD>_<AccountId>_Fills.csv` (fills_pairing, journal_sync). Tradovate
exporteert als `Fills.csv` / `Fills (41).csv` / `Fills_92.csv`. Hier lezen we de kolommen
`Account` en `_tradeDate` (of `Date`) en splitsen we per account: één export met meerdere
accounts wordt meerdere bestanden. Lukt het parsen niet (geen `Account`-kolom), dan blijft de
oorspronkelijke naam staan — niets gaat verloren.
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import re

_SAFE = re.compile(r"[^A-Za-z0-9._-]+")


def _date_of(row: dict) -> "dt.date | None":
    for key in ("_tradeDate", "Date", "Timestamp", "_timestamp"):
        v = (row.get(key) or "").strip()
        if not v:
            continue
        for fmt in ("%Y-%m-%d", "%m/%d/%y", "%m/%d/%Y", "%m/%d/%Y %H:%M:%S", "%Y-%m-%d %H:%M:%S.%fZ"):
            try:
                return dt.datetime.strptime(v[:len(fmt) + 4] if "%f" in fmt else v, fmt).date()
            except ValueError:
                continue
        try:
            return dt.datetime.fromisoformat(v.replace("Z", "+00:00")).date()
        except ValueError:
            continue
    return None


def split_by_account(data: bytes, original_name: str) -> list[tuple[str, bytes]]:
    """-> [(bestandsnaam, inhoud)] — per account één bestand met de canonieke naam.
    Zonder bruikbare `Account`-kolom: [(original_name, data)]."""
    try:
        text = data.decode("utf-8-sig")
        reader = csv.DictReader(io.StringIO(text))
        if not reader.fieldnames or "Account" not in reader.fieldnames:
            return [(original_name, data)]
        rows = list(reader)
    except Exception:
        return [(original_name, data)]
    if not rows:
        return [(original_name, data)]

    groups: dict[str, list[dict]] = {}
    for r in rows:
        acct = (r.get("Account") or "").strip()
        if not acct:
            return [(original_name, data)]          # halve data = niet raden, origineel bewaren
        groups.setdefault(acct, []).append(r)

    out: list[tuple[str, bytes]] = []
    for acct, grp in groups.items():
        dates = [d for d in (_date_of(r) for r in grp) if d]
        stamp = (max(dates) if dates else dt.date.today()).strftime("%Y%m%d")
        safe_acct = _SAFE.sub("", acct) or "UNKNOWN"
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=reader.fieldnames, lineterminator="\n")
        w.writeheader()
        for r in grp:
            w.writerow(r)
        out.append((f"{stamp}_{safe_acct}_Fills.csv", buf.getvalue().encode("utf-8")))
    return out


def unique_path(directory: str, name: str, exists) -> str:
    """Nooit een bestaand bestand overschrijven: een tweede export van dezelfde dag krijgt
    een volgnummer. Dedup op fill-id in de lezers maakt overlap onschadelijk."""
    base, ext = name.rsplit(".", 1)
    cand = f"{directory}/{name}"
    n = 2
    while exists(cand):
        cand = f"{directory}/{base}-{n}.{ext}"
        n += 1
    return cand
