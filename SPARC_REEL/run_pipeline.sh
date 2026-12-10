#!/usr/bin/env bash
# SPARC — Engineer the Future: the 20-stage pipeline.
# Every stage reads configuration/sparc.yaml (+ configuration/scenes.yaml); re-run any stage on its own.
#   ./run_pipeline.sh            all stages
#   ./run_pipeline.sh 10 17      stages 10..17
set -euo pipefail
cd "$(dirname "$0")"
PY=.venv/bin/python                                    # numpy, scipy, pillow, opencv, pyyaml, soundfile, fonttools
PY_VOICE=../Nexus-Commercial/.venv/bin/python          # faster-whisper (ASR check) for stage 06
MPT=repositories/MoneyPrinterTurbo
OM=repositories/OpenMontage
FROM=${1:-1}; TO=${2:-20}
run() { local n=$1; shift; if (( 10#$n >= FROM && 10#$n <= TO )); then echo; echo "== stage $n: $1"; shift; "$@"; fi; }

clone() {  # name url commit
  [ -d "repositories/$1/.git" ] || git clone --filter=blob:none "$2" "repositories/$1"
  git -C "repositories/$1" checkout -q "$3"
}

run 01 "repositories (pinned commits)" bash -c '
  set -e; mkdir -p repositories
  '"$(declare -f clone)"'
  clone OpenFilm          https://github.com/openfilm/OpenFilm                c856eb8
  clone OpenMontage       https://github.com/OpenMontageInc/OpenMontage       d56b9ab
  clone MoneyPrinterTurbo https://github.com/harry0703/MoneyPrinterTurbo      b70e72c
  [ -x repositories/MoneyPrinterTurbo/.venv/bin/python ] || (cd repositories/MoneyPrinterTurbo && uv sync)
  [ -x repositories/OpenMontage/.venv/bin/python ] || (cd repositories/OpenMontage && python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt)'
run 02 "stock footage search (OpenMontage source adapters)"  $OM/.venv/bin/python scripts/adapters/om_footage_search.py
run 03 "media / licensing manifest"                          $PY scripts/stage03_media_manifest.py
run 04 "logo variants (no recolour, no redraw)"              $PY scripts/stage04_logo.py
run 05 "storyboard"                                          $PY scripts/stage05_storyboard.py
run 06 "voice-over (MoneyPrinterTurbo voice service)"        $PY_VOICE scripts/stage06_voiceover.py
run 07 "timeline from the narration"                         $PY scripts/stage07_timeline.py
run 08 "style frames (stills at the sync marks)"             npx tsx scripts/render.ts stills 9 52 154 196 361 444 519 700 869 1104 1334 1430 1703 1855 1996 2142 --scale 0.5 --out cache/stills
run 09 "picture render (Remotion + three.js)"                npx tsx scripts/render.ts video cache/render/SPARC_picture.mp4 --crf 14
run 10 "original score"                                      $PY scripts/stage10_music.py
run 11 "sound design, mix, master -14 LUFS / -1 dBTP"        $PY scripts/stage11_sound.py
run 12 "subtitles (SRT, VTT, styled ASS)"                    $PY scripts/stage12_subtitles.py
run 13 "watermark plate"                                     $PY scripts/stage13_watermark.py
run 14 "assembly (OpenFilm film.html + render; burn subtitles)" $PY scripts/stage14_assemble.py
run 15 "cover + logo deliverables"                           $PY scripts/stage15_cover.py
run 16 "slideshow-risk score (OpenMontage)"                  $OM/.venv/bin/python scripts/adapters/om_slideshow_risk.py
run 17 "technical QC"                                        $PY scripts/stage17_qc.py
run 18 "OpenFilm frame check"                                bash -c 'cd project_files/openfilm && npx -y openfilm@latest film look ../../output/SPARC_PURPLE_FINAL.mp4 --full || true'
run 19 "contact sheets for visual review"                    bash -c 'mkdir -p cache/qc/frames && ffmpeg -hide_banner -loglevel error -y -i output/SPARC_PURPLE_FINAL.mp4 -vf "fps=1,scale=360:-1" -start_number 0 cache/qc/frames/t%03d.jpg && echo "frames in cache/qc/frames"'
run 20 "package (checksums)"                                 bash -c 'cd output && sha256sum * > ../reports/output_sha256.txt && ls -la'
