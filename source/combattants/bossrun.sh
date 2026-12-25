cd "$(dirname "$0")"; mkdir -p B1
for p in 0 1 2 3; do (sleep $((p*3)); PART=$p SPP=6 ${PY:-python3} -W ignore rend3.py colosse B1 idle,fwd,a1,hi,hit 4 > B1.$p.log 2>&1) & done; wait; grep -l Error B1.*.log; ls B1/*.png | wc -l
