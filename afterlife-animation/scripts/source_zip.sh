#!/usr/bin/env bash
# Source archive: code, config, scripts, analysis notes, fonts and character sheets. No renders, no dependencies,
# no stills of the style reference (those stay in the repo as research only).
set -euo pipefail
cd "$(dirname "$0")/.."
out=deliverables/Afterlife_Source_Code.zip
rm -f "$out"
zip -q -r -X "$out" README.md package.json package-lock.json tsconfig.json .gitignore src scripts config assets/fonts storyboard/character_sheets analysis \
  -x 'analysis/reference_frames/*' 'analysis/reference_contact_sheet.png' '*/__pycache__/*'
unzip -l "$out" | tail -1
