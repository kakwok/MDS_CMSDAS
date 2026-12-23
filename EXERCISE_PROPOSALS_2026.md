# Exercise proposals (CMSDAS 2026), for review

This is Goal 2 of [UPGRADE_PLAN_2026.md](UPGRADE_PLAN_2026.md). The proposals
come from the `master` notebooks, read on 2026-11-30.

Renumbered 2026-11-30 after inserting Ep02 (coffea and arrays): all later episode and exercise IDs moved up by one.

**Reviewer:** Alex Albert (lead contact). Tick `[x]` to approve or strike out to reject. Add comments
inline. Nothing in this file is implemented until it is approved.

## Legend

- **Type**
  - **M** = mask an existing cell: replace its code with `# TODO` and a physics
    prompt. This is the agreed baseline; no approval is needed.
  - **N** = new cell(s). ⏳ **Needs approval.**
- **Difficulty:** ★ easy, ★★ medium, ★★★ hard.
- **Rec** = recommended for a one-day school. Recommended rows also feed Ep08
  where noted.

## Notes from reading the notebooks

- On `master`, every exercise is already filled in. Cells marked "Fill the
  code" or "FILL IN ME" contain the answers. The student versions need masking
  in all cases; the M rows below list where the masking goes.
- `signal_efficiency_plots.ipynb` cannot run, because `z_denom` is undefined.
  It still points at the 2024 EOS path. It duplicates `MDS_reconstruction.ipynb`
  cells [45]–[71], and no lesson episode refers to it. Ep04 sends students to
  `MDS_reconstruction.ipynb`.
- `limitPlot.ipynb` has hard-coded paths into a personal `solution/` area.
- `event_display.ipynb` still uses the 2024 EOS path.
- DBSCAN in `MDS_reconstruction.ipynb` loops over events in Python. Any
  parameter scan has to cap the number of events.

## Ep02: coffea and arrays (`coffea_arrays.ipynb`, new episode requested by the course lead)

A standalone episode before the physics: how coffea loads the events (`load_events`), what an awkward array is
(an ASCII tree: event → object), and the array-masking techniques used in `lib/analysis.py`, illustrated on
3 toy events with two cluster variables (N_hits, η). The notebook is one pass, top-down: every exercise comes after the
techniques it needs. Part 3 has no exercise: it runs the selection built in Part 2 on the full signal sample and ends with a
weighted histogram of the leading-cluster N_hits, which is stated as the goal at the top. Pairs of objects (third index, helper functions) close the episode, without exercise. `ABCD_validation.ipynb` prints the `lib/analysis.py` source with a
walk-through and a table mapping each line to a technique, instead of hiding it.

| Approve | ID | Type | Cell | Exercise | Physics concept | ★ | Rec |
|---|---|---|---|---|---|---|---|
| — | 2.1 | M | technique 5 | Selected clusters per event → event selection | From an object mask to an event mask | ★ | ✓ |
| — | 2.2 | M | after technique 7 | N_hits and \|η\| of the leading selected cluster | Keeping event and cluster masks aligned; leading object | ★★ | ✓ |
| — | 2.3 | M | technique 9 | Weighted number of selected events, and of those with N_hits ≥ 130 (cross-section weight) | Event weights: cross section × corrections | ★ | ✓ |

## Ep03: LLP lifetimes (`LLP_lifetimes.ipynb`)

