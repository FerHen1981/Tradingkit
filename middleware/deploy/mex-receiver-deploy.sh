#!/usr/bin/env bash
# Deploy van de .NET-receiver uit de Tradingkit-checkout (sinds 19-12, D-128 gesloten).
# Bouwt in een NIEUWE map per deploy, wijst de systemd-drop-in daarheen en herstart.
# Terugweg: zet DROPIN terug op de vorige map (staat in /root/mex-receiver-build/PREVIOUS).
#
# Gebruik (op de VPS, als root):   bash middleware/deploy/mex-receiver-deploy.sh
# Omgeving:  CHECKOUT (default /root/mex-journal) · BRANCH (default claude/middleware-setup-guide-afhvtk)
set -euo pipefail
CHECKOUT="${CHECKOUT:-/root/mex-journal}"
BRANCH="${BRANCH:-claude/middleware-setup-guide-afhvtk}"
BUILDS=/root/mex-receiver-build
APPSETTINGS_SRC="${APPSETTINGS_SRC:-/root/mex-middleware-b/src/Mex.Journal.Receiver/appsettings.json}"
DROPIN=/etc/systemd/system/mex-receiver.service.d/10-build.conf
STAMP=$(date +%Y%m%d-%H%M)
OUT="$BUILDS/$STAMP"

cd "$CHECKOUT"
git pull -q origin "$BRANCH"
echo "bron: $(git log --oneline -1)"
cd middleware/dotnet-receiver
dotnet publish src/Mex.Journal.Receiver -c Release -o "$OUT" 2>&1 | grep -E ' error |-> /root' || true
[ -f "$OUT/Mex.Journal.Receiver.dll" ] || { echo "build mislukt: geen dll in $OUT"; exit 1; }
[ -f "$APPSETTINGS_SRC" ] && cp "$APPSETTINGS_SRC" "$OUT/"

# vorige map onthouden voor de terugweg
if [ -f "$DROPIN" ]; then
  grep -oE '/root/mex-receiver-build/[^/ ]+' "$DROPIN" | head -1 > "$BUILDS/PREVIOUS" || true
fi
mkdir -p "$(dirname "$DROPIN")"
cat > "$DROPIN" <<UNIT
[Service]
WorkingDirectory=$OUT
ExecStart=
ExecStart=/usr/bin/dotnet $OUT/Mex.Journal.Receiver.dll --urls http://localhost:5000
UNIT
systemctl daemon-reload
systemctl restart mex-receiver
python3 -c "import time; time.sleep(2)"
H=$(curl -s -m 5 http://127.0.0.1:5000/health || true)
echo "health: $H"
case "$H" in *'"status":"alive"'*) echo "OK — draait uit $OUT" ;;
  *) echo "GEEN health — terugweg: bash $0 --rollback"; exit 2 ;;
esac
