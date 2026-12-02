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
| [ ] ⏳ | 3.2 | N | after [6] | Recompute βγ = p/m from `gLLP_pt/eta/e` and check it against `gLLP_beta`. Plot βγ for m_S = 40 GeV. | Boost; why lab decay lengths are longer than cτ | ★★ | |
| — | 3.3 | M | [9],[15] | Write the exponential model and fit it with `curve_fit` using bin errors. Report cτ ± σ. | Exponential decay; fit uncertainty (replaces the ROOT fit) | ★★ | ✓ |
| — | 3.4 | M | [12] | Derive and implement `weight_calc` for two independent LLPs | Likelihood ratio for lifetime reweighting | ★★ | ✓ |
| [ ] ⏳ | 3.5 | N | after [15] | Reweight 10 m → 0.1 m and compare with the true 0.1 m sample. Compute the effective sample size (Σw)²/Σw². | Where reweighting stops working; why [21] uses the nearest sample | ★★★ | ✓ |
| — | 3.6 | M | [18] | Define the endcap muon-system volume from the TDR figure | Detector geometry | ★ | |
| [ ] ⏳ | 3.7 | N | after [23] | Analytic acceptance e^(−L₁/βγcτ) − e^(−L₂/βγcτ) with ⟨βγ⟩, overlaid on the MC curve. Find the cτ where acceptance peaks. | Why the search is most sensitive at cτ of a few metres | ★★★ | ✓ |

## Ep04: MDS reconstruction (`MDS_reconstruction.ipynb`)

| Approve | ID | Type | Cell | Exercise | Physics concept | ★ | Rec |
|---|---|---|---|---|---|---|---|
| — | 4.1 | M | [24] | Fill in the cluster time and the station properties in `computeCluster` | Strip and wire timing; shower depth in stations | ★ | |
| [ ] ⏳ | 4.2 | N | after [26] | Scan DBSCAN `eps` and `minPoint` on about 500 events. Compare signal efficiency with the number of clusters per data event. | Shower size in η–φ vs pileup noise | ★★ | |
| — | 4.3 | M | [53],[58] | Denominator and numerator masks | Definition of an efficiency | ★ | ✓ |
| [ ] ⏳ | 4.4 | N | after [68] | Efficiency vs LLP energy (`gLLP_e`) and in the 2D r–z plane | Steel absorber, shower containment. Feeds the Ep08 efficiency maps. | ★★ | ✓ |
| [ ] ⏳ | 4.5 | N | after [71] | Residual z_cls − z_LLP. Why is the cluster downstream of the decay? | Longitudinal shower development | ★★ | |
| [ ] ⏳ | 4.6 | — | — | Retire `signal_efficiency_plots.ipynb` (see the notes) | — | — | ✓ |

## Ep05: Analysis strategy (`analysis_strategy.ipynb`)

| Approve | ID | Type | Cell | Exercise | Physics concept | ★ | Rec |
|---|---|---|---|---|---|---|---|
| — | 5.1 | M | [12] | Trigger efficiency for MET > 200 GeV with `hist` slicing (UHI) | Why a MET trigger works for a calorimeter-invisible LLP | ★ | |
| [ ] ⏳ | 5.2 | N | after [14] | 2D plot of MET vs Higgs pT, plus the fraction of selected events with an ISR jet | MET ≈ pT(H) when the LLPs escape the calorimeters | ★★ | ✓ |
| — | 5.3 | M | [16] | Write `select_events` from the cut list | Event selection | ★ | |
| [ ] ⏳ | 5.4 | N | after [19] | Cutflow table (efficiency after each cut) for signal and data | Which cut removes which background | ★★ | |
| [ ] ⏳ | 5.5 | N | after [45] | Predict the delay of a slow LLP, Δt = L/(βc) − L/c, and overlay it on the signal cluster time | Delayed signals. This is the Ep08 generator-level time cut. | ★★ | ✓ |
| [ ] ⏳ | 5.6 | N | after [55] | Optimize the N_hits threshold with S/√B, using OOT data as a background stand-in | Figure of merit; blinding | ★★★ | |

## Ep06: ABCD (`ABCD_validation.ipynb`)

| Approve | ID | Type | Cell | Exercise | Physics concept | ★ | Rec |
|---|---|---|---|---|---|---|---|
| — | 6.1 | M | [10] | Pearson ρ | Independence of the two variables | ★ | |
| — | 6.2 | M | [19] | Counts in bins B, C, D, plus `pred` and `unc_pred` | ABCD relation, error propagation | ★ | ✓ |
| [ ] ⏳ | 6.3 | N | after [19] | Plot the closure pull (A_obs − pred)/σ across the scan with mplhep | Quantified closure test | ★★ | ✓ |
| [ ] ⏳ | 6.4 | N | end | Inject MC signal into B, C and D and measure the bias in the A prediction | Signal contamination; why Combine fits signal and background together | ★★★ | ✓ |
| [ ] ⏳ | 6.5 | N | end (optional) | Toy with correlated variables, to show ABCD breaking down | Why ρ ≈ 0 matters | ★★ | |

## Ep07: Limits (`create_datacard.ipynb`, `limitPlot.ipynb`)

| Approve | ID | Type | Cell | Exercise | Physics concept | ★ | Rec |
|---|---|---|---|---|---|---|---|
| — | 7.1 | M | create_datacard [12] | The original 2025 exercise: data counts and signal yields (with lifetime reweighting) in bins B, C, D | ABCD bins, signal model for a lifetime scan | ★ | ✓ |
| [ ] ⏳ | 7.2 | N | before Combine | Counting CLs by hand for one cτ (n = 3, b from ABCD) with scipy; compare with Combine | What AsymptoticLimits computes | ★★ | ✓ |
| — | 7.3 | M | limitPlot [3] | Convert Combine's r into a BR limit (division by the signal norm) | Signal strength vs branching ratio | ★ | |
| [ ] ⏳ | 7.4 | N | limitPlot end | Overlay 1/(acceptance × efficiency) from Ep03/Ep04 on the limit curve | Why the limit curve has its shape | ★★ | ✓ |
| [ ] ⏳ | 7.5 | N | optional | Rerun Combine without `ggH_higgsPt` and compare the expected limits | Effect of systematic uncertainties | ★★ | |

## Ep08: Reinterpretation (new chapter)

The exercises are defined in [UPGRADE_PLAN_2026.md](UPGRADE_PLAN_2026.md#goal-3-ep08-reinterpretation):

- single-LLP lifetime reweighting (contrast with 3.4);
- cτ as a function of |V|² and m_N;
- applying the HEPData maps;
- the generator-level time cut (reuses 5.5) and Δφ cut;
- comparing the full-sim and efficiency-map lines.

The chapter as a whole is approved in the plan. Its individual cells will be
listed here for approval once the notebook is drafted.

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
