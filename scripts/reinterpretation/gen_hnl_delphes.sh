#!/bin/bash
# W -> l N (Majorana HNL, one mixing flavour l = e, mu or tau), MG5 -> Pythia8 -> Delphes with the CMS CSC-cluster card.
# Follows arXiv:2210.17446, sec. 3.1: W + 0,1,2 jets (MLM), generator cuts pT(N) >= 100 GeV, |eta(N)| < 3.
#
# usage: gen_hnl_delphes.sh <e|mu|tau> <mN [GeV]> <|V_lN|^2> <n LHE events> <output dir> [seed]
# Run in a plain terminal (not the notebook kernel). Uses the LCG_110 view (MG5 3.6.4, Pythia8, Delphes 3.5.1).
set -euo pipefail

FLAV=$1; MN=$2; V2=$3; NEV=$4; OUT=$(mkdir -p "$5" && cd "$5" && pwd); SEED=${6:-12345}
# NUMIXING block of SM_HeavyN_AllMassive_LO: 1 = VeN1, 4 = VmuN1, 7 = VtaN1; lepton multiparticle for W -> l N
case $FLAV in
  e)   IMIX=1; LEP="e+ e-" ;;
  mu)  IMIX=4; LEP="mu+ mu-" ;;
  tau) IMIX=7; LEP="ta+ ta-" ;;
  *) echo "flavour must be e, mu or tau"; exit 1 ;;
esac
HERE=$(cd "$(dirname "$0")" && pwd)
LCG=/cvmfs/sft.cern.ch/lcg/views/LCG_110/x86_64-el9-gcc13-opt
set +u; source $LCG/setup.sh; set -u
VMIX=$(python3 -c "import math; print(f'{math.sqrt($V2):.6e}')")
echo "$FLAV mixing: mN = $MN GeV, |V_lN|^2 = $V2 (V_lN1 = $VMIX), $NEV LHE events, output in $OUT"

# Optional MG_DIR: reuse the MadGraph output of an earlier run (same flavour, mass and mixing) and only redo Pythia + Delphes
if [ -n "${MG_DIR:-}" ]; then
  echo "reusing MadGraph events from $MG_DIR"
else
# MG converts a Python-2 UFO in place: work on a copy
rm -rf "$OUT/model" && mkdir -p "$OUT/model" && cp -r "$HERE/models/SM_HeavyN_AllMassive_LO" "$OUT/model/"

# --no_save: the MG installation on CVMFS is read-only, so options must not be written to its mg5_configuration.txt
cat > "$OUT/mg5.cmd" <<EOF
set auto_convert_model T --no_save
import model $OUT/model/SM_HeavyN_AllMassive_LO
define lep = $LEP
generate p p > lep n1 @0
add process p p > lep n1 j @1
add process p p > lep n1 j j @2
output $OUT/mg -nojpeg
launch $OUT/mg
shower=OFF
detector=OFF
analysis=OFF
madspin=OFF
done
set run_card nevents $NEV
set run_card iseed $SEED
set run_card ickkw 1
set run_card xqcut 20
set run_card use_syst False
set run_card pt_min_pdg {9900012: 100}
set run_card eta_max_pdg {9900012: 3}
set param_card mass 9900012 $MN
set param_card numixing 1 0.0
set param_card numixing 4 0.0
set param_card numixing 7 0.0
set param_card numixing 5 0.0
set param_card numixing 9 0.0
set param_card numixing $IMIX $VMIX
set param_card decay 9900012 auto
done
EOF
cd "$OUT"   # MG writes MG5_debug / py.py into the working directory
mg5_aMC "$OUT/mg5.cmd" 2>&1 | tee "$OUT/mg5.log"
MG_DIR=$OUT/mg
fi

