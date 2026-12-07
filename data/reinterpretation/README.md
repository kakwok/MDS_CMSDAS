# Reinterpretation inputs (Ep08)

Downloaded 2026-12-04 from HEPData record [ins1883075](https://www.hepdata.net/record/ins1883075), version 2
(CMS, "Search for long-lived particles decaying in the CMS endcap muon detectors in proton-proton collisions at
13 TeV", arXiv:2107.04838, Phys. Rev. Lett. 127 (2021) 261804), doi:10.17182/hepdata.104408.v2. License: CC BY 4.0.

| File | HEPData table / resource |
|---|---|
| `additional_figure_7a.yaml` | Cluster efficiency vs LLP hadronic and EM energy, decay region A (391 < r < 695.5 cm, 400 < \|z\| < 671 cm) |
| `additional_figure_7b.yaml` | Same, decay region B (671 < \|z\| < 1100 cm, r < 695.5 cm, \|eta\| < 2) |
| `additional_figure_8.yaml` | Efficiency of N_station > 1 vs hadronic energy, region B |
| `additional_figure_9.yaml` | Geometric acceptance vs c*tau (H->SS) |
| `figure_3-*.yaml`, `additional_figure_1_*.yaml` | Published B(H->SS) limits (H->SS validation) |
| `instructions.pdf` | "Instructions for Reinterpretation" (resource r3) |

Notes from the instructions: the maps give the signal yield in the paper's bin **D** (the signal region; our Ep06/Ep07
notebooks call it A). The jet veto, the cluster time cut and the dPhi(pTmiss, cluster) cut are *not* in the maps and must
be computed at generator level for each model. LLP EM energy = pi0, e, gamma among status-1 particles within 0.1 m of the
decay vertex; hadronic = all others except neutrinos and muons.

The Delphes card `delphes_card_CMS_CSCCluster.tcl` (Delphes 3.5.1, LCG_110) implements these maps as
`ClusterEfficiency` and `CutBasedIDEfficiency`; its LLP filter selects PDG id 1500001 only.

## Ep08 HNL samples (not from HEPData)

| File | Content |
|---|---|
| `hnl_e_samples.csv` | W -> eN samples of `scripts/reinterpretation/run_grid.sh` (2026-12-07): mass, generated \|V_eN\|², HNL width (MadGraph), matched cross section (Pythia) |
| `reference/e_mN<m>_yields_cutflow.txt` | Reference signal yields per step, from `solutions/reinterpretation/recast_point.py` |
| `reference/e_mN<m>_yields_vs_V2.csv` | Reference N_sig vs \|V_eN\|² (LO and x 2.6) |

The Delphes files themselves are on EOS (`config.hnl_file`).
