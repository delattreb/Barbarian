# drag.sh WHO: recompute the lifted body of one fighter in F2
cd "$(dirname "$0")"; w=$1; mkdir -p F2_old/$w; mv F2/$w/g[fb]_*.png F2_old/$w/
for p in 0 1 2 3; do (PART=$p SPP=8 ${PY:-python3} -W ignore rend3.py $w F2/$w gf 4 > F2/$w.g$p.log 2>&1; PART=$p CUT=body SPP=8 ${PY:-python3} -W ignore rend3.py $w F2/$w gb 4 > F2/$w.h$p.log 2>&1) & done; wait
grep -l Error F2/$w.[gh]*.log; ls F2/$w/g[fb]_*.png | wc -l
