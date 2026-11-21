#!/usr/bin/env bash
# Rebuild the hockey-stick bracket: STLs and the Bambu project (stick + wall flange on one plate).
set -e
cd "$(dirname "$0")"
D=stl/stick_bracket
mkdir -p $D 3mf/bambu
for c in black yellow; do openscad -D 'piece="stick"' -D "part=\"$c\"" -o $D/stick_$c.stl stick_bracket.scad >/dev/null 2>&1; done
openscad -D 'piece="flange"' -D 'part="black"' -o $D/flange_black.stl stick_bracket.scad >/dev/null 2>&1
python3 make_stick_3mf.py 3mf/bambu/stick_bracket.3mf "Golden Wolves - 14U stick bracket" $D
