#!/usr/bin/env bash
# Run ./daily.sh automatically every day on this Mac (launchd). Asks before changing anything.
#   ./install_daily_mac.sh            install at 07:40 local time
#   ./install_daily_mac.sh 18:10      install at another time
#   ./install_daily_mac.sh --remove   uninstall
# The Mac must be on (awake or asleep, not shut down) at that time; if it was asleep, macOS runs the job when it wakes.
set -euo pipefail
cd "$(dirname "$0")"
DIR="$(pwd)"
LABEL="com.tjrvault.daily"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
OUT=$(.venv/bin/python -c 'import json,os; print(os.path.expanduser(json.load(open("config.json"))["output_dir"]))')

if [[ "${1:-}" == "--remove" ]]; then
  launchctl unload "$PLIST" 2>/dev/null || true; rm -f "$PLIST"; echo "Daily run removed."; exit 0
fi
TIME="${1:-07:40}"; H=$((10#${TIME%%:*})); M=$((10#${TIME##*:}))
read -r -p "Create $PLIST to run daily.sh every day at $(printf %02d:%02d $H $M)? [y/N] " reply
[[ "$reply" =~ ^[Yy]$ ]] || { echo "Nothing changed."; exit 0; }
mkdir -p "$HOME/Library/LaunchAgents" "$OUT/daily"
cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array>
    <string>/bin/bash</string><string>-lc</string>
    <string>cd "$DIR" &amp;&amp; ./daily.sh; osascript -e 'display notification "Today’s TJR Reels are ready for review" with title "TJR Vault"'; open "$OUT/daily"</string>
  </array>
  <key>StartCalendarInterval</key><dict><key>Hour</key><integer>$H</integer><key>Minute</key><integer>$M</integer></dict>
  <key>StandardOutPath</key><string>$OUT/daily/daily.log</string>
  <key>StandardErrorPath</key><string>$OUT/daily/daily.log</string>
</dict></plist>
PL
launchctl unload "$PLIST" 2>/dev/null || true
launchctl load "$PLIST"
echo "Installed. Every day at $(printf %02d:%02d $H $M) the Mac makes the day's Reels in $OUT/daily/<date>/ and notifies you."
echo "Nothing is ever posted for you. Remove with: ./install_daily_mac.sh --remove"
