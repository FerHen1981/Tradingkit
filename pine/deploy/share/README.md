# Share-versies — voor wie het script met een directe PMT-webhook draait

Gebouwd door `make_share.py` uit de basis-scripts (`pine/MEX_EL_*.pine`). Versie in de titel:
`v3.13.9-pmt`. **Herbouwen bij elke nieuwe basisversie:** `python3 pine/deploy/share/make_share.py`
vanuit de repo-root, daarna lint (`python3 pine/tools/pine_lint.py <bestand>`).

| Bestand | Basis |
|---|---|
| `EL_TESORO_MGC_PMT-direct.pine` | `MEX_EL_TESORO_MGC_CON_EOD_v1_0_0.pine` |
| `EL_TORO_NQ_PMT-direct.pine` | `MEX_EL_TORO_NQ_HF_INTRA_v1_0_0.pine` |

## Waarom de 415 kwam, en wat deze versie anders doet

PickMyTrade accepteert alleen JSON. TradingView verstuurt een webhook als JSON wanneer het
bericht geldige JSON is en anders als platte tekst; op tekst antwoordt PMT **415**. De basis-
scripts sturen bij een PMT-route op elke **exit-order een CSV-regel als `alert_message`** (voor
de journaalfunctie van de middleware). Staat de alert op *"Order fills and alert() function
calls"* — de standaardkeuze in het alertvenster — dan gaat die CSV als tekst naar PMT: 415 bij
elke exit, en een lege tekst bij elke entry. Dat is de "steeds"-fout.

Vier afwijkingen t.o.v. de basis, verder byte-gelijk:
1. `→ PMT Tradovate` standaard aan.
2. `alert_message` is altijd leeg. Een alert die toch op "Order fills" staat stuurt dan een lege
   body die PMT negeert — **nooit tekst, nooit een dubbele order.**
3. De PMT-JSON volgt het door PMT gedocumenteerde formaat: `quantity` als getal, plus
   `strategy_name`, `gtd_in_second`, `stp_limit_stp_price`, `same_direction_ignore`.
4. Versie-achtervoegsel `-pmt` in de titel.

## Instellingen voor de gebruiker (in TradingView)

1. **Oude alerts verwijderen.** TradingView bevriest het script op het moment van aanmaken; een
   bijgewerkt script repareert een bestaande alert niet. Verwijderen en opnieuw aanmaken.
2. **Alertconditie:** dit script → **"alert() function calls only"**. Niet "Order fills…".
3. **Message-veld:** ongemoeid laten.
4. **Webhook-URL:** de eigen PMT-webhook.
5. **Inputs → Executie:** `→ PMT Tradovate` aan (staat al); Discord, Journal, PineConnector uit;
   eigen `PMT Token` en `PMT/Tradovate Account ID` invullen.
6. **Vóór je een export deelt: wis de `Properties`-tab** — de export schrijft het token en het
   account-ID in platte tekst weg. De bestanden hier hebben lege velden en kunnen zo gedeeld.
