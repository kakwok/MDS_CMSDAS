#!/bin/bash
# Electron-mixing HNL grid for the Ep08 recast: one sample per mass covers every |V_eN|^2 (sigma ~ |V|^2,
# c*tau ~ 1/|V|^2, same kinematics), so the grid is in mass only. Points run one after the other.
#
# usage: run_grid.sh <output base dir> [n LHE events per point, default 50000]
# Each point goes to <base>/e_mN<m>/ (gen_hnl_delphes.sh, KEEP_MG=0). If the instructor recast script is present
# (solutions/reinterpretation/recast_point.py), it runs on each point and writes yields_cutflow.txt / yields_vs_V2.csv.
# All logs and outputs go to <output base dir>: e_mN<m>/ per point, plus e_mN<m>.gen.log and e_mN<m>.recast.txt.
set -uo pipefail

# python3 with uproot for the recast. Source the LCG view FIRST: its setup scripts set their own shell variables
# (e.g. BASE, gcc_home) and read unset ones (e.g. COMPILER), so -u is suspended and our variables are defined after it.
set +u; source /cvmfs/sft.cern.ch/lcg/views/LCG_110/x86_64-el9-gcc13-opt/setup.sh; set -u

GRID_OUT=$(mkdir -p "$1" && cd "$1" && pwd) || { echo "cannot create output dir $1"; exit 1; }
case $GRID_OUT in /cvmfs/*) echo "output dir $GRID_OUT is on read-only /cvmfs"; exit 1;; esac
[ -w "$GRID_OUT" ] || { echo "output dir $GRID_OUT is not writable"; exit 1; }
GRID_NEV=${2:-50000}
GRID_SCRIPTS=$(cd "$(dirname "$0")" && pwd)
RECAST="$GRID_SCRIPTS/../../solutions/reinterpretation/recast_point.py"
DIAG="$GRID_SCRIPTS/../../solutions/reinterpretation/diag_hnl_met.py"
echo "output and logs in $GRID_OUT; $GRID_NEV LHE events per point"

# mass [GeV] and generation |V_eN|^2 (gives a physical c*tau of ~0.3 m at every mass; MadWidth sets the width).
# 2.25 GeV resolves the tip of the excluded region (between 2.0 and 2.5 GeV). Override to run a subset, e.g. GRID="2.25:3.5e-5".
GRID=${GRID:-"1.0:2e-3 1.5:2e-4 2.0:6e-5 2.25:3.5e-5 2.5:2e-5 3.0:7e-6 3.5:3e-6 4.0:2e-6"}

for p in $GRID; do
  M=${p%%:*}; V2=${p##*:}; OUT="$GRID_OUT/e_mN${M}"
  echo "=== e mixing, mN = $M GeV, |V|^2 = $V2 -> $OUT  ($(date))"
  KEEP_MG=0 bash "$GRID_SCRIPTS/gen_hnl_delphes.sh" e "$M" "$V2" "$GRID_NEV" "$OUT" > "$GRID_OUT/e_mN${M}.gen.log" 2>&1
  rc=$?
  echo "generation exit $rc"; grep -m1 "^ *9900012 " "$OUT/delphes.log" 2>/dev/null
  [ $rc -ne 0 ] && continue
  [ -f "$DIAG" ] && python3 "$DIAG" "$OUT/delphes.root" 2>/dev/null | tail -2   # visible decays: MET/pT(N) ~ 1
  if [ -f "$RECAST" ]; then
    python3 "$RECAST" "$OUT" "$M" "$V2" > "$GRID_OUT/e_mN${M}.recast.txt" 2>&1
    echo "recast exit $?"; grep "excluded\|sanity" "$GRID_OUT/e_mN${M}.recast.txt"
  fi
done
echo "=== grid done ($(date))"
