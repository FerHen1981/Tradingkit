# Onboarding derden — stappenplan, kosten, spelregels, concept voorwaarden

> D-205 · concept SM 10-12. Bron voor de berichtenreeks van de Discord-bot (D-204) en voor de
> pagina's in de app. **De voorwaarden en de privacyverklaring zijn een concept en geen
> juridisch advies — Ferry laat ze toetsen vóór de eerste gebruiker.** Prijzen van derden
> zijn peildatum 10-12-2026 en worden bij elke onboarding opnieuw getoond uit de bron.
> Open plekken staan als `[FERRY: …]`.

## 1. Het stappenplan (berichten van de bot in het privékanaal)

**Stap 0 — Welkom.** Dit kanaal zien alleen jij en Ferry. Hier doorloop je zes stappen; aan het
eind draait het script op jouw account en komen jouw meldingen hier binnen.

**Stap 1 — Wat het je kost.** Zie §2. Je gaat pas verder als je de lijst gelezen hebt
(reactie ✅).

**Stap 2 — Je account.** Beantwoord in dit kanaal: firma · programma (eval / funded / personal;
live brokeraccounts alleen na akkoord van Ferry) · accountgrootte · het account-ID zoals de broker het toont. Eén account per
antwoord; meer accounts = meer antwoorden. ⛔ Stuur hier **nooit** je PMT-token of wachtwoord.

**Stap 3 — Je PMT-token.** Je krijgt een eenmalige link naar een formulier achter je eigen
inlog op `app.mex-traders.com`. Daar plak je het token. Het formulier slaat het op in de
kluis van de server; het wordt daarna aan niemand getoond, ook niet aan Ferry. De link
werkt één keer en vervalt na 24 uur.

**Stap 4 — Je webhook-URL en de alert.** Je krijgt een persoonlijke URL. In TradingView: open
het script op de juiste chart, maak een alert met conditie **"Any alert() function call"**,
plak de URL in het webhook-veld, laat het Message-veld **ongemoeid**. In de script-inputs:
`→ PMT Tradovate` aan, Discord/Journal uit, token- en account-velden **leeg** (de server vult
ze uit jouw kluis).

**Stap 5 — Testsignaal.** Druk in dit kanaal op 🧪. De server stuurt een testbericht door het
hele pad in proefstand (er wordt geen order geplaatst) en meldt hier wat er aankwam.

**Stap 6 — Live.** Na een geslaagd test en een geslaagde betaling (§3) zet Ferry je account op
actief. Vanaf dan: elke entry, exit, halt en dagcap verschijnt hier.

**Daarna — je plicht.** Je uploadt je statements/fills in de app zodat je stand klopt (§3.4).
Zonder upload toont de app alleen "verstuurd" en "bevestigd", en dat staat er dan ook bij.

## 2. Kostenlijst (wordt getoond in stap 1)

| Post | Aan wie | Bedrag (peildatum 10-12) | Opmerking |
|---|---|---|---|
| TradingView, betaald plan met webhooks | TradingView | vanaf **$14,95/maand** (Essential, maandelijks) | gratis plan kan geen webhooks; 2FA verplicht |
| PickMyTrade | PMT | **$50/maand** of $500/jaar | één abonnement per broker-login |
| Prop-firm-account, voorbeelden 50K | de firma | FundedNext Rapid Pro **$149,99** eerste keer / $174,99 herhaald / reset $172,99 · Topstep Combine **$49/maand** (+ $149 activatie bij funded) · andere firma's: eigen prijslijst | uit `data/propfirms.json`; eval-fee komt terug als je faalt en opnieuw koopt |
| Broker-commissie | Tradovate/Rithmic | per contract per kant, bv. micro's ≈ $0,37–0,52 incl. fees | afhankelijk van firma-plan |
| **MEX-abonnement** | Ferry | **$250 per maand** (basistarief; hogere tiers mogelijk) | inclusief: kanaal, URL, script-toegang, app-inlog, **2 vragen-credits** per maand |
| Extra hulp | Ferry | **$250 per uur** | alles buiten §3.2 |

De gebruiker betaalt alle posten zelf, rechtstreeks aan de leverancier. Ferry int alleen het
MEX-abonnement en het uurtarief.

