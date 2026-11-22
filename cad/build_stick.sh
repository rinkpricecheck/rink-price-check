#!/usr/bin/env bash
# Rebuild the hockey-stick bracket, split into front/back halves with alignment keys:
# STLs and the two-plate Bambu project (plate 1: front half + wall flange + keys, plate 2: back half).
set -e
cd "$(dirname "$0")"
D=stl/stick_bracket
mkdir -p $D 3mf/bambu
rm -f $D/*.stl
{
  for h in front back; do for c in black yellow; do echo "$D/${h}_stick_$c.stl $h stick $c"; done; done
  echo "$D/front_flange_black.stl full flange_print black"
  echo "$D/front_keys_black.stl full keys black"
} | xargs -P "$(nproc)" -L 1 sh -c \
  'openscad -D "half=\"$1\"" -D "piece=\"$2\"" -D "part=\"$3\"" -o "$0" stick_bracket.scad >/dev/null 2>&1 || echo "  (nothing for $0)"'
BED=330 python3 make_plates.py 3mf/bambu/stick_bracket_split_2plates.3mf "Golden Wolves - 14U stick bracket" black,yellow $D
