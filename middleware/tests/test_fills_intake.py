import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app.fills_intake import split_by_account, unique_path

HDR = "_id,_orderId,_contractId,_timestamp,_tradeDate,_action,_qty,_price,_active,_accountId,Fill ID,Order ID,Timestamp,Date,Account,B/S,Quantity,Price,_priceFormat,_priceFormatType,_tickSize,Contract,Product,Product Description,commission\n"
ROW = "{fid},{fid},4332744,2026-12-{d}T18:00:00.000Z,2026-12-{d},1,2,3757.5,true,1,{fid},{fid},12/{d}/2026 13:00:00,12/{d}/26,{acct}, Sell,2,3757.5,-1,0,0.1,MGCG7,MGC,E-Micro Gold,0.78\n"


def test_split_names_from_content_and_per_account():
    data = (HDR + ROW.format(fid=1, d="09", acct="1234567") + ROW.format(fid=2, d="18", acct="1234567")
            + ROW.format(fid=3, d="09", acct="MFFUEVBLDRTEST")).encode()
    out = dict(split_by_account(data, "Fills_92.csv"))
    assert set(out) == {"20261218_1234567_Fills.csv", "20261209_MFFUEVBLDRTEST_Fills.csv"}
    assert out["20261218_1234567_Fills.csv"].decode().count("\n") == 3       # header + 2 rijen
    assert out["20261209_MFFUEVBLDRTEST_Fills.csv"].decode().startswith(HDR.strip())


def test_split_keeps_original_without_account_column():
    data = b"symbol,qty,pnl\nMGCG7,2,-200\n"
    assert split_by_account(data, "Performance_13.csv") == [("Performance_13.csv", data)]


def test_unique_path_never_overwrites():
    existing = {"/x/20261218_1_Fills.csv", "/x/20261218_1_Fills-2.csv"}
    assert unique_path("/x", "20261218_1_Fills.csv", existing.__contains__) == "/x/20261218_1_Fills-3.csv"
    assert unique_path("/x", "20261219_1_Fills.csv", existing.__contains__) == "/x/20261219_1_Fills.csv"
