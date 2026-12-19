#!/usr/bin/env bash
# Terugweg voor mex-receiver-deploy.sh: zet de drop-in terug op de vorige build-map en herstart.
set -euo pipefail
BUILDS=/root/mex-receiver-build
DROPIN=/etc/systemd/system/mex-receiver.service.d/10-build.conf
PREV=$(cat "$BUILDS/PREVIOUS" 2>/dev/null || true)
if [ -z "$PREV" ] || [ ! -f "$PREV/Mex.Journal.Receiver.dll" ]; then
  echo "geen vorige build bekend — drop-in verwijderen = terug naar de unit-default (/root/mex-middleware-b)"
  rm -f "$DROPIN"
else
  cat > "$DROPIN" <<UNIT
[Service]
WorkingDirectory=$PREV
ExecStart=
ExecStart=/usr/bin/dotnet $PREV/Mex.Journal.Receiver.dll --urls http://localhost:5000
UNIT
fi
systemctl daemon-reload && systemctl restart mex-receiver
python3 -c "import time; time.sleep(2)"; curl -s -m 5 http://127.0.0.1:5000/health; echo
