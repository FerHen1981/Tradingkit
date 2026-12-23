# Herstel middleware + Scriptable-widget — stand 18-12-2026

> SM, op verzoek Ferry 18-12 (*"wat moet er gebeuren om de middleware en de Scriptable-app weer
> werkend te krijgen"*). Bron: repo + bord; **de VPS zelf kan ik niet zien.** Deel A is wat uit de
> repo vaststaat, deel B zijn de metingen die Ferry op de VPS doet, deel C de volgorde van herstel.

## A. Wat er aan de hand is (uit repo en bord)

1. **De middleware doet niets omdat er niets te doen is, niet omdat hij kapot is.** Sinds Apex de
   19 PA's innam staan er geen accounts in de config, staat `routePMT` in de eigen charts uit en
   komt er geen signaal binnen. Voor de nieuwe accounts (FundedNext, Topstep, Lucid) moet alles
   opnieuw ingericht: kanalen, accounts, tokens, webhooks, alerts.
2. **De live code loopt achter op de repo** (D-128): de receiver draait uit een aparte boom
   (`/root/mex-middleware-b`), niet uit de Tradingkit-checkout. Wat in de repo klaarstaat maar
   live ontbreekt: Discord-demping (D-116), dagstand-schrijver `fleet_daily` (D-163), runtime-
   snapshot-script (D-137), widget-token-fix (D-135), settings-tab (D-83/D-84), en alles van
   fase 3 straks. Eén deploy-ronde sluit dit.
3. **Fills zijn gestopt op 19-08.** Dashboard, widget en reconciliatie rekenen uit de
   Fills-CSV's in `EXPORTS_DIR` (handmatig geüpload via `/upload`) plus de Notion Accounts-DB.
   Geen uploads = bevroren cijfers. De widget is dus niet stuk; hij toont de laatste waarheid
   die hij kreeg. Er zijn twee bronnen mogelijk: handmatig uploaden per dag, of de Tradovate-
   poller (`app/tradovate.py`) met inloggegevens per account. ⚠️ Prop-firm-Tradovate-accounts
   staan API-toegang vaak niet toe; dat moet per firma gecheckt.
4. **De widget-token kan nu de settings schrijven** (D-135, fix in repo, niet uitgerold). Vóór
   de widget weer in gebruik gaat moet die fix live, anders is de telefoon-token een schrijftoken.
5. **`MEX_Today.js` op de telefoon is mogelijk niet de repo-versie** (D-105 historie). De
   repo-versie leest `https://app.mex-traders.com/api/widget?token=…`; de token-constante in
   het bestand is een placeholder en moet op de telefoon de echte read-only token zijn.

## B. Metingen op de VPS (Ferry plakt de uitvoer; alles read-only)

```bash
# 1 — welke services draaien, en sinds wanneer
systemctl list-units 'mex-*' --all --no-pager
systemctl list-timers 'mex-*' --all --no-pager
# 2 — welke code draait de receiver (D-128)
systemctl cat mex-receiver | grep -E 'ExecStart|WorkingDirectory|EnvironmentFile'
git -C /root/mex-middleware-b remote -v; git -C /root/mex-middleware-b log --oneline -3; git -C /root/mex-middleware-b status -sb
# 3 — env-NAMEN (geen waarden) van receiver en viewer
systemctl show mex-receiver -p EnvironmentFiles --no-pager; sudo grep -oE '^[A-Z_]+' /root/mex-config/.env 2>/dev/null | sort
systemctl show mex-viewer -p EnvironmentFiles --no-pager
# 4 — leeft de receiver, en wat zegt hij over dry-run/armed
curl -s http://127.0.0.1:5000/health || curl -s http://127.0.0.1:8080/health
# 5 — config-store en kluis: hoeveel accounts/kanalen, welke geheimen (namen)
curl -s -H "Authorization: Bearer $MEX_CONFIG_API_TOKEN" http://127.0.0.1:5000/api/config | head -c 1500
curl -s -H "Authorization: Bearer $MEX_CONFIG_API_TOKEN" http://127.0.0.1:5000/api/secrets
# 6 — fills: laatste bestand
ls -lt /root/exports | head -5
# 7 — widget-endpoint met de read-only token (geeft JSON of 401)
curl -s "https://app.mex-traders.com/api/widget?token=$WIDGET_TOKEN" | head -c 600
# 8 — fouten van de laatste 24 uur
journalctl -u mex-receiver -u mex-viewer -u mex-routed-journal --since -24h -p warning --no-pager | tail -40
```
(Poortnummers: pas aan naar wat `systemctl cat` toont.)

## C. Volgorde van herstel

**Middleware (receiver) — Middleware App, met Ferry voor de VPS-stappen**
1. **Deploy-gat dichten (D-128):** de live boom gelijktrekken met de repo (of de service op de
   Tradingkit-checkout zetten), `dotnet publish`, `systemctl restart mex-receiver`, en daarna
   `/api/config/audit` → 200 als bewijs dat de nieuwe code draait. Zelfde ronde: snapshot-script
   installeren (D-137), zodat `docs/runtime-snapshot.md` eindelijk de repo bereikt.
2. **Kluis vullen** via `PUT /api/secrets/{naam}` (recept in `docs/inrichting-bot-stripe.md` A4):
   `pmt_tradovate` (token PMT-account 1), `pmt_tradovate_2` (PMT-account 2), `discord_eval`,
   `discord_funded`, `discord_live`, later `rithmic_pmt`, `discord_personal`.
3. **Config vullen** via `/api/config` (of de settings-tab zodra D-83/D-84 live zijn): per firma
   een kanaal (`transport`, `token_ref`, `discord_webhook_ref`), per account een regel
   (`channel`, `strategy`, `status`, `caps`). Zonder accounts blijft de receiver doorsturen
   zoals Pine het stuurt — dat is het gedrag van vandaag.
4. **Env opschonen:** `MEX_ACCOUNT_QTY` weg (D-122: qty blijft in Pine), `MEX_PMT_RITHMIC_ACCOUNTS`
   weg zodra het kanaal het transport draagt, `MEX_DRY_RUN=false` pas als stap 6 schoon is.
5. **Eigen charts:** basis-scripts v3.13.9, `routePMT` + `routeDiscord` + `routeJournal` aan,
   alert-URL = `https://<receiver-host>/signal/<secret>`, conditie *Order fills and alert()
   function calls* (de middleware leest het journaal uit `alert_message`). Oude alerts weg,
   nieuwe aanmaken — zelfde regel als voor de directe PMT-gebruikers.
6. **Proefweek in DRY_RUN:** het fan-out-venster toont per signaal de routed-regels; pas bij nul
   afwijzingen `MEX_DRY_RUN=false` en `armed:true`.

**Dashboard en widget — Middleware App + Ferry (telefoon)**
7. **D-135 uitrollen** (zit in stap 1) zodat de widget-token alleen leest.
8. **Fills-bron kiezen:** (a) dagelijks Fills-CSV per account via `/upload` — werkt vandaag,
   handwerk; (b) Tradovate-poller met inloggegevens per account in de kluis — alleen als de
   firma API-toegang toestaat. Zonder een van beide blijft de widget op 19-08 staan.
9. **Notion Accounts-DB bijwerken:** de 19 Apex-PA's op gearchiveerd, de nieuwe accounts erin;
   `account_health` en `dashboard_state` lezen die tabel (`NOTION_TOKEN` + `NOTION_ACCOUNTS_DB`).
10. **Widget op de telefoon:** `middleware/scriptable/MEX_Today.js` uit de repo in Scriptable
    plakken, de token-constante vervangen door de read-only token, widget-parameter op
    `today`/`week`/`total`. Test: één keer openen in Scriptable geeft de JSON van `/api/widget`.
11. **Dagstand (D-163):** `fleet_daily` als timer (06:00) zodat de MEX-Dagstand in Notion zonder
    handwerk gevuld wordt; de geplande Claude-taken lezen daaruit.

**Wat niet hoeft:** `middleware/app/main.py`, `router.py` en `brokers/` draaien niet live en
blijven uit (CLAUDE.md). Geen Python-fan-out herbouwen; de .NET-receiver is het pad.

## D. Meting 19-12 (Ferry, stap 1) — samenvatting

- Services actief: `mex-receiver` (poort 5000, dotnet, `dryRun:false armed:true pmtConfigured:true`), `mex-viewer`
  (poort 8080, python, uit `/root/mex-journal/middleware`), `mex-lab` (8090). Timers lopen: routed-journal (1 min),
  account-health en journal-sync (5 min), reconcile (17:30 ET), runtime-snapshot (uur), lab-autopull (2 min).
- **Receiver-bron = `/root/mex-middleware-b`**, eigen git-repo (`master` @ `06e71af` *Fase D werkend*), met
  **ongecommitte wijziging in `Program.cs`**. Dit is D-128 in zijn echte vorm: de repo-receiver (`middleware/dotnet-receiver`)
  en de live receiver zijn twee bomen. 🔴 De lokale wijziging moet eerst gelezen worden voordat er iets vervangen wordt.
- `/root/mex-journal` = Tradingkit-checkout, werkbranch, actueel (`c3cc7c7`). Alleen `backtest/specs/custom.yaml` ongetrackt.
- Receiver-unit heeft **geen EnvironmentFile**; env staat in de unit zelf of een drop-in (namen nog op te vragen).
- Fills: laatste upload 19-08 (`Fills (38..40).csv`).

## E. Meting 19-12 (stap 2) — het deploy-gat is kleiner dan gedacht

- **Live `Program.cs` is byte-gelijk aan de repo** (zelfde md5, 1389 regels); de "lokale wijziging" in
  `/root/mex-middleware-b` is alleen een diff tegen de verouderde HEAD van die aparte repo. Build-dll 08-10 09:07,
  bron 08-10 09:07, repo-receiver sindsdien ongewijzigd → **de draaiende receiver = de repo-code**. D-116 (demping)
  draait dus. Endpoints `/api/config/audit` en `/api/secrets` → 401 (bestaan).
- Viewer herstart 09-12, `viewer.py` laatst gewijzigd 05-11 → **D-135 draait.**
- **Wat ontbreekt:** `mex-fleet-daily.timer` niet geïnstalleerd (D-163); snapshot-script op de VPS waarschijnlijk de
  oude versie (D-137, timer loopt maar bestand bereikt repo niet); config-store leeg (`mex.json` 63 bytes), kluis-bestand
  bestaat nog niet; één Discord-webhook (`MEX_DISCORD_WEBHOOK`), geen `NOTIFY_WEBHOOK_*`; geen `MEX_ACCOUNT_QTY` (D-122 ✓).
- Env-namen receiver: `MEX_WEBHOOK_SECRET MEX_PMT_URL MEX_DRY_RUN MEX_DISCORD_WEBHOOK MEX_CONFIG_API_TOKENS
  MEX_RENDER_* MEX_CARD_MAX_PER_MINUTE DOTNET_SYSTEM_NET_DISABLEIPV6`.
- **Gevolg voor stap C1:** geen code-herstel nodig; wel de bouwbron verleggen naar de Tradingkit-checkout zodat
  D-199/D-200 straks via `git pull` + `dotnet publish` landen. Dat kan nu, zonder posities en zonder alerts.

## F. Stap 4 uitgevoerd 19-12 10:25 UTC — receiver draait uit de checkout

- Build `347599a` uit `/root/mex-journal` → `/root/mex-receiver-build/20261219b`, `appsettings.json` meegekopieerd
  (sleutels: `Mex:SharedSecret`, `Mex:IntentStorePath`, `Mex:DiscordWebhookEnvVar`, `Logging`). Drop-in
  `/etc/systemd/system/mex-receiver.service.d/10-build.conf`; origineel unit-bestand ongewijzigd = terugweg.
- Health na herstart: `alive · dryRun:false · armed:true · pmtConfigured:true`. **D-128 gesloten.**
- Volgende deploys: `bash middleware/deploy/mex-receiver-deploy.sh` (nieuwe map per deploy, drop-in, herstart,
  health-check); terugweg `mex-receiver-rollback.sh`. `/root/mex-middleware-b` is vanaf nu alleen nog de bron van
  `appsettings.json` en kan later weg zodra die drie sleutels als env in de unit staan.

## G. Stap 5 uitgevoerd 19-12 10:30–10:45 UTC — kluis, config en routing live bevestigd

- Kluis: `discord_eval`, `discord_funded`, `discord_live` gezet (eerste poging: twee lege waarden en één dubbel
  geplakte URL van 242 tekens → Discord 404; hersteld met lengtecontrole 121).
- Config v2: drie accounts met `phase` (2× eval, 1× live) en alias (eerste 2 + laatste 3 tekens van het id).
- **Routingtest met echte kaarten:** FN-alias → eval (204), MFFU-alias → eval (204), numeriek live-id → live.
  Kaarten zonder account (halt, config) gaan naar `MEX_DISCORD_WEBHOOK` = het live-kanaal.
- Leerpunten voor de kluis-API (→ Middleware App): een lege waarde geldt als DELETE en antwoordt 200; een
  dubbel geplakte URL wordt zonder vorm-check opgeslagen. Voorstel: 400 op lege body bij PUT (DELETE apart),
  en voor `discord_*` een vormcheck op `https://discord.com/api/webhooks/<id>/<token>`.

## H. 19-12 — funded-slot getest, config-kanaal, en wat stap 6 écht is

- Funded-slot bevestigd met een tijdelijk testaccount (kaart → #funded, config daarna weer drie accounts).
- Ferry heeft nu **2 PMT-abonnementen**, schaalt naar 3 zodra er funded accounts zijn (verwacht 22-12).
- **Alle alerts wijzen al naar de middleware** — stap 6 is dus geen alert-verhuizing maar een **versie-update**:
  op de charts draaien **El Toro `v1.0.2-NQ-HF-INTRA`** en **El Tesoro `v3.10.0`**, allebei ver vóór de bevroren
  `v3.13.9` (geen validFrom/validUntil-venster, geen D-150, geen v3.13.x-fixes). Een alert bevriest het script,
  dus per chart: script vervangen, inputs zetten, alert opnieuw.
- Nieuw: kaarten zonder herkend account gaan naar kluis-slot **`discord_config`** (nieuw `#config`-kanaal) in
  plaats van de globale env-webhook; env blijft vangnet. Ferry wil in dat kanaal ook accounts kunnen opvoeren
  (`id, firma, fase`) — dat is bot-werk (D-204, bijgeschreven).

## I. 19-12 — oorzaak widget gevonden: `VIEWER_API_TOKEN` staat niet op de viewer

- Meting Ferry: `token-lengte: 0`; `/api/widget` → 401 zonder én met token. De read-only token waarmee de telefoon
  leest bestaat niet in de omgeving van `mex-viewer`, dus géén enkele widget kon ooit data krijgen sinds die env
  wegviel (viewer herstart 09-12). Niet het script, niet de fills: de poort zat dicht.
- Fix: drop-in `/etc/systemd/system/mex-viewer.service.d/10-widget-token.conf` met `Environment=VIEWER_API_TOKEN=…`
  (mode 600), viewer herstarten, zelfde token op regel 23 van `MEX_Today.js`. De token is per D-135 alleen-lezen.
- Daarna toont de widget vermoedelijk **DATA T/M 19-08** — dat is stap 8 (fills-bron), geen fout.

### I-correctie (19-12, later): de token bestond wél

Mijn meting las `systemctl show -p Environment` en miste het **EnvironmentFile** `/root/mex-journal/middleware/.env`;
daar staat `VIEWER_API_TOKEN` (23 tekens) en het draaiende proces ziet hem. De 401's kwamen doordat mijn variabele
leeg was. Drop-in verwijderd; de token in de chat was nooit actief. Oorzaak van de dode widget is dan: de token op
de telefoon wijkt af van die in `.env` (nog te bevestigen met de curl-test op 200). Leerpunt voor D-137: de
runtime-snapshot moet env-namen uit **beide** bronnen tonen.

## J. 19-12 — widget-endpoint werkt; de cijfers lopen tot 18-12 (correctie op A.3)

- `GET /api/widget?token=<.env-token>` → **200**, `dataThrough: 2026-12-18`. Oorzaak dode widget: **token op de
  telefoon ≠ token in `middleware/.env`.** Fix: token overtypen op regel 23 van `MEX_Today.js`.
- **Correctie op A.3:** het dashboard staat níét bevroren op 19-08. Er is een bron die tot gisteren loopt (vermoedelijk
  de routed-journal/Notion Trade Journal-keten van D-163, niet de Fills-CSV's). ➡️ Middleware App: bevestig de bron,
  en beoordeel de inhoud — "gisteren" toont 32 trades en ≈ −$15.470, totaal ≈ $39.527 gerealiseerd; echte accounts,
  sim, of oude Apex-historie door elkaar? (D-74/D-121-gebied.)

## K. 19-12 14:40 — widget hersteld (bevestigd met schermafbeelding)

- `MEX · TODAY` toont live data (geen GEEN DATA / DATA T/M). Oorzaak was uitsluitend de token op de telefoon.
- Nog zichtbaar uit de Notion Accounts-DB: rode stip (accounts op *breached*) en `10a` actieve evals — de oude
  Apex-accounts staan daar nog. → stap 9 (Accounts-DB opschonen) + inbox 81.

## L. 19-12 (avond) — drie bevindingen uit de routed-log en `.env`

1. 🔴 **De widget-token in `.env` was gelijk aan de plaatsvervangerwaarde uit het repo-script** (dus publiek bekend).
   Lees-toegang tot de vlootcijfers met een bekend woord. Rotatie-commando aan Ferry gegeven (nieuwe willekeurige
   waarde in `.env`, viewer herstart, telefoon bijwerken). Regel: een repo-plaatsvervanger mag nooit de echte waarde zijn.
2. **Routed-log 17/18-12: 45–55 PMT-regels per dag voor het FundedNext-eval-account** (oude El Toro v1.0.2, intraday)
   en 5 voor het live-account; 179–208 Discord-kaarten zonder account (oude kaartvorm → sinds vandaag `#config`);
   33–78 regels `unknown` (tekstalerts van oude scripts). Verklaart "32 trades / −$15k gisteren" in de widget.
   Open: zijn die PMT-orders uitgevoerd (`result`)? Zo ja → FN-chart z.s.m. om, niet pas maandag.
3. **Besluit Ferry: schone lei** → `DASH_SKIP=209,APEX` als drop-in op viewer, public-stats, reconcile; Apex-fills blijven
   op schijf. Accounts-DB: oude Apex-rijen op Archived, drie nieuwe rijen toevoegen (stap 9).

## M. 19-12 (avond) — 🔴 FN-eval handelt live met de oude config

- Routed-log 18-12: **55 PMT-orders voor het FundedNext-eval-account, alle "Successfully send"** → El Toro v1.0.2
  intraday draait echt op dat account. De widget-"gisteren" (−$15.470, 32 trades) is dit account, intent-gebaseerd.
  Actie Ferry: alert pauzeren, saldo/DD bij FundedNext nakijken, chart direct om naar `4c_TP155_fundednext` (PMT-token
  voor FN bestaat al — tweede abonnement = FundedNext). MFFU wacht op maandag.
- `DASH_SKIP=209,APEX` actief op viewer/public-stats/reconcile: trades gefilterd (spark veranderd), maar `realized`
  komt uit de Notion Accounts-DB → Apex-rijen archiveren (stap 9) vóór het totaal klopt.
- Token-rotatie nog niet bevestigd.
- Wens Ferry: vijf eigen iconen (rode/groene vlam, rode/groene stier, grijze stip) in Discord-kaarten → als server-emoji
  uploaden, namen aanleveren; Pine Dev (titels) + renderer. Cosmetisch, na de punten hierboven.

## N. 20-12 — stap 6 volgens Ferry gedaan: drie charts op de deploy-bestanden

- Ferry meldt: FundedNext → `4c_TP155_fundednext`, MFFU → `2c_TP122_mffu`, Apex live → `LIVE_1c_TP120`; alerts opnieuw
  aangemaakt op de middleware-URL. Nog te bevestigen via de CONFIG-kaarten per kanaal (eval ×2, live ×1).
- Account-id MFFU volgens PMT wijkt af van het id van 19-12 → config-update naar versie 3 met alias `MF015`.

## O. 20-12 — standen van de drie accounts (bedragen alleen in Notion), MFFU op halt, iconen

- Ferry: FN start vers; MFFU en live hebben al gedraaid (Tradovate Performance-exports geleverd; die matchen de door
  Ferry genoemde standen). De app leest **Fills**-exports, geen Performance-exports → juiste export kiezen of parser
  uitbreiden (Middleware App).
- 🔴 **MFFU-eval heeft nog maar een paar honderd dollar tot de drawdown-grens**; één verliezer van El Toro (90-tick stop)
  breekt hem, ook op 1 NQ. Advies: `status: halted` in de config, maandag reset/nieuw account op het nieuwe MFFU-token.
- CONFIG-kaarten verschijnen pas bij de eerste tik na de alert → controle maandag bij marktopening.
- Iconen: Ferry's namen Super Bearish · Bearish · Neutral · Bullish · Super Bullish → server-emoji `mex_super_bearish` …
  `mex_super_bullish`; marktbias, niet trade-events (inbox 83 aan Pine Dev).

## P. 20-12 — besluiten Ferry: MFFU op 1 contract, emoji later, Fills via uploadpagina

- MFFU-eval blijft handelen op **1 NQ** (El Toro tweedaags); Ferry accepteert dat één verliezer het account kan breken
  en koopt dan een nieuw account. Config-status `active`.
- Fills-exports (live + MFFU) geleverd in het juiste formaat; Ferry uploadt ze via `/upload` zodat `/root/exports` ze krijgt.
- Emoji (inbox 82/83) geparkeerd tot Ferry er tijd voor heeft.

## Q. 20-12 — live-stapel gebouwd; accountlijst leeg door ontbrekende Starting Balance

- Fills van live + MFFU zijn verwerkt (90 trades, MGC-edge negatief zoals Tradovate). Accountlijst leeg: de drie
  nieuwe Notion-rijen missen Starting Balance (Current Balance is een formule die daarop leunt); `account_health`
  skipped 3. Ferry vult Starting Balance + Account Size; daarna Accounts 3 en buffers.
- D-200c: fase uit `mex.json` → dashboard; stage `money` (funded+live, standaard) en `live`; widget derde kolom.
  Uitrol: `git pull` in `/root/mex-journal` + `systemctl restart mex-viewer`; widget-script opnieuw op de telefoon.

## R. 23-12 — Trade Journal opgeschoond: twee schrijvers, één waarheid

- Bevinding: `journal_sync` (fills, sleutel `NNN_<buyfill>_<sellfill>`) en `routed_journal` (intenties uit de
  routed-log, sleutel `NNN_R<tijd><sym><L/S>_`) schreven allebei in het Trade Journal, zonder elkaar te kennen.
  Gevolg: live en MFFU dubbel geteld, FundedNext 133 spookregels (oude intraday-chart, nooit gevuld).
  De fills-regels stonden wél op de juiste accounts — "alles op live" was dubbeltelling, geen verkeerde koppeling.
- Actie SM (akkoord Ferry): **258 routed-regels naar de prullenbak** (FN 133 · live 86 · MFFU 39), fills-regels
  (live 77 · MFFU 13) blijven. `mex-routed-journal.timer` schreef op 21/22/23-12 nog steeds (nieuwe regels) → moet
  **uit** op de VPS, anders komen ze terug. Besluit nodig: routed_journal definitief uit (fills = waarheid) of ombouwen
  tot intentie-laag zonder P&L (Middleware App).
