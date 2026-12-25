#!/bin/bash
# full.sh WHO: every frame of one opponent, resumable, then a copy in the project files
cd "$(dirname "$0")"; w=$1; mkdir -p F2/$w; PY=${PY:-python3}
A=idle,fwd,back,a1,a1r,a2,a2r,a3,cl,cr,crh,cro,hi,ki,es,hb,hit,pi,ph,pb,po,die,lo,jp,ro,rb,wi,wh,wo,gf,sf,sb,v1,v1h,v2,v2h,v3,v3h,sc,hh,hl
for p in 0 1 2 3; do (sleep $((p*3)); PART=$p SPP=8 $PY -W ignore rend3.py $w F2/$w $A 4 > F2/$w.$p.log 2>&1) & done; wait
for p in 0 1 2 3; do (sleep $((p*3)); PART=$p CUT=body SPP=8 $PY -W ignore rend3.py $w F2/$w dec,gb 4 > F2/$w.b$p.log 2>&1) & done; wait
for p in 0 1 2 3; do (sleep $((p*3)); PART=$p CUT=head SPP=8 $PY -W ignore rend3.py $w F2/$w hd 4 > F2/$w.h$p.log 2>&1) & done; wait
grep -l "Error" F2/$w.*.log; echo "$w $(ls F2/$w/*.png | wc -l)"
