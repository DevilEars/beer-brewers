#!/bin/bash
# render_all.sh <res> <samples> <suffix>
cd "$(dirname "$0")"; O=/workspace/brewlab/previews/v2; R=$1; S=$2; X=$3
run(){ blender -b -P rigscene.py -- "$@" > /tmp/blog_$(echo "$@" | md5sum | cut -c1-6).log 2>&1; echo "done $*"; }
run --plan enclosure --view iso --out $O/r_enclosure$X.png --res $R --samples $S --labels $O/r_enclosure$X.json
run --plan from-scratch --view iso --out $O/r_fs_iso$X.png --res $R --samples $S
run --plan from-scratch --view exploded --out $O/r_fs_exploded$X.png --res $R --samples $S --labels $O/r_fs_exploded$X.json
run --plan from-scratch --view section --out $O/r_fs_section$X.png --res $R --samples $S
run --plan lean --view iso --out $O/r_lean_iso$X.png --res $R --samples $S
run --plan comfortable --view iso --out $O/r_comf_iso$X.png --res $R --samples $S