| Approve | ID | Type | Cell | Exercise | Physics concept | ★ | Rec |
|---|---|---|---|---|---|---|---|
| — | 3.1 | M | [6] | Compute cτ from the decay vertex and β | d = βγcτ, lab frame vs rest frame | ★ | |
| [x] ✅ | 3.2 | N | after [6] | Recompute βγ = p/m from `gLLP_pt/eta/e` and check it against `gLLP_beta`. Plot βγ for m_S = 40 GeV. **Kept (review 2026-12-22): the βγ cross-check against `gLLP_beta` removed; βγ = p/m reused in 3.7.** | Boost; why lab decay lengths are longer than cτ | ★★ | |
| — | 3.3 | M | [9],[15] | Write the exponential model and fit it with `curve_fit` using bin errors. Report cτ ± σ. | Exponential decay; fit uncertainty (replaces the ROOT fit) | ★★ | ✓ |
| — | 3.4 | M | [12] | Derive and implement `weight_calc` for two independent LLPs | Likelihood ratio for lifetime reweighting | ★★ | ✓ |
| [x] ✅ | 3.5 | N | after [15] | Reweight 10 m → 0.1 m and compare with the true 0.1 m sample. Compute the effective sample size (Σw)²/Σw². **Kept, changed (review 2026-12-22): reweight 0.1 m → 10 m (the direction that fails), before/after/true plot, N_eff per bin. Round 2 (2026-12-23): reweight 1 m → 2, 5, 10 m instead; N_eff/N = r(2−r) per LLP.** | Where reweighting stops working; why [21] uses the nearest sample | ★★★ | ✓ |
| — | 3.6 | M | [18] | Define the endcap muon-system volume from the TDR figure | Detector geometry | ★ | |
| [x] ✅ | 3.7 | N | after [23] | Analytic acceptance e^(−L₁/βγcτ) − e^(−L₂/βγcτ) with ⟨βγ⟩, overlaid on the MC curve. Find the cτ where acceptance peaks. **Kept, split into 3b.1 (p per LLP), 3b.2 (event acceptance), 3b.3 (peak = geometry / boost) (review 2026-12-22). Round 2 (2026-12-23): students derive the formulas of 3b.1/3b.2; 3b.3 is a demonstration (λ*(θ), cτ* per LLP); ends with the analytic vs MC overlay.** | Why the search is most sensitive at cτ of a few metres | ★★★ | ✓ |

## Ep04: MDS reconstruction (`MDS_reconstruction.ipynb`)

| Approve | ID | Type | Cell | Exercise | Physics concept | ★ | Rec |
|---|---|---|---|---|---|---|---|
| — | 4.1 | M | [24] | Fill in the cluster time and the station properties in `computeCluster` | Strip and wire timing; shower depth in stations | ★ | |
| [ ] ⏳ | 4.2 | N | after [26] | Scan DBSCAN `eps` and `minPoint` on about 500 events. Compare signal efficiency with the number of clusters per data event. | Shower size in η–φ vs pileup noise | ★★ | |
| — | 4.3 | M | [53],[58] | Denominator and numerator masks | Definition of an efficiency | ★ | ✓ |
| [x] ✅ | 4.4 | N | after [68] | Efficiency vs LLP energy (`gLLP_e`) and in the 2D r–z plane **Kept (review 2026-12-22): numerator/denominator in one histogram with a dataset axis; `plot_efficiency`, `plot_efficiency_2d`. Round 2 (2026-12-23): accepted, fill-syntax hint added.** | Steel absorber, shower containment. Feeds the Ep08 efficiency maps. | ★★ | ✓ |
| [ ] ⏳ | 4.5 | N | after [71] | Residual z_cls − z_LLP. Why is the cluster downstream of the decay? | Longitudinal shower development | ★★ | |
| [ ] ⏳ | 4.6 | — | — | Retire `signal_efficiency_plots.ipynb` (see the notes) | — | — | ✓ |

## Ep05: Analysis strategy (`analysis_strategy.ipynb`)

| Approve | ID | Type | Cell | Exercise | Physics concept | ★ | Rec |
|---|---|---|---|---|---|---|---|
| — | 5.1 | M | [12] | Trigger efficiency for MET > 200 GeV with `hist` slicing (UHI) | Why a MET trigger works for a calorimeter-invisible LLP | ★ | |
| [ ] ❌ | 5.2 | N | after [14] | 2D plot of MET vs Higgs pT, plus the fraction of selected events with an ISR jet **Dropped (review 2026-12-22).** | MET ≈ pT(H) when the LLPs escape the calorimeters | ★★ | ✓ |
| — | 5.3 | M | [16] | Write `select_events` from the cut list | Event selection | ★ | |
| [ ] ⏳ | 5.4 | N | after [19] | Cutflow table (efficiency after each cut) for signal and data | Which cut removes which background | ★★ | |
| [x] ✅ | 5.5 | N | after [45] | Predict the delay of a slow LLP, Δt = L/(βc) − L/c, and overlay it on the signal cluster time **Kept (review 2026-12-22), without the reinterpretation remark.** | Delayed signals. This is the Ep08 generator-level time cut. | ★★ | ✓ |
| [ ] ⏳ | 5.6 | N | after [55] | Optimize the N_hits threshold with S/√B, using OOT data as a background stand-in | Figure of merit; blinding | ★★★ | |

