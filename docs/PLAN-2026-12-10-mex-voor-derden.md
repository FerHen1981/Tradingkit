# PLAN 2026-12-10 — MEX voor derden: eigen kanaal, eigen inlog, eigen webhook

> Besluiten Ferry 10-12 (chat SM/CLO). Dit plan hangt **achter** fase 3 van
> `PLAN-2026-09-27-herijking.md` (D-199 fan-out, D-200 Discord uit config) en achter de
> uitrol van de settings-tab (D-83/D-84). Het doorkruist de volgorde van dat plan niet.
> Borditems worden pas uitgegeven als een stap binnen de week opgepakt wordt.

## 0. Wat Ferry besloten heeft

| # | Besluit | Gevolg |
|---|---|---|
| 1 | Onboarding **via Discord, per gebruiker**, met een stappenplan in een privékanaal | Discord-bot nodig (kanalen aanmaken, rechten zetten, berichten sturen) |
| 2 | **Eigen webhook-URL per gebruiker** uit de middleware | `/signal/{token}` krijgt een token per gebruiker; de URL identificeert de gebruiker → accounts, PMT-token, Discord-kanaal. Vervangt de groepssleutel in het account-veld (D-199) |
| 3 | PMT-token **nooit in Discord-tekst**; de bot stuurt een eenmalige link naar een formulier achter de eigen inlog; het formulier schrijft in de kluis | Ferry ziet het token niet terug. ⚠️ Eerlijk: de server gebruikt het token om orders te plaatsen, dus wie root heeft op de VPS *kan* erbij. "Niet zichtbaar" ≠ "geen toegang" — dat hoort zo in de voorwaarden |
| 4 | Juridisch afgeschermd; gebruikers krijgen inzicht; per gebruiker **eval · funded · live · personal** | Voorwaarden + disclaimer + privacyverklaring vóór de eerste gebruiker; app filtert alles op gebruiker en fase |
| 5 | **Gebruiker is verplicht zijn documenten (fills/statements) te uploaden** om zijn stand actueel te houden | Upload-flow in de app; zonder upload toont de app alleen "verstuurd/bevestigd", gelabeld als zodanig |
| 6 | Alles buiten het standaardpakket: **$250 per uur** | Het standaardpakket moet dus scherp afgebakend zijn (§2) |

## 0b. Antwoorden Ferry 10-12 (tweede ronde) — op de punten uit §3

| Punt | Antwoord | Gevolg |
|---|---|---|
| 1 vergunning | *"laten we gaan"* | Bouwen start. **De jurist-check blijft de voorwaarde voor de eerste live-gebruiker**; eval/funded (sim) eerst. |
| 2 firma-regels | *"dat komt wel goed"* | Ferry's risico-afweging; in de voorwaarden blijft staan dat de gebruiker zelf instaat voor zijn firma-regels. |
| 3 voorwaarden · 4 privacy | *"die regelen we wel"* | SM schrijft het concept (D-205); Ferry laat het toetsen. |
| 5 bedrijfsmatig | *"kan ook privé"* | Geen eis op ondernemingsvorm; facturatie-keuze bij Ferry. |
| 6 kosten | onboarding geeft een **opsomming van de kosten** | Kostenlijst is stap 1 van het stappenplan (`docs/onboarding-derden.md`). |
| 7 script | **niet verder delen**; toegang via het **maandabonnement**, draaiend op TradingView | Script als invite-only op TradingView, gekoppeld aan betaling. `pine/deploy/share/` wordt bevroren op v3.13.9 en niet meer bijgewerkt. |
| 8 storing | SL/TP worden **bij entry als bracket bij de broker gezet** | Correct: `dollar_sl`/`dollar_tp` zitten in de PMT-body, de broker houdt ze. Wat bij uitval wél wegvalt: trailing/breakeven-updates en de halt-close. Zo benoemen in de voorwaarden. |
| 9 offboarding | **één onboarding**; mislukt de betaling, dan doe je niet meer mee | Betaling is de poort: niet betaald → URL-token uit, script-toegang uit, kanaal archief. Automatisch, geen handwerk. |
| 10 support | betaald = een aantal vragen, **mogelijk op credits** | Credits per maand in het abonnement; daarboven $250/uur. Aantal: Ferry. |

## 1. Fasen

