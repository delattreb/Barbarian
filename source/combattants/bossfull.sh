#!/bin/bash
# bossfull.sh: every move of Le Colosse not computed for the two trials, resumable, saved in the project files
cd "$(dirname "$0")"; PY=${PY:-python3}; D=B3; mkdir -p $D
run(){ for p in 0 1 2 3; do (sleep $((p*3)); PART=$p CUT=$2 SPP=6 $PY -W ignore rend3.py colosse $D $3 4 > $D.$1$p.log 2>&1) & done; wait; cp $D/meta.json $D.$1.json; }
run b body dec,gb,sb
run h head hd
run a "" gd,gw,gu,back,lo,ki,es,hb,cl,cr,crh,cro,pi,ph,pb,po,die,gf,sf,hh,hl
grep -l Error $D.*.log; ls $D/*.png | wc -l