gunzip -c "$MG_DIR"/Events/run_01/unweighted_events.lhe.gz > "$OUT/events.lhe"
BANNER="$MG_DIR/Events/run_01/run_01_tag_1_banner.txt"
WIDTH=$(awk '/^ *DECAY +9900012/ {print $3; exit}' "$BANNER")
CTAU_MM=$(python3 -c "print(f'{1.97326980e-13/float(\"$WIDTH\"):.6e}')")   # hbar*c = 1.97327e-13 GeV mm
echo "Gamma(N) = $WIDTH GeV -> c*tau = $CTAU_MM mm" | tee "$OUT/width.txt"
echo "Pythia decays the HNL with c*tau = $CTAU_MM mm (width and decay table from the MadGraph banner)" | tee -a "$OUT/width.txt"

cat > "$OUT/pythia.cmnd" <<EOF
Main:numberOfEvents = $NEV
Beams:frameType = 4
Beams:LHEF = $OUT/events.lhe
Random:setSeed = on
Random:seed = $SEED
! HNL decay as in the CMS samples (LLPSignalGeneration genFragment hnl_tau_mN_2_ctau_1000): width, c*tau and
! branching ratios from the MadGraph DECAY block in the LHE header (Pythia treats the HNL as a resonance).
! LesHouches:setLifetime = 2 is what displaces the decay: Pythia generates the decay time from tau0. The default (1)
! takes it from the LHE lifetime column, which MadGraph leaves at 0, so the HNL would decay at the primary vertex.
! limitTau0 / tau0Max only apply to ordinary particle decays (K0S, Lambda, ...), not to the resonance decay.
SLHA:minMassSM = 1000.
ParticleDecays:limitTau0 = on
ParticleDecays:tau0Max = 100000.0
! (the CMS fragment also has ParticleDecays:allowPhotonRadiation = on; that setting no longer exists in this Pythia)
LesHouches:setLifetime = 2
Check:epTolErr = 0.01
Beams:setProductionScalesFromLHEF = off
Main:timesAllowErrors = 10000
! MLM matching for the 0-2 jet samples
JetMatching:merge = on
JetMatching:setMad = off
JetMatching:scheme = 1
JetMatching:qCut = 30
JetMatching:nQmatch = 4
JetMatching:clFact = 1
JetMatching:nJetMax = 2
JetMatching:jetAlgorithm = 2
JetMatching:slowJetPower = 1
JetMatching:etaJetMax = 1000
JetMatching:coneRadius = 1.0
Next:numberCount = 1000
EOF

# CSC-cluster card: the LLP filters select PDG id 1500001; use the HNL instead
sed 's/add PdgCode {1500001}/add PdgCode {9900012}/' "$(dirname $(readlink -f $LCG/bin/DelphesPythia8))/../cards/delphes_card_CMS_CSCCluster.tcl" > "$OUT/delphes_card_CSC_HNL.tcl"
grep -c "PdgCode {9900012}" "$OUT/delphes_card_CSC_HNL.tcl"

rm -f "$OUT/delphes.root"
DelphesPythia8 "$OUT/delphes_card_CSC_HNL.tcl" "$OUT/pythia.cmnd" "$OUT/delphes.root" 2>&1 | tee "$OUT/delphes.log"
# check: the HNL line of the Pythia particle table (columns ... tau0 res dec ...): tau0 should be the c*tau above, dec = 1
grep -m1 "^ *9900012 " "$OUT/delphes.log" || true
# Optional cleanup (KEEP_MG=0): drop the compiled MadGraph process (~0.8 GB, incl. Source/, lib/, madevent.tar.gz) and the unzipped LHE copies; keep the
# zipped LHE and the banner, so Pythia + Delphes can be redone with MG_DIR=$OUT/mg.
if [ "${KEEP_MG:-1}" = 0 ]; then
  rm -rf "$OUT/mg/SubProcesses" "$OUT/mg/Source" "$OUT/mg/lib" "$OUT/mg/madevent.tar.gz" \
         "$OUT/mg/Events/run_01/unweighted_events.lhe" "$OUT/events.lhe"
  echo "cleaned up: $(du -sh "$OUT" | cut -f1) left in $OUT"
fi
echo "done: $OUT/delphes.root"
