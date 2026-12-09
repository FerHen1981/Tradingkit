# Share-versies — voor wie het script met een directe PMT-webhook draait

Deze map bevat kopieën van de basis-scripts (`pine/MEX_EL_*.pine`) met één afwijking:
**`→ PMT Tradovate` staat standaard AAN.** Verder zijn ze byte-voor-byte gelijk aan de basis
op dezelfde versie (zie `CHANGELOG.md` in `pine/`).

Bedoeld voor mensen die het script delen en de TradingView-alert **rechtstreeks** op de
PickMyTrade-webhook zetten, zonder onze middleware ertussen. PMT accepteert alleen JSON; elke
tekst-alert die TradingView meestuurt geeft daar een **415**. Vanaf **v3.13.9** verstuurt het
script geen tekst-alerts meer zodra een order-route aan staat, dus de 415 verdwijnt — mits de
instellingen hieronder kloppen.

| Bestand | Basis | Afwijking |
|---|---|---|
| `EL_TESORO_MGC_v3.13.9_PMT-direct.pine` | `MEX_EL_TESORO_MGC_CON_EOD_v1_0_0.pine` v3.13.9 | `routePMT` default `true` |

## Instellingen voor de gebruiker (in TradingView)

1. **Inputs → Executie:** `→ PMT Tradovate` aan (staat al), `→ Discord`, `→ Journal (CSV)` en
   `→ Middleware` **uit**. Vul `PMT Token` en `PMT/Tradovate Account ID` met eigen waarden.
2. **Alert aanmaken:** conditie = dit script → **"Any alert() function call"**. Niet
   "Order fills" of een strategie-event kiezen.
3. **Message-veld:** **niet aanpassen**, laat de standaardtekst staan. Het script bouwt de
   JSON zelf.
4. **Webhook-URL:** de PMT-webhook van de gebruiker zelf.
5. Alleen de **actuele versie** delen. Oudere versies (≤ v3.13.8) sturen een ARMED-tekst-alert
   bij de sessiestart en geven bij PMT altijd een 415.

## Voordat je een export of dit bestand deelt

⚠️ Een TradingView-strategie-export schrijft **elke** input-waarde in platte tekst weg, ook het
PMT-token en het account-ID. **Wis de `Properties`-tab vóór je een export deelt of uploadt.**
De bestanden in deze map hebben lege `PMT Token`- en `Account ID`-velden en kunnen zo gedeeld.

## Herbouwen na een nieuwe versie

```bash
cd pine
sed -e 's/^routePMT           = input.bool(false, "→ PMT Tradovate"/routePMT           = input.bool(true, "→ PMT Tradovate"/' \
    MEX_EL_TESORO_MGC_CON_EOD_v1_0_0.pine > deploy/share/EL_TESORO_MGC_v3.13.9_PMT-direct.pine
python3 tools/pine_lint.py deploy/share/EL_TESORO_MGC_v3.13.9_PMT-direct.pine
```

Controle: `diff` op de `input.`-regels tussen basis en share-versie mag precies één regel
verschillen (`routePMT`). Hernoem het bestand naar de nieuwe versie.
