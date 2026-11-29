#!/bin/bash
# usage: render.sh <projdir> <name> <outpng>
cd "$1" && timeout 25 kicad-cli sch erc --severity-all -o erc.rpt $2.kicad_sch | tail -1
timeout 25 kicad-cli sch export svg -o export $2.kicad_sch >/dev/null
timeout 25 kicad-cli sch export pdf -o export/$2.pdf $2.kicad_sch >/dev/null
timeout 25 rsvg-convert -w 3600 -b white export/$2.svg -o "$3"
