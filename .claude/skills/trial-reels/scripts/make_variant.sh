#!/bin/bash
# make_variant.sh <video file or URL> <variant 1-10> ["<hook text>" or -] ["<new title line1|line2>"]
# Makes one lightly edited copy of a short vertical video, keeping the original voice track.
# Output: $OUT_DIR/<name>-v<N>.mp4 plus a frame sheet (-sheet.jpg) and, if whisper is installed, a transcript.
# Exits 2 (STOP) when the transcript has no speech, because that means the voice is missing.
set -euo pipefail
[ $# -ge 2 ] && [[ $2 =~ ^[0-9]+$ ]] && [ "$2" -ge 1 ] || { echo "usage: make_variant.sh <video file or URL> <variant 1-10> [\"<hook>\"|-] [\"<title line1|line2>\"]"; exit 1; }
IN=$1; N=$2; HOOK=${3:--}; TITLE=${4:-}
HERE="$(cd "$(dirname "$0")" && pwd)"; PY=${PYTHON:-python3}
OUT_DIR=${OUT_DIR:-./out}; mkdir -p "$OUT_DIR/src"

# 1) Source. For a URL, take ONE format that already has audio and video muxed together.
#    Never "video+audio": on TikTok the separate audio stream is the sound/song, without the voice.
if [ -f "$IN" ]; then SRC=$IN; else
  SRC=$(yt-dlp -q --no-warnings -f "b[acodec!=none][vcodec!=none]" -o "$OUT_DIR/src/%(id)s.%(ext)s" \
    --print after_move:filepath "$IN")
fi
[ -s "$SRC" ] || { echo "download failed"; exit 1; }
INFO=$(ffmpeg -hide_banner -i "$SRC" 2>&1 || true)  # ffmpeg exits 1 with no output file; we only want the stream list
[[ $INFO == *"Audio:"* ]] || { echo "no audio track in $SRC"; exit 1; }
NAME=$(basename "${SRC%.*}"); OUT="$OUT_DIR/$NAME-v$N"

# 2) Variant presets: each N differs (zoom/speed/colour). The crop is anchored at the top so a burned-in title stays.
ZOOMS=(1.06 1.08 1.10 1.07 1.09 1.05 1.11 1.08 1.06 1.10)
SPEED=(1.04 1.05 1.03 1.06 1.04 1.05 1.03 1.06 1.04 1.05)
SATS=(1.05 0.96 1.07 1.02 0.98 1.06 1.04 0.97 1.08 1.00)
HUES=(2 -3 4 -2 3 -4 1 -1 3 -3)
BRIS=(0.01 -0.01 0.015 0 0.01 -0.005 0.005 -0.01 0.012 0)
i=$(( (N-1) % 10 )); Z=${ZOOMS[$i]}; S=${SPEED[$i]}; SA=${SATS[$i]}; H=${HUES[$i]}; B=${BRIS[$i]}

# 2b) PUNCH=1 (opt-in): the zoom jumps between Z and Z+0.08 every 4s. A bigger change for a copy that got ~0 views.
#     Ignored when a title box is used, since the box must sit exactly over the old title.
if [ "${PUNCH:-0}" = 1 ] && [ -z "$TITLE" ]; then
  FRAME="zoompan=z='if(lt(mod(it,8),4),$Z,$Z+0.08)':x='(iw-iw/zoom)/2':y=0:d=1:s=1080x1920:fps=30"
else
  FRAME="scale=trunc(1080*$Z/2)*2:trunc(1920*$Z/2)*2,crop=1080:1920:(in_w-1080)/2:0"
fi

# 3) Overlays: a hook pill for the first 3s and/or a full-length title box covering the old title.
#    HOOK_Y (default 0.285 of the height), TITLE_Y (px, default 294), TITLE_END (sec, optional) move/hide them.
INPUTS=(-i "$SRC"); FC="[0:v]scale=1080:1920,setpts=PTS/$S,fps=30,$FRAME,eq=saturation=$SA:contrast=1.03:brightness=$B,hue=h=$H[v0]"; LAST=v0; k=1
if [ -n "$TITLE" ]; then
  STYLE=$([ $((N%2)) -eq 0 ] && echo dark || echo light)
  "$PY" "$HERE/make_title.py" "$TITLE" "$OUT-title.png" $STYLE; INPUTS+=(-i "$OUT-title.png")
  FC="$FC;[$LAST][$k:v]overlay=(W-w)/2:${TITLE_Y:-294}${TITLE_END:+:enable='lte(t,$TITLE_END)'}[v$k]"; LAST=v$k; k=$((k+1))
fi
if [ "$HOOK" != "-" ]; then
  "$PY" "$HERE/make_hook.py" "$HOOK" "$OUT-hook.png"; INPUTS+=(-i "$OUT-hook.png")
  FC="$FC;[$LAST][$k:v]overlay=(W-w)/2:H*${HOOK_Y:-0.285}:enable='between(t,0,3)'[v$k]"; LAST=v$k
fi
FC="$FC;[$LAST]format=yuv420p[vo];[0:a]atempo=$S,loudnorm=I=-14:TP=-1.5:LRA=11[ao]"

# 4) Render. No trim at the start: talking-head videos often speak from 0.0s.
ffmpeg -loglevel error -y "${INPUTS[@]}" -filter_complex "$FC" -map "[vo]" -map "[ao]" \
  -c:v libx264 -profile:v high -crf 19 -c:a aac -b:a 160k -ar 48000 -movflags +faststart "$OUT.mp4"

# 5) Verify: a frame sheet (one frame every 3s) to LOOK AT, loudness, and a voice check if whisper is available.
ffmpeg -loglevel error -y -i "$OUT.mp4" -vf "fps=1/3,scale=216:384,tile=8x3" -frames:v 1 "$OUT-sheet.jpg"
LUFS=$(ffmpeg -hide_banner -nostats -i "$OUT.mp4" -af ebur128 -f null - 2>&1 | awk '/ I:/{v=$2} END{print v}')
echo "$OUT.mp4 | variant $N zoom $Z speed $S | ${LUFS} LUFS"
if command -v whisper-cli >/dev/null && [ -s "${WHISPER_MODEL:-}" ]; then
  ffmpeg -loglevel error -y -i "$OUT.mp4" -ar 16000 -ac 1 "$OUT.wav"
  whisper-cli -m "$WHISPER_MODEL" -f "$OUT.wav" -np -nt 2>/dev/null > "$OUT-transcript.txt"; rm -f "$OUT.wav"
  WORDS=$(tr -cs 'A-Za-z' '\n' < "$OUT-transcript.txt" | { grep -v -i -E '^(music|playing|blank|audio)?$' || true; } | wc -l | tr -d ' ')
  echo "words=$WORDS: $(head -c 160 "$OUT-transcript.txt")"
  [ "$WORDS" -ge 15 ] || { echo "STOP: little or no speech detected. Listen to it before posting (a music-only download is the usual cause; a very short clip can also trip this)."; exit 2; }
else
  echo "(voice check skipped: set WHISPER_MODEL to a whisper.cpp model to enable it)"
fi
