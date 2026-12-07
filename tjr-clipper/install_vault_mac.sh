#!/usr/bin/env bash
# Keep TJR Vault running in the background on this Mac (launchd), without Claude Code open.
#   ./install_vault_mac.sh              install (asks first)
#   ./install_vault_mac.sh 07:40        production run at another local time
#   ./install_vault_mac.sh --with-hub   also run the multi-platform hub every 6 hours (opt-in)
#   ./install_vault_mac.sh --remove     uninstall all jobs
# Jobs:
#   com.tjrvault.tick       every 5 min: scheduled uploads, submission alerts, deadlines, analytics
#   com.tjrvault.produce    daily: finds new Kick streams and tops the clip queue up (replaces com.tjrvault.daily)
#   com.tjrvault.dashboard  at login: local dashboard on http://127.0.0.1:8765
#   com.tjrvault.hub        only with --with-hub, every 6 h: ./hub.sh run --limit 2 (other campaigns' sources)
# The Mac must be awake and online at posting times; jobs missed during sleep run when it wakes.
# Publishing still follows the mode in the dashboard (DRY_RUN until you change it).
set -euo pipefail
cd "$(dirname "$0")"
DIR="$(pwd)"
AG="$HOME/Library/LaunchAgents"
OUT=$(.venv/bin/python -c 'import json,os; print(os.path.expanduser(json.load(open("config.json"))["output_dir"]))')
LOGS="$OUT/logs"
labels=(com.tjrvault.tick com.tjrvault.produce com.tjrvault.dashboard com.tjrvault.hub)
WITH_HUB=0; ARGS=()
for a in "$@"; do if [[ "$a" == "--with-hub" ]]; then WITH_HUB=1; else ARGS+=("$a"); fi; done
set -- "${ARGS[@]+"${ARGS[@]}"}"

if [[ "${1:-}" == "--remove" ]]; then
  for l in "${labels[@]}"; do launchctl unload "$AG/$l.plist" 2>/dev/null || true; rm -f "$AG/$l.plist"; done
  echo "TJR Vault background jobs removed."; exit 0
fi
TIME="${1:-07:40}"; H=$((10#${TIME%%:*})); M=$((10#${TIME##*:}))
echo "This installs $((3 + WITH_HUB)) launchd jobs in $AG:"
echo "  - scheduler every 5 minutes, production daily at $(printf %02d:%02d $H $M), dashboard at login"
[[ $WITH_HUB == 1 ]] && echo "  - multi-platform hub every 6 hours (discover + clip up to 2 items into your review queue)"
[[ -f "$AG/com.tjrvault.daily.plist" ]] && echo "  - and removes the older daily-only job (production replaces it)"
read -r -p "Continue? [y/N] " reply
[[ "$reply" =~ ^[Yy]$ ]] || { echo "Nothing changed."; exit 0; }
mkdir -p "$AG" "$LOGS"
if [[ -f "$AG/com.tjrvault.daily.plist" ]]; then
  launchctl unload "$AG/com.tjrvault.daily.plist" 2>/dev/null || true; rm -f "$AG/com.tjrvault.daily.plist"
fi

plist() { # label, schedule xml, command, extra xml
cat > "$AG/$1.plist" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$1</string>
  <key>ProgramArguments</key><array><string>/bin/bash</string><string>-lc</string><string>cd "$DIR" &amp;&amp; $3</string></array>
  $2
  $4
  <key>StandardOutPath</key><string>$LOGS/$1.log</string>
  <key>StandardErrorPath</key><string>$LOGS/$1.log</string>
</dict></plist>
PL
launchctl unload "$AG/$1.plist" 2>/dev/null || true
launchctl load "$AG/$1.plist"
}
plist com.tjrvault.tick "<key>StartInterval</key><integer>300</integer>" "./vault.sh tick" "<key>RunAtLoad</key><true/>"
plist com.tjrvault.produce "<key>StartCalendarInterval</key><dict><key>Hour</key><integer>$H</integer><key>Minute</key><integer>$M</integer></dict>" \
  "./vault.sh produce" "<key>Nice</key><integer>10</integer>"
plist com.tjrvault.dashboard "" "./vault.sh dashboard" "<key>RunAtLoad</key><true/><key>KeepAlive</key><true/>"
if [[ $WITH_HUB == 1 ]]; then
  plist com.tjrvault.hub "<key>StartInterval</key><integer>21600</integer>" "./hub.sh run --limit 2" "<key>Nice</key><integer>10</integer>"
fi
sleep 1
echo
echo "Installed. Open the dashboard with the link in $LOGS/com.tjrvault.dashboard.log"
echo "(or run: ./vault.sh dashboard). Remove with: ./install_vault_mac.sh --remove"
