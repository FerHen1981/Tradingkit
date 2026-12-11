# Inrichting Discord-bot en Stripe — de stappen die alleen Ferry kan doen

> D-204 / D-206 · SM 10-12. Alles wat géén eigen inlog van Ferry vraagt doet Middleware App.
> Geheimen gaan in de kluis via `PUT /api/secrets/{naam}` op de receiver, nooit via chat of repo.
> Vaste namen (Middleware App gebruikt dezelfde): `discord_bot_token` · `stripe_secret_key` ·
> `stripe_webhook_secret`.

## A. Discord-bot — vijf handelingen

1. Ga naar **discord.com/developers/applications**, log in met het account dat eigenaar is van de
   MEX-server, klik **New Application**, naam `MEX Bot`.
2. Tab **Bot** → **Reset Token** → kopieer het token (het wordt maar één keer getoond). Zet op
   dezelfde tab **Server Members Intent** en **Message Content Intent** aan (de bot moet de
   antwoorden in het stappenplan kunnen lezen).
3. Tab **General Information** → kopieer het **Application ID**. Plak het in deze link en open hem:
   `https://discord.com/oauth2/authorize?client_id=<APPLICATION_ID>&scope=bot&permissions=805424176`
   Kies de MEX-server en bevestig. (805424176 = View Channels · Manage Server · Manage Channels · Manage Roles ·
   Manage Webhooks · Send Messages · Embed Links · Attach Files · Read Message History.
   Manage Server is nodig om te zien welke uitnodiging een nieuw lid gebruikte. Manage
   Roles is nodig om een kanaal voor één gebruiker af te schermen.)
4. Zet het bot-token in de kluis, vanaf een shell **op de VPS** zodat het nergens in een chat staat:
   ```bash
   read -rs TOK && curl -sS -X PUT "https://<receiver-host>/api/secrets/discord_bot_token" \
     -H "Authorization: Bearer $MEX_CONFIG_API_TOKEN" -H "Content-Type: application/json" \
     --data-binary "{\"value\":\"$TOK\"}"; unset TOK
   ```
   (`read -rs` leest het token zonder echo; plak, Enter.) Antwoord `{"name":"discord_bot_token",…}` = gelukt.
5. Meld in dit gesprek: "bot staat erin". Middleware App start de bot; de eerste test is dat hij
   in jouw server een kanaal `#test-onboarding` aanmaakt dat alleen jij ziet, en het weer opruimt.

## B. Stripe — eerst één besluit, dan vier handelingen

⛔ **Stripe accepteert geen onderneming die op Curaçao gevestigd is** (Stripe noemt Curaçao
expliciet als niet-ondersteund). Twee wegen:

| Weg | Wat het vraagt | Gevolg |
|---|---|---|
| **B1 · Stripe op Nederland** | een Stripe-account op jouw naam of een NL-entiteit (Ferry zei: *"kan ook privé"*) | simpelste; btw en facturatie lopen dan via NL, niet via Curaçao |
| **B2 · andere provider die Curaçao wél bedient** | onderzoek SM (Paddle/Lemon Squeezy als merchant-of-record, PayPal Business) | koppeling in de middleware wordt anders dan Stripe; één à twee dagen extra |

**Besluit Ferry: B1 of B2.** Hieronder de stappen voor B1.

1. **dashboard.stripe.com** → account aanmaken (land Nederland) → bedrijfsgegevens en
   uitbetaalrekening invullen, identiteit verifiëren.
2. **Productcatalogus → + Product**: naam `MEX abonnement`, prijs **$250**, **maandelijks
   terugkerend**, valuta USD. Optioneel tweede product `MEX vraag-credit`, $50, eenmalig.
3. **Developers → API keys**: kopieer de **Secret key** (`sk_live_…`). Zet hem in de kluis zoals
   in A4, naam `stripe_secret_key`.
4. **Developers → Webhooks → + Endpoint**: URL `https://<receiver-host>/stripe/webhook` (bouwt
   Middleware App; wacht met deze stap tot zij melden dat hij live staat), events
   `invoice.paid`, `invoice.payment_failed`, `customer.subscription.deleted`. Kopieer de
   **Signing secret** (`whsec_…`) → kluis, naam `stripe_webhook_secret`.

Daarna: betaald = gebruiker `active`, mislukt of opgezegd = `unpaid` → URL dicht, kanaal archief
(D-203/D-206). De betaallink die de bot in stap 6 van de onboarding stuurt is de Stripe
**Payment Link** van het product; die maakt Middleware App aan via de API zodra sleutel 3 in de
kluis staat.
