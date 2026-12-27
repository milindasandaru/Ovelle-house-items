#!/bin/bash
# Renders every picture that is still missing. Safe to stop and start again.
cd "$(dirname "$0")"
PY=.venv/Scripts/python.exe
missing() { for i in 0 1 2 3 4 5 6; do [ -f out-room/$1-$i.png ] || printf "%s," $i; done | sed 's/,$//'; }
W=$(missing wide); [ -n "$W" ] && $PY room.py --shape wide --w 1920 --samples 64 --stages "$W"
$PY products.py --w 1000 --samples 80 --skip
T=$(missing tall); [ -n "$T" ] && $PY room.py --shape tall --w 864 --samples 64 --stages "$T"
exit 0