```
A  Fundament      bot + token-per-gebruiker in de middleware + voorwaarden      LIVE PAD
B  Onboarding     stappenplan in Discord, formulier voor PMT-token, webhook-URL uitreiken
C  Inzicht        eigen inlog in de app, filter per gebruiker en fase, upload van statements
D  Extra's        nieuws-waarschuwingen, payout-radar, weekrapport (§4)
```

**A — Fundament · Middleware App + Ferry (juridisch)** · 🔴 raakt het live pad
- Token per gebruiker in `/signal/{token}`: token → gebruiker → zijn kanalen/accounts in de config-store. Het bestaande gedeelde token blijft voor Ferry's eigen vloot.
- Isolatie: een fout in de config van gebruiker X mag nooit een order van gebruiker Y raken; per gebruiker een eigen kill-switch en eigen dagcaps.
- Discord-bot met `Manage Channels` en `Manage Webhooks`; bot-token in de kluis. Per gebruiker: privékanaal (alleen de gebruiker + Ferry), webhook erin, verwijzing in de config.
- Voorwaarden, disclaimer en privacyverklaring staan **vóór** de eerste gebruiker (§3).
- Acceptatie: twee testgebruikers, elk een eigen URL, elk een eigen kanaal; een signaal op URL 1 verschijnt alleen in kanaal 1 en alleen op de accounts van gebruiker 1. In DRY_RUN, een handelsweek, byte-voor-byte (D-88).

**B — Onboarding · Middleware App**
- Bot leidt door het stappenplan: (1) welke firma/fase/account, (2) eenmalige link naar het token-formulier, (3) de webhook-URL en de alert-instelling ("Any alert() function call", Message ongemoeid), (4) testsignaal, (5) bevestiging dat het kanaal leeft.
- Het script zelf: **als invite-only, beschermd script op TradingView** uitgeven, niet als `.pine`-bron. Dan blijft de code dicht en kan toegang per gebruiker ingetrokken worden (betaling, misbruik, vertrek). De share-map (`pine/deploy/share/`) is daarmee een overgangsmaatregel.
- Offboarding: toegang script intrekken, URL-token ongeldig maken, PMT-token uit de kluis wissen, kanaal archiveren. Dit hoort in dezelfde stap als onboarding, niet later.

**C — Inzicht · Web + Middleware App**
- Gebruikersbeheer in de cockpit: eigen inlog, eigen gebruikersrij, gekoppelde accounts, wachtwoord-reset. Alles filtert op de ingelogde gebruiker.
- Drie zichtbare lagen per account, net als intern (fase 4): *bedoeld* (wat de strategie stuurde) · *bevestigd* (wat PMT antwoordde) · *afgestemd* (uit de geüploade statements). De app zegt bij elk cijfer uit welke laag het komt.
- Upload-flow voor statements/fills per account; herinnering via de bot als een account langer dan N dagen geen upload heeft.
- Indeling per gebruiker: eval · funded · live · personal, dezelfde fasen als Ferry's eigen vloot.

**D — Extra's** · zie §4; pas na C.

## 2. Standaardpakket versus $250/uur

Standaard (inbegrepen): kanaal, webhook, script-toegang, het stappenplan, de app-inlog, de drie lagen, de bot-herinneringen, de extra's uit §4 zodra ze er zijn.
Tegen $250/uur: alles wat één gebruiker apart vraagt — eigen instellingen buiten de bevroren configs, hulp bij TradingView/PMT/broker-problemen die niet aan de middleware liggen, analyse van zijn eigen resultaten, firma-keuze-advies, migraties.
⚠️ Zet in de voorwaarden wat *niet* inbegrepen is, anders wordt elk Discord-bericht een supportvraag.

## 3. Waar Ferry nog aan moet denken (niet bouwen, wel regelen)