## 3. Spelregels

### 3.1 Betaling is de poort
Eén onboarding. Het abonnement loopt per maand via **Stripe** (automatische incasso op kaart). Mislukt een betaling,
dan gaat je URL uit, wordt je script-toegang ingetrokken en je kanaal gearchiveerd. Er is
geen tweede onboarding; opnieuw meedoen betekent opnieuw betalen en opnieuw door het
stappenplan.

### 3.2 Wat inbegrepen is, en wat niet
Inbegrepen: het kanaal, de URL, het script (invite-only op TradingView), het stappenplan,
de app-inlog met je eigen cijfers, de bot-herinneringen, en de extra's zodra ze er zijn
(nieuws-waarschuwingen, payout-radar, weekrapport). Plus **2 vragen** per maand.
Niet inbegrepen, $250 per uur: eigen instellingen buiten de vaste configuratie, hulp bij
TradingView-, PMT- of broker-problemen die niet aan de server liggen, analyse van je eigen
resultaten, firma-keuze, migraties, alles wat één gebruiker apart vraagt.

### 3.3 Vragen-credits
**2 credits per maand**, één vraag = één credit, een antwoord van maximaal 15 minuten werk, niet
overdraagbaar, vervallen aan het eind van de maand. Op nul: losse credits à **$50** per stuk, of
$250 per uur voor alles wat groter is dan één vraag.

*Waarom 2 en $50:* een vraag van 15 minuten kost tegen het uurtarief $62,50. Twee credits zijn
dus $125 aan tijd op een abonnement van $250 — de helft, meer wordt ongezond. Een losse credit
à $50 ligt net onder het uurtarief zodat kopen aantrekkelijker is dan zeuren, maar niet zo laag
dat vragen stellen goedkoper wordt dan zelf lezen.

### 3.4 Je plicht: statements uploaden
De server weet wat hij verstuurd heeft en wat PMT antwoordde. Hij weet **niet** wat er echt
gevuld is, tegen welke prijs, en wat je saldo is. Dat weet alleen je broker. Je uploadt
daarom je statements/fills in de app; zonder upload toont de app alleen "verstuurd" en
"bevestigd", en dat zegt hij er dan bij. De bot herinnert je na **10 werkdagen** zonder upload.

### 3.5 Wat de server wél en níét doet bij een storing
Stop-loss en take-profit worden **bij de entry als order bij je broker gezet**. Valt de server
uit met een open positie, dan staan die orders er nog. Wat dan wegvalt: het verschuiven van de
stop (trailing/breakeven) en het sluiten op de dagcap. Je blijft zelf verantwoordelijk om je
positie te volgen.

## 4. Concept voorwaarden (laten toetsen)

1. **Wat je krijgt.** Toegang tot een script op TradingView, een persoonlijke webhook-URL op
   een server van Ferry die berichten van dat script doorstuurt naar jouw PickMyTrade-account,
   een privékanaal op Discord en een inlog op `app.mex-traders.com`.
2. **Eigen account, eigen risico.** Je handelt op je eigen account bij je eigen firma of
   broker. Alle winst en alle verlies zijn van jou. Dit is **geen beleggingsadvies** en geen
   vermogensbeheer; Ferry neemt geen handelsbeslissingen voor jou.
3. **Firma-regels.** Jij controleert of jouw firma of broker toestaat dat signalen via een
   server van een derde doorgestuurd worden, en jij draagt de gevolgen als dat niet zo is.
4. **Geen garantie.** Geen garantie op uptime, snelheid, uitvoering of resultaat. Resultaten
   uit het verleden zijn geen voorspelling; **de strategie is niet out-of-sample bewezen** en
   dat wordt ook nergens beweerd.
5. **Storing.** Zie §3.5. Ferry is niet aansprakelijk voor gemiste exits, gemiste
   stop-verschuivingen of gemiste entries door storing, vertraging of fouten van TradingView,
   PMT, de broker, Discord of de server, voor zover de wet dat toelaat.
