#!/usr/bin/env python3
"""Bouwt de PMT-direct share-versies uit de basis-scripts. Herhaalbaar; draai vanuit de repo-root.

Vier afwijkingen t.o.v. de basis, en niets anders:
  1. routePMT default aan.
  2. f_orderMsg geeft altijd "" -> geen CSV-tekst als alert_message op strategy.exit. Daardoor
     kan een alert die per ongeluk op "Order fills" staat nooit tekst (415) EN nooit een dubbele
     order sturen; hij stuurt dan een lege body die PMT negeert.
  3. f_pmtJSON volgt het door PMT gedocumenteerde formaat: quantity als getal, plus de velden
     strategy_name, gtd_in_second, stp_limit_stp_price en same_direction_ignore.
  4. currentVersion krijgt het achtervoegsel "-pmt" zodat in de titel zichtbaar is welke versie draait.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = ROOT / "pine/deploy/share"
BASES = {
    "pine/MEX_EL_TESORO_MGC_CON_EOD_v1_0_0.pine": "EL_TESORO_MGC_PMT-direct.pine",
    "pine/MEX_EL_TORO_NQ_HF_INTRA_v1_0_0.pine":   "EL_TORO_NQ_PMT-direct.pine",
}

def patch(src: str) -> str:
    n = 0
    def rep(old, new, count=1):
        nonlocal src, n
        assert src.count(old) == count, (old[:60], src.count(old))
        src = src.replace(old, new); n += 1
    rep('routePMT           = input.bool(false, "→ PMT Tradovate"',
        'routePMT           = input.bool(true, "→ PMT Tradovate"')
    # f_orderMsg -> altijd leeg (regel direct onder de functiekop)
    m = re.search(r'^f_orderMsg\(.*\) =>\n    not alertMsgAuto \? "" : .*$', src, re.M)
    assert m, "f_orderMsg-body niet gevonden"
    head = m.group(0).split("\n")[0]
    src = src[:m.start()] + head + '\n    ""  // share/PMT-direct: nooit tekst als alert_message (415 + dubbele-orderrisico bij "Order fills")' + src[m.end():]
    n += 1
    # f_pmtJSON -> PMT-formaat
    rep('"{" + "\\"symbol\\":\\"" + syminfo.ticker',
        '"{" + "\\"strategy_name\\":\\"" + SCRIPT_NAME + "\\",\\"symbol\\":\\"" + syminfo.ticker')
    rep('\\"quantity\\":\\"" + str.tostring(_qty) + "\\",',
        '\\"quantity\\":" + str.tostring(_qty) + ",')
    rep('\\"price\\":\\"" + str.tostring(_price) + "\\",',
        '\\"price\\":\\"" + str.tostring(_price) + "\\",\\"gtd_in_second\\":0,\\"stp_limit_stp_price\\":0,')
    rep('\\"pyramid\\":false,', '\\"pyramid\\":false,\\"same_direction_ignore\\":false,')
    rep('var string currentVersion = "v3.13.9"', 'var string currentVersion = "v3.13.9-pmt"')
    assert n == 7, n
    return src

for base, out in BASES.items():
    text = (ROOT / base).read_text(encoding="utf-8")
    (OUT / out).write_text(patch(text), encoding="utf-8")
    print("built", out)