## Ep06: ABCD (`ABCD_validation.ipynb`)

| Approve | ID | Type | Cell | Exercise | Physics concept | ★ | Rec |
|---|---|---|---|---|---|---|---|
| — | 6.1 | M | [10] | Pearson ρ | Independence of the two variables | ★ | |
| — | 6.2 | M | [19] | Counts in bins B, C, D, plus `pred` and `unc_pred` | ABCD relation, error propagation | ★ | ✓ |
| [ ] ❌ | 6.3 | N | after [19] | Plot the closure pull (A_obs − pred)/σ across the scan with mplhep **Rejected (review 2026-12-22).** | Quantified closure test | ★★ | ✓ |
| [x] ✅ | 6.4 | N | end | Inject MC signal into B, C and D and measure the bias in the A prediction **Kept, rephrased (review 2026-12-22): check that s/b is small in B, C, D; the residual is handled by Combine. No 'bias'.** | Signal contamination; why Combine fits signal and background together | ★★★ | ✓ |
| [ ] ⏳ | 6.5 | N | end (optional) | Toy with correlated variables, to show ABCD breaking down | Why ρ ≈ 0 matters | ★★ | |

## Ep07: Limits (`create_datacard.ipynb`, `limitPlot.ipynb`)

| Approve | ID | Type | Cell | Exercise | Physics concept | ★ | Rec |
|---|---|---|---|---|---|---|---|
| — | 7.1 | M | create_datacard [12] | The original 2025 exercise: data counts and signal yields (with lifetime reweighting) in bins B, C, D | ABCD bins, signal model for a lifetime scan | ★ | ✓ |
| [x] ✅ | 7.2 | N | before Combine | Counting CLs by hand for one cτ (n = 3, b from ABCD) with scipy; compare with Combine **Kept, split into 7.2a–d with explanations (review 2026-12-22). Round 2 (2026-12-23): optional bonus, with warm-ups for `poisson.cdf` and `brentq`.** | What AsymptoticLimits computes | ★★ | ✓ |
| ❌ | 7.3 | M | limitPlot [3] | Convert Combine's r into a BR limit (division by the signal norm) **Dropped (review 2026-12-22): the r → BR conversion is given code.** | Signal strength vs branching ratio | ★ | |
| [ ] ❌ | 7.4 | N | limitPlot end | Overlay 1/(acceptance × efficiency) from Ep03/Ep04 on the limit curve **Dropped (review 2026-12-23).** | Why the limit curve has its shape | ★★ | ✓ |
| [ ] ⏳ | 7.5 | N | optional | Rerun Combine without `ggH_higgsPt` and compare the expected limits | Effect of systematic uncertainties | ★★ | |

## Ep08: Reinterpretation (new chapter, `reinterpretation.ipynb`), draft for approval

**Revised 2026-12-04** after the course lead's decisions. The chapter teaches the *recasting process*:
- electron mixing only;
- pre-generated Delphes samples; students don't generate;
- no full simulation, so the old lines A/B comparison, the H→SS pipeline check and lifetime reweighting are dropped.

Everything runs top-down in one pass. Each step ends with a number students can check against the provided reference
yields (`yields_cutflow.txt`, `yields_vs_V2.csv`). Code is shown in the notebook, not hidden in `lib/`.

