# Briefing voor de jurist — MEX voor derden (concept SM 10-12)

> Bedoeld om één gesprek van een uur efficiënt te maken. Feiten eerst, dan de vragen.
> Ferry regelt het gesprek; dit document gaat mee.

## De feiten

- Ferry draait een geautomatiseerde futures-strategie (TradingView-script) op eigen
  prop-firm-accounts (sim-geld bij firma's als Apex, FundedNext, Topstep) en wil later ook op
  eigen live brokeraccounts.
- Hij wil hetzelfde script tegen betaling ($250/maand via Stripe) beschikbaar maken aan anderen.
  Die anderen handelen op **hun eigen** prop-firm- of brokeraccount, met hun eigen
  TradingView- en PickMyTrade-abonnement.
- De technische route: het script van de gebruiker stuurt een bericht naar een server van Ferry;
  die server stuurt het door naar PickMyTrade, die de order plaatst op het account van de
  gebruiker. Ferry's server bewaart daarvoor het PickMyTrade-token van de gebruiker en past
  per gebruiker een daglimiet toe (maximaal aantal orders per dag, halt).
- Ferry neemt geen handelsbeslissingen per gebruiker; de strategie is voor iedereen dezelfde en
  staat vast. Ferry beheert geen geld en heeft geen toegang tot de brokeraccounts.
- Daarnaast: een privékanaal op Discord per gebruiker met meldingen, en een inlog op een webapp
  met de eigen cijfers. De gebruiker uploadt zelf zijn statements.
- Structuur: de activiteit loopt **via Curaçao** (Ferry); gebruikers zitten naar verwachting
  vooral in Nederland/EU.
- Extra hulp wordt per uur gefactureerd ($250).

## De vragen

1. **Welk recht en welke toezichthouder** zijn van toepassing als de onderneming via Curaçao
   loopt maar de gebruikers in de EU zitten? Kan één rechtskeuze in de voorwaarden dat regelen?
2. **Is het doorsturen van orders van derden naar hun eigen broker een vergunningplichtige
   beleggingsdienst** (NL: AFM/Wft, Curaçao: CBCS)? Maakt het verschil dat (a) het sim-geld bij
   een prop-firm is, (b) het een echt brokeraccount is, (c) Ferry de strategie niet per
   gebruiker aanpast, (d) de gebruiker het script zelf aanzet en zelf kan stoppen?
3. **Is het aanbieden van het signaal/script zelf beleggingsadvies** of een
   beleggingsaanbeveling? Welke disclaimer is nodig en welke is niet genoeg?
4. **Aansprakelijkheid.** Kan aansprakelijkheid voor gemiste exits, storingen en fouten in de
   keten (TradingView, PickMyTrade, broker, Discord, eigen server) rechtsgeldig worden uitgesloten
   tegenover consumenten? Waar ligt de grens?
5. **Het bewaren van het PickMyTrade-token van een ander.** Welke zorgplicht brengt dat mee en
   wat moet er in de voorwaarden staan over toegang door de beheerder?
6. **Privacy.** AVG voor EU-gebruikers plus Curaçaose privacywet: is één privacyverklaring
   genoeg, moet er een verwerkingsregister zijn, en is een verwerkersovereenkomst nodig met de
   hoster?
7. **Consumentenrecht.** Herroepingsrecht bij een digitale dienst, opzegtermijn van 30 werkdagen,
   automatische beëindiging bij mislukte betaling: houdbaar?
8. **Prop-firm-regels.** Ferry legt de verantwoordelijkheid voor de firma-regels bij de gebruiker.
   Is dat voldoende, of kan Ferry alsnog aangesproken worden als een firma het als
   accountbeheer door een derde ziet?
9. **Fiscaal.** Facturatie vanuit Curaçao aan EU-consumenten: btw/omzetbelasting, Stripe-afdracht.
10. **Resultaatclaims.** Welke uitingen over resultaat zijn toegestaan? Intern geldt al: nergens
    claimen dat de strategie out-of-sample bewezen is.

## Wat de jurist krijgt

`docs/onboarding-derden.md` (stappenplan, kosten, spelregels, concept voorwaarden en
privacyverklaring) en dit document.