1. 🔴 **Vergunningplicht.** Orders van derden geautomatiseerd doorzetten naar een broker kan in Nederland een beleggingsdienst zijn (AFM). Voor sim-accounts bij prop-firms ligt dat anders dan voor **live** brokeraccounts met echt geld. Dit is geen inschatting die een Scrum Master mag maken: **één gesprek met een jurist vóór de eerste live-gebruiker.** Tot die tijd: alleen eval/funded (sim) voor derden.
2. **Firma-regels per firma.** Veel prop-firms verbieden accountbeheer door derden of signaalkopiëren tussen personen. Per firma waar gebruikers handelen vastleggen wat mag, en in de voorwaarden zetten dat de gebruiker daar zelf voor instaat.
3. **Voorwaarden en disclaimer.** Geen beleggingsadvies; gebruiker handelt op eigen account en eigen risico; geen garantie op uptime of uitvoering; wat er gebeurt bij een gemiste exit door een storing; aansprakelijkheid uitgesloten zover de wet toelaat; opzegging en offboarding.
4. **Privacy (AVG).** Discord-ID, PMT-token, account-ID's, handelsdata en geüploade statements zijn persoonsgegevens. Privacyverklaring, bewaartermijn, verwijdering bij vertrek, verwerking op de VPS (waar staat die, welke hoster).
5. **Bedrijfsmatig.** Facturatie voor $250/uur en eventueel abonnement, btw, KvK-inschrijving, en of dit onder de bestaande onderneming valt.
6. **Kosten aan hun kant.** Eigen TradingView-abonnement met webhooks, eigen PMT-abonnement, eigen prop-firm-accounts. Dat moet in het stappenplan staan, anders strandt de onboarding bij stap 2.
7. **Operationeel.** Wat als de VPS uitvalt tijdens een open positie van een gebruiker — wie sluit, en staat dat in de voorwaarden? Per-gebruiker kill-switch; PMT-limieten bij veel gebruikers tegelijk; monitoring die Ferry wekt vóór een gebruiker het merkt.
8. **Toegang tot het token.** Zie §0 punt 3: "Ferry kan er niet bij" is als UI-eigenschap waar, als technische claim niet. Zo formuleren in de voorwaarden.
9. **Tijd.** Elk nieuw deel (bot, inlog, upload) is een nieuw stuk dat onderhoud vraagt naast de eigen vloot. Het $250-tarief beschermt de uren, niet de aandacht.

## 4. Wat extra aangeboden kan worden (bestaat al of ligt dichtbij)

| Aanbod | Bron die er al is | Werk |
|---|---|---|
| **Nieuws-waarschuwing** vóór CPI, FOMC, NFP, PPI, ECB in elk kanaal, X minuten vooraf | economische kalender (te koppelen) + bot | klein |
| **Nieuws-rem**: dagcap/halt per account automatisch dicht rond zulke events, als de gebruiker dat aanzet | bestaande halt-poort per account | klein, na fase A |
| **Payout-radar** per account: wanneer voldoe je aan de payout-regels van je firma | `data/propfirms.json` + geüploade statements | middel |
| **Daily Outlook en Recap** in een gedeeld kanaal | bestaande geplande taken (Content Hub) | klein |
| **Weekrapport** per gebruiker: bedoeld/bevestigd/afgestemd, caps geraakt, eval-voortgang | fase C | middel |
| **Firma-keuze**: wat onze metingen zeggen over eval-slaagkans en payout per strategie per firma | metingen 24/25-11 | $250/uur-dienst, geen standaard |
| **Account-gezondheid**: afstand tot trailing drawdown en daglimiet, uit de geüploade statements | fase C | middel |

⚠️ Alles wat als "kans" of "verwachting" aan derden gepresenteerd wordt valt onder §3 punt 1 en 3. De OOS-regel geldt ook hier: **nergens claimen dat de vloot out-of-sample bewezen is.**

## 0c. Besluit 19-12 — distributie van het script: weg A (invite-only op TradingView)

Ferry koos A boven B (signaalservice via de middleware). Gevolgen:
- Leden draaien het script op hun eigen TradingView met eigen alerts; materiaal = `pine/deploy/share/`
  (v3.13.9-pmt) + `docs/handleiding-alerts-pmt.html`. De webhook kan naar PMT direct óf naar hun
  eigen middleware-URL (D-203) — alleen via de middleware krijgen ze kanaal, caps en stats.
- **TradingView-regels (19-12):** invite-only vraagt **Premium of Ultimate** op Ferry's account.
  Privé invite-only: maximaal **5 gebruikers** en **geen betaling voor toegang** (ban-risico).
  Betaald = **publiek** invite-only onder de vendor-eisen (openbare publicatie met beschrijving,
  house rules, moderatie). Toegang alleen aan wie er expliciet om vraagt.
- Open besluit Ferry: privé (≤5, script gratis, het abonnement dekt de dienst) of publiek vendor.