**Goal stated at the top (one plot, plain English):** "Which HNL masses and electron mixings does the Run-2 MDS search
exclude, if we only use what CMS made public? And would a search triggered on the electron do better?" The end
product is the excluded region in the (m_N, |V_eN|²) plane, compared with arXiv:2210.17446 Fig. 2 (right).

| Approve | ID | Type | Part | Cell / exercise | Physics concept | Needs | ★ | Rec |
|---|---|---|---|---|---|---|---|---|
| [ ] ⏳ | 8.1 | N | 1. The model | W → eN, N → ν/e + (qq̄, ℓℓ, νν). Read σ and the width from one sample (`delphes.log`, `width.txt`); compute cτ = ħc/Γ. Exercise: σ and cτ at another \|V\|², using σ ∝ \|V\|² and cτ ∝ 1/\|V\|². | Mixing sets both production and lifetime | samples ⛔1 | ★ | ✓ |
| [ ] ⏳ | 8.2 | N | 1. The model | For each mass, find the \|V\|² band with 1 m < βγcτ < 10 m (typical βγ from the sample). | Why light HNLs reach the muon system | 8.1 | ★ | ✓ |
| [ ] ⏳ | 8.3 | N | 2. What CMS made public | Load the HEPData tables: cluster efficiency vs EM and hadronic energy in regions A and B, and N_station > 1 vs hadronic energy. Plot them with `hep.hist2dplot`. Show the cut-based ID function with a walk-through; no bug hunt. | What a reinterpretation map encodes, and what it needs from the model | HEPData ✓ | ★ | ✓ |
| [ ] ⏳ | 8.4 | N | 3. What the model gives | Read the `llp` branch: η, φ, β, EM and hadronic energy of the decay products. ⚠️ several copies per event, so take the last. Plot E_had vs E_EM; find the fraction with E_had = 0 (decays to ννν, νℓℓ). | What the map's inputs are at generator level | samples ⛔1 | ★★ | ✓ |
| [ ] ⏳ | 8.5 | N | 4. Event selection | MET ≥ 200 GeV, \|Δφ(N, MET)\| < 0.75, no jet within ΔR < 0.4 of N, one cut at a time. Cutflow in expected events (σ·137 fb⁻¹). **Check:** the reference "produced, …" lines. | Applying the analysis cuts the maps leave out | 8.4 | ★★ | ✓ |
| [ ] ⏳ | 8.6 | N | 5. Where the HNL decays | Region B along the HNL direction: the path-length interval for 671 < \|z\| < 1100 cm, r < 695.5 cm, \|η\| < 2, and the time cut L(1/β − 1)/c < 12.5 ns. Probability to decay inside, e^{−L₁/λ} − e^{−L₂/λ} with λ = βγcτ. Region A is given (same pattern). **Check:** the "× P(decay …)" line. | Decay probability instead of a decay position; one sample covers every cτ | 8.5 | ★★★ | ✓ |
| [ ] ⏳ | 8.7 | N | 5. Where the HNL decays | Multiply by the map efficiency, then by the cut-based ID. **Check:** the next two cutflow lines and the region A/B split. | Per-event efficiency as a weight, not a random accept/reject | 8.3, 8.6 | ★★ | ✓ |
| [ ] ⏳ | 8.8 | N | 6. From yield to limit | N_sig(\|V\|²) at one mass: σ ∝ \|V\|², P(decay) peaks when βγcτ ~ the detector distance. Plot it and find where N_sig > s95 = 6.89. s95 is given, from n = 3 observed and b = 2 ± 1 in bin D (the paper's signal region; bin A in our notebooks), with 20 % signal uncertainty; link back to Ep07. **Check:** `yields_vs_V2.csv`. | The two competing effects behind the "tongue" | 8.7 | ★★ | ✓ |
| [ ] ⏳ | 8.9 | N | 6. From yield to limit | Repeat 8.4–8.8 for all masses with a helper that wraps the cells above (shown, not hidden). Draw the excluded region and overlay the published curve. | The tongue: mass reach and mixing reach | 8.8, paper curve ⛔2 | ★★ | ✓ |
| [ ] ⏳ | 8.10 | N | 7. Could we do better? | Count the produced events with an electron of pT > 30 GeV and \|η\| < 2.5 (single-electron trigger), with no MET cut, and compare with the MET ≥ 200 GeV count. **Check:** the "[compare]" line. Discussion: what a dedicated lepton-triggered search would gain, and what new backgrounds it would face. | Trigger choice drives sensitivity; recasting shows where a dedicated search pays off | 8.5 | ★★ | ✓ |
| [ ] ⏳ | 8.11 | N | 8. Limitations | Short list: the maps are validated only for H→SS; generator-level cuts (Delphes jets start at 20 GeV, not 10); normalization (NNLO, W pT); Majorana vs Dirac; no meson production; MET trigger. Students rank which matter most for their result. | Knowing when a recast can be trusted | — | ★ | |
| [ ] ⏳ | 8.12 | N | Side (read only) | How the samples were made: `gen_hnl_delphes.sh` and `run_grid.sh` (MG5 → Pythia8 → Delphes; `LesHouches:setLifetime = 2` is what displaces the HNL decay). Not run in the course. | What "pre-generated" hides | — | ★ | |

**Status (2026-12-07):** cell list approved for a first pass; first draft written (`solutions/reinterpretation.ipynb`,
student version `scripts/reinterpretation.ipynb`), not yet executed. The electron grid is generated: 8 masses (1.0, 1.5, 2.0, 2.25,
2.5, 3.0, 3.5, 4.0 GeV), sample list in `data/reinterpretation/hnl_e_samples.csv`, reference yields in
`data/reinterpretation/reference/`. Result (x 2.6): excluded up to m_N ≈ 2.4 GeV (2.0 GeV: 3.0e-4 to 3.3e-3).

Differences from the table: σ and Γ come from `hnl_e_samples.csv` rather than from `delphes.log` / `width.txt` (text files over xrootd
are awkward on EAF); 8.2 uses a typical momentum of 300 GeV, checked in 8.4; 8.9 smooths the boundary by interpolating log N_sig in
the mass at fixed |V|² m_N⁶ (lab decay length), see `solutions/reinterpretation/combine_grid.py` for the instructor check.

**Open (human):**
1. Copy each `delphes.root` to `/store/user/cmsdas/2026/long_exercises/MDS/reinterpretation/hnl_e/e_mN<m>/delphes.root`
   (`config.hnl_file`), about 14 MB each.
2. Published e-mixing curve (arXiv:2210.17446 Fig. 2 right) as `data/reinterpretation/published_e_mixing.csv` (columns `mN,V2`);
   the 8.9 plot draws it when the file exists.
3. Run the notebook once and report errors.

## Ep09: Event display (optional)

| Approve | ID | Type | Cell | Exercise | Physics concept | ★ | Rec |
|---|---|---|---|---|---|---|---|
| [ ] ⏳ | 9.1 | N | [7] | Pick events by a physics criterion (e.g. a region-B cluster, N_hits > 500, small Δφ) and predict the display before viewing it | Connecting reco variables to detector pictures | ★ | |

## Implementation status

The recommended set below and all M rows are implemented on `eaf-upgrade-2026` (student notebooks in `scripts/`)
and `solutions-2026` (full notebooks in `solutions/`). New cells carry the tags `new-exercise` and `pending-approval`
and a "🆕 … pending approval" heading, so rejected ones are easy to remove. They are **not yet executed** (see the plan's guardrail).

Differences from the table:
- 3.2 is implemented too (small; drop it if not wanted).
- 5.1 computes efficiencies from arrays (`efficiency(x, lo, hi)`) instead of `hist` slicing, which keeps the flow-bin bookkeeping out of the way.

## Recommended set

New cells (⏳): **3.5, 3.7, 4.4, 4.6, 5.2, 5.5, 6.3, 6.4, 7.2, 7.4**.

Recommended masking (baseline): **2.1–2.3, 3.3, 3.4, 4.3, 6.2, 7.1**.

All other M rows are masked as baseline. N rows that are not approved are
dropped.
