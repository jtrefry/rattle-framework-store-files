#!/bin/sh
# SPDX-License-Identifier: MIT
#
# Kill a program that saves without end, again and again, and look at what is
# left. Give it the program //:crash, and how many times: 100 if you say
# nothing. The clean ends of a kill are in the system's memory still, so this
# does not try a power cut. src/pretend.rt does.
set -eu
crash=$1
times=${2:-100}
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
for turn in $(seq "$times"); do
  "$crash" write "$work/data" >"$work/said" &
  writer=$!
  # Up to 60 ms, so that it dies at another step each time.
  sleep "0.0$(awk -v s="$turn" 'BEGIN { srand(s * 7919); printf "%02d", 5 + rand() * 55 }' | cut -c1-2)"
  kill -9 "$writer"
  wait "$writer" 2>/dev/null || true
  # Nothing, if it died before its first save. A line cut short is a smaller
  # number, which only asks for less.
  last=$(grep -E '^[0-9]+$' "$work/said" | tail -n 1)
  found=$("$crash" look "$work/data")
  whole=${found% *}
  now=${found#* }
  if [ "$whole" != whole ] || [ "$now" -lt "${last:-0}" ]; then
    echo "after kill $turn: answered ${last:-0}, found $found"
    exit 1
  fi
done
echo "$times kills, $now saves, none lost or half done"