6. **Je token.** Je PMT-token wordt opgeslagen in een kluis op de server en alleen gebruikt om
   jouw orders door te sturen. Het wordt in geen scherm getoond. De server zelf heeft het
   nodig en wie de server beheert kan er technisch bij; het wordt niet gelezen, gedeeld of
   voor iets anders gebruikt.
7. **Betaling en einde.** §3.1. Opzegtermijn **30 werkdagen**. Bij einde worden je URL, token en kanaal binnen **30 werkdagen**
   verwijderd; geüploade statements worden gewist tenzij je ze zelf eerder downloadt.
8. **Script.** Toegang is persoonlijk; delen, kopiëren of doorverkopen van het script of
   de URL beëindigt het abonnement zonder restitutie.
9. **Wijzigingen.** Voorwaarden en prijzen kunnen wijzigen met **30 werkdagen** aankondiging
   in je kanaal; doorgaan na die termijn is instemmen.
10. **Recht.** `[JURIST: Curaçao of Nederland — volgt uit waar de onderneming en de server staan; zie docs/jurist-briefing-derden.md vraag 1]`.

## 5. Concept privacyverklaring (laten toetsen)

- **Wat we verwerken:** je Discord-ID en -naam, je e-mailadres voor de app-inlog, je
  PMT-token (versleuteld in de kluis), je broker-account-ID's, de signalen die voor jou
  verstuurd zijn en de antwoorden van PMT, en de statements die je uploadt.
- **Waarom:** om jouw signalen door te sturen, jouw meldingen in jouw kanaal te zetten, jouw
  cijfers in de app te tonen en het abonnement te factureren.
- **Waar:** op een server **via Curaçao** `[JURIST: welke wet geldt op de verwerking; AVG geldt hoe dan ook voor gebruikers in de EU]`; Discord en TradingView verwerken hun
  eigen deel onder hun eigen voorwaarden.
- **Hoe lang:** zolang je abonnement loopt plus **30 werkdagen**; factuurgegevens zo lang
  de wet eist.
- **Wie:** alleen Ferry als beheerder. Geen verkoop of delen met derden, behalve de
  leveranciers die nodig zijn om de dienst te leveren.
- **Jouw rechten:** inzage, correctie, verwijdering, overdracht; één bericht in je kanaal
  of aan **ferry.hendriks@outlook.com**.

## 6. Eerste gebruikers en hun persoonlijke link (Ferry 10-12)

De persoonlijke link is een **Discord-uitnodiging voor één gebruik**. De bot ziet welke
uitnodiging gebruikt is, weet daarmee wie er binnenkomt, maakt direct zijn privékanaal en
start het stappenplan. Zo hoeft niemand een code in te vullen en kan een link niet
doorgegeven worden.

| Gebruiker | Kanaal | Uitnodiging (Ferry maakt, 1 gebruik, verloopt nooit) | Status |
|---|---|---|---|
| Nick | `#mex-nick` | `[link]` | invited |
| Lars | `#mex-lars` | `[link]` | invited |
| Ignas | `#mex-ignas` | `[link]` | invited |
| Francois | `#mex-francois` | `[link]` | invited |
| Gary | `#mex-gary` | `[link]` | invited |

**Hoe Ferry de vijf links maakt (in Discord, één keer per persoon):**
1. Rechtsklik op een kanaal in de MEX-server → **Mensen uitnodigen** → **Uitnodigingslink bewerken**.
2. *Verloopt na*: **Nooit** · *Maximaal aantal keer gebruiken*: **1** · *Tijdelijk lidmaatschap*: uit → **Nieuwe link genereren**.
3. Kopieer de link en noteer hem naast de naam in het **users**-overzicht van de config-store
   (Middleware App zet daar het veld `invite_code`), niet in dit document.
4. Herhaal voor de volgende naam.

**Wanneer versturen:** de links kunnen nu al gemaakt worden. **Versturen pas als Middleware App
meldt dat de bot live is**, anders komt iemand binnen zonder kanaal en zonder stappenplan.
Wie eerder binnenkomt, krijgt zijn kanaal alsnog zodra de bot start (de bot loopt de
leden na op `invite_code`).

**Statussen:** `invited` → `onboarding` (kanaal aangemaakt) → `test_ok` (testsignaal gelukt) →
`active` (betaald) → `unpaid` / `offboarded`.
