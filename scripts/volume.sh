#!/usr/bin/env bash
# Emits JSON for Waybar's custom/volume module: icon + block-bar slider + %

raw=$(wpctl get-volume @DEFAULT_AUDIO_SINK@)
volume=$(awk '{printf "%d", $2 * 100}' <<< "$raw")
muted=false
[[ "$raw" == *MUTED* ]] && muted=true

bar_len=10
filled=$(( volume * bar_len / 100 ))
(( filled > bar_len )) && filled=$bar_len
(( filled < 0 )) && filled=0
empty=$(( bar_len - filled ))

bar=""
(( filled > 0 )) && bar+=$(printf '▮%.0s' $(seq 1 "$filled"))
(( empty > 0 )) && bar+=$(printf '▯%.0s' $(seq 1 "$empty"))

if $muted; then
    echo "{\"text\": \"󰝟 Muted\", \"class\": \"muted\", \"percentage\": $volume}"
else
    echo "{\"text\": \"󰋋 ${bar} ${volume}%\", \"class\": \"normal\", \"percentage\": $volume}"
fi
