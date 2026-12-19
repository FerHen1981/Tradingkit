# Meting 19-12-2026 — El Toro NQ eval onder minimum-dagen + consistency

**Vraag Ferry:** FundedNext- en MFFU-evals behandelen alsof er minimaal 2 handelsdagen en een
30%-consistency-regel gelden; welke qty/TP past daarbij?

**Data:** NQ 1-minuut, 18-10-2022 → 17-10-2025 (3 jaar, Ferry-export 19-12), genormaliseerd met `prep.py`.
⚠️ Andere periode én ander instrument-bestand dan de novembermeting (MNQ 2023-09 → 2026-09); vergelijk
de absolute percentages daarom niet één-op-één met november. Delta-kolom leeg → CVD op OHLCV-proxy (default).

**Engine:** `backtest` EL_TORO, Pine-deploy-inputs 25-11: FVG 19–27 ticks, confirm 4, fixed stop 90 ticks,
max stop 90, expiry 9, geen recovery-trail, VWAP-veto aan; 1 tick slippage per kant, $1,55 commissie per kant;
Research-mode (geen account-halts in de engine). Trades per TP in `run_toro.py`.

**Overlay (`evalov3.py`):** rolling start op elke handelsdag, horizon 60 handelsdagen, $50k start, doel $3.000,
EOD-trailing $2.000 (FN lockt floor op +$100 bij piek +$2.100; MFFU lockt op $0 bij +$2.000), MFFU soft DLL
$1.000 (dag dicht), min dagen, consistency = beste dag ≤ X% van de totale winst op het moment van slagen,
`maxwins` = max winsten per dag (Pine `maxWinStreak`).

## Uitkomst (volle 3 jaar) — beste rij per regelset

| Regelset | Beste config | Slaagt | Breekt | Mediaan dagen |
|---|---|---|---|---|
| FN registry (0 dagen, geen consistency) | **4 NQ · TP 155 · max 1 winst/dag** | **49%** | 51% | **1** |
| MFFU registry (2 dagen, 50%) | 2 NQ · TP 122 · max 1 winst/dag | 36% | 64% | 5 |
| Ferry-aanname FN (2 dagen, 30%) | 1 NQ · TP 90 · max 1 winst/dag | 37% | 62% | 19 |
| Ferry-aanname MFFU (2 dagen, 30%) | 1 NQ · TP 90 · max 1 winst/dag | 34% | 64% | 17 |

Op het venster dat overlapt met de novemberdata (vanaf 22-09-2023): FN één-trade 52%, Ferry-aanname FN 44%
(1 NQ TP 90), MFFU-aanname 41%.

## Wat dit zegt
1. **De 30%-regel kost ~12–15 procentpunt slaagkans én 17–19 dagen per poging** t.o.v. "één trade en klaar".
   Als FundedNext die regel niet heeft (registry: geen), is hem vrijwillig toepassen duur.
2. **`maxWinStreak = 1` staat in elke toprij.** Meer dan één winst per dag verhoogt de beste-dag en de breukkans.
   De deploy-varianten hebben hem sinds 19-12 overal op 1.
3. **El Toro is op deze data per contract verliesgevend over 3 jaar** (alle TP's); zijn waarde is de slaagkans in
   de eerste dagen, niet de lange adem. Evals zijn een loterij met kans 1/3–1/2 per poging; reken de fee per
   funded account als fee ÷ slaagkans.
4. Breukpercentages 50–70% overal: de $2.000 trailing is krap voor een strategie met 90-tick stops op NQ.

Volledige tabel: `eval_results.csv`. Bestanden in `pine/deploy/2026-11-25/`: `…4c_TP155_fundednext` (één trade),
`…2c_TP122_mffu` (registry-route), `…1c_TP90_cons30_fundednext|mffu` (Ferry-aanname).
