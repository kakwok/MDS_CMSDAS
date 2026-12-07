# MDS exercise upgrade plan (CMSDAS 2026)

Agreed design for upgrading the MDS long exercise. Decisions were settled in a
design review on 2026-11-30.

**Lead contact:** Alex Albert. Reviews and approves exercise proposals and
human-approval steps.

## Goals

1. **Improve instructions and modernize code.** Move from Jupyter on the LPC
   login node to EAF, from uproot to coffea 2026, and from ROOT fitting to
   mplhep + scipy `curve_fit`.
2. **More coding exercises in all chapters.** Exercises focus on physics
   concepts. They start from the current cells, by masking more code or adding
   cells.
3. **New reinterpretation chapter.** Use the CMS EXO-20-015 reinterpretation
   material with a heavy neutral lepton (HNL) signal model
   ([arXiv:2210.17446](https://arxiv.org/abs/2210.17446)). Students learn the
   recasting process on pre-generated samples (electron mixing, no full
   simulation) and understand its limitations.

## Guardrails

- **One execution round per notebook:** write → run → (fail → update) →
  human approval. Then stop.
- Test runs happen on LPC inside the mirror image (see Environment). The final
  check on EAF is done by a human.
- Nothing is pushed or merged without human approval. `.opencode/` and the
  existing branches are left untouched.

### Rules for the agent (set by the course lead, 2026-12-01)

1. **Humans run all code.** The agent does not execute notebooks, containers (apptainer) or Combine, not even for
   verification. Humans run the test environment and EAF, and report the errors; the agent fixes the code.
   The agent's own checks are static only: every code cell parses, the student-code markers are balanced, and
   `tools/make_student_notebooks.py` regenerates `scripts/` exactly from `solutions/`.
2. **Test environment.** The run copy and its script are in `/uscms_data/d3/kkwok/cmsdas/MDS_Ex/MDS_testrun_2026/`
   (`run_all.sh`: each solution notebook with `nbconvert --execute` in the mirror image, `apptainer exec --cleanenv`,
   then Combine in CMSSW). The agent may refresh the run copy from a commit (`git archive`), but does not run it.
3. **Ask before writing outside the repo.** New directories or files outside the repository need the course lead's
   permission first. Working areas go under `/uscms_data/d3/kkwok/cmsdas/MDS_Ex/`.
4. **Port, don't redesign.** Notebooks keep the structure, selection code and exercises of the 2025 `master` version.
   Change only what Goals 1–3 require (EAF paths, ROOT/uproot → coffea, hist, mplhep, approved exercises).
   Restructuring (new frameworks, moving code into `lib/`) needs approval first.
5. **Never discard a human's uncommitted work** (e.g. executed outputs in a notebook): check `git status` and diffs first.

## Branches

| Branch | Base | Content |
|---|---|---|
| `eaf-upgrade-2026` | `master` | Student notebooks, `lib/`, new chapter, this plan |
| `solutions-2026` | `eaf-upgrade-2026` | Adds `solutions/` (full notebooks) and a reference copy of `solutions_agentic/*.md` |
| `gh-pages-eaf-2026` | `gh-pages` | Lesson pages (Carpentries) |

The base is `master`, not `agentic-solution-2026-11-06-opencode-gemma`. On that
branch, commit `f78dc83` left four notebooks as invalid JSON:
`LLP_lifetimes`, `analysis_strategy`, `create_datacard`, `event_display`.

## Environment

- **EAF (students):** `ssiregistry.fnal.gov/eaf/cmslpc-dasklatest-notebook:alma9_22`.
  It has Python 3.12, coffea 2026.9.0, awkward 2.14.0, uproot 5.7.7,
  hist 2.12.0, mplhep 1.3.3, scipy 1.18.1, pyhf 0.7.6 and fastjet 3.5.2.
  It has no ROOT and no dask-awkward.
- **LPC mirror (test runs):**
  ```bash
  apptainer shell -B /uscms_data,/uscms/home,/cvmfs \
    /cvmfs/unpacked.cern.ch/registry.hub.docker.com/coffeateam/coffea-dask-almalinux9:2026.9.0-py3.12
  ```
  The known difference from EAF is awkward 2.13.0 (EAF has 2.14.0).
- **Generators (separate terminal, never mixed with the notebook kernel):**
  the LCG_110 view, which provides MG5_aMC 3.6.4, Pythia8 317 and Delphes 3.5.1.
  Delphes 3.5.1 ships `cards/delphes_card_CMS_CSCCluster.tcl`.
- **Combine:** `cmsrel` in the uscms area, run from the EAF terminal. Combine
  is the only remaining CMSSW and ROOT dependency.

## Goal 1: instructions and code modernization

- **Data paths:** one `lib/config.py` holding
  `root://cmseos.fnal.gov//store/user/cmsdas/2026/long_exercises/MDS/`. This
  fixes the current 2024/2025 path mix. The data copy to the 2026 area is done
  by a human. The xrootd URL works from both EAF and the LPC node. One
  commented line next to it gives the EOS FUSE path for the Jupyter backup:
  ```python
  # Jupyter on the cmslpc node (backup setup): EOS FUSE mount
  # DATA_PATH = "/eos/uscms/store/user/cmsdas/2026/long_exercises/MDS/"
  ```
- **Setup page (gh-pages):** EAF is the primary setup. It covers JupyterHub
  login and image choice, the EAF terminal for the uscms area and Combine, and
  xrootd access. First-time gotchas: link the uscms work area
  (`ln -s /uscms_data/d3/$USER ~/uscmswork`), and set up a grid proxy for EOS
  (certificate in `~/.globus`, then `voms-proxy-init --valid 192:00 -voms cms`). A short `SETUP_EAF.md` is also added to this repo.
- **New Ep02, coffea and arrays (`coffea_arrays.ipynb`):** a standalone episode before the physics. It shows
  how coffea loads the events (`load_events`) and the array-masking techniques used in `lib/analysis.py`,
  on 3 toy events with the array printed after each step. Notebooks should teach on their own, so code is not
  hidden unless it was explained before: `ABCD_validation.ipynb` prints the `lib/analysis.py` source with a
  walk-through. All later episodes move up by one (Ep03 LLP lifetimes … Ep07 Limits, Ep08 Reinterpretation,
  Ep09 Event display).
- **Backup setup (kept):** the current Jupyter-on-cmslpc instructions stay as
  a "Backup: Jupyter on the cmslpc node" section on the setup page. That is
  the ssh tunnel, `cmsrel` and `jupyter notebook --no-browser`, plus the EOS
  path line above. The LCG view moves from `LCG_105` to `LCG_110`:
  `LCG_105` has coffea 0.7.21 and awkward 1.x, which can't run the new
  notebooks. `LCG_110` has coffea 2026.5.0, awkward 2.9.0, hist 2.10.1 and
  mplhep 1.1.0. This path only gets an import check, not the full execution
  round.
- **Package chain (required in every notebook):**

  | Step | Package | Replaces |
  |---|---|---|
  | Event processing | **coffea 2026** (NanoEvents and awkward; `processor` where files are looped) | `uproot.open(...)[tree][branch].array()` loops |
  | Histogramming | **hist** | `coffea.hist`, ROOT `TH1/TH2/TEfficiency/TGraph`, ad hoc `np.histogram` |
  | Plotting | **mplhep** (`histplot`, `hist2dplot`, `mplhep.style.CMS`, `mplhep.cms.label`) on matplotlib | `TCanvas`, `tdrstyle`, raw `plt.hist` |

  Supporting pieces:
  - fits with `scipy.optimize.curve_fit` on `hist` bin values and errors;
  - efficiency uncertainties with `hist.intervals.ratio_uncertainty(..., uncertainty_type="efficiency")` (Clopper-Pearson);
  - plain uproot is used only for the Combine output trees (`limit`), which
    are not events.
- **coffea:** `NanoEventsFactory.from_root(..., mode="virtual")` (the default
  in coffea 2026), through `load_events`. `create_datacard.ipynb` keeps its 2025 structure: a loop over the files
  with the selection written out in the notebook (`processor.Runner` was tried and dropped, see rule 4).
  `processor.Runner` with `FuturesExecutor` is only an option for the HNL mass grid (Ep08), if approved.
  No `mode="dask"` and no dask-awkward, because no scale-out is needed.
- **Histograms:** `coffea.hist` → `hist`.
- **ROOT removal from notebooks:**
  - `lib/tdrstyle.py` → `mplhep.style.CMS`;
  - `.Fit('expo')` (LLP lifetimes) → `scipy.optimize.curve_fit`;
  - Combine limit trees are read with uproot.

## Goal 2: more coding exercises

1. Scan the `master` notebooks and write a proposal table: chapter, cell, what
   is masked or added, physics concept, difficulty.
   The table is in [EXERCISE_PROPOSALS_2026.md](EXERCISE_PROPOSALS_2026.md).
2. A human chooses from the table. The lead contact (Alex Albert) reviews it,
   and all new (N) cells need approval.
3. Implement the choices. Student cells get `# TODO` / `...` with a physics
   prompt. The full code goes in `solutions/` on `solutions-2026`.

## Goal 3: Ep08 Reinterpretation

The new chapter goes right after Limits (Ep07). Event display moves to
`09-EventDisplay.md` and is marked optional.

**Revised 2026-12-04 (course lead):** the chapter teaches the *recasting
process*, not HNL physics. Electron mixing only, pre-generated Delphes samples,
no full simulation.

### Physics target

- Majorana HNL, produced in W → eN, following arXiv:2210.17446 (Cottin, Helo,
  Hirsch, Peña, Wang, Xie, JHEP 02 (2023) 011), Fig. 2 right (electron mixing).
- Result: the Run-2 MDS recast (137 fb⁻¹), the excluded |V_eN|² vs m_N
  ("tongue"), from the public EXO-20-015 efficiency maps.
- Closing discussion: W → eN has a prompt electron, yet the MDS search
  triggers on MET. Students compare the signal a single-electron trigger
  would keep with the MET ≥ 200 GeV yield, and suggest a dedicated
  lepton-triggered search.

### Method (one line, no full sim)

- Inputs per event, from the Delphes `llp` branch: η, φ, β, EM and hadronic
  energy of the decay products. Also MET and jets.
- Event selection: MET ≥ 200 GeV, |Δφ(N, MET)| < 0.75, no jet within ΔR < 0.4.
- Decay probability in regions A and B, within the cluster-time window,
  integrated analytically along the HNL direction for any cτ.
- Weights: the cluster efficiency map (EM/hadronic energy, region A/B), then
  the cut-based ID (Nstation > 1 map and average station).
- One sample per mass covers all |V_eN|²: σ ∝ |V|², cτ ∝ 1/|V|², and the
  kinematics don't change. Limit: s95 = 6.89 events (CLs, n = 3, b = 2 ± 1,
  20 % signal uncertainty).

### Inputs (supplied by humans; students do not generate)

- **Pre-generated Delphes samples:** e mixing, m_N = 1.0–4.0 GeV in 0.5 GeV
  steps (7 points), 50k LHE events each. Each sample has `delphes.root`
  (~14 MB), `width.txt` and the Pythia log (σ).
  - Produced with `scripts/reinterpretation/run_grid.sh`, which calls
    `gen_hnl_delphes.sh` (MG5 3.6.4 → Pythia8 → Delphes 3.5.1, CSC-cluster
    card; HNL decay displaced with `LesHouches:setLifetime = 2`).
  - Cost: about 2 h on one 8-core node; about 0.2 GB kept.
  - The human runs the grid and copies the files to the course area (path to
    be decided).
- **Reference yields for students to check against:** `yields_cutflow.txt`
  and `yields_vs_V2.csv` per mass, from the instructor script
  `solutions/reinterpretation/recast_point.py`.
- **HEPData tables (ins1883075):** in `data/reinterpretation/`.
- **Validated reference point:** τ mixing, 2 GeV, |V|² = 2e-4. The 2.6 × LO
  recast excludes 3.7e-4 to 1.3e-2, against ~2e-4 read from the paper. It is
  not part of the notebook.

### Limitations to discuss (short list)

1. The maps are validated only for H→SS (m_S 7–55 GeV, dd̄/ττ).
2. Cuts are applied at generator level (Delphes jets start at 20 GeV, not
   10 GeV).
3. Normalization corrections (NNLO, W pT).
4. Majorana vs Dirac.
5. Meson production of HNLs is missing.
6. Trigger (MET), which leads into the lepton-trigger discussion.

## Order of work

1. Branches.
2. Goal 2 proposal table, for human choice.
3. Goal 1 notebook conversion, one notebook at a time, each through the
   execution round and human approval.
4. Lesson pages (`gh-pages-eaf-2026`).
5. Ep08 notebook and generation script.
6. Chosen exercises and solutions.

## Execution status (2026-11-30)

- Goals 1 and 2 are implemented on `eaf-upgrade-2026` / `solutions-2026`, and the lesson pages on `gh-pages-eaf-2026`.
- The single execution round failed before any notebook code ran: the Jupyter kernel died at start-up in the mirror image,
  in all notebooks. The suspected cause is the host environment leaking into the container (`PYTHONPATH` points at the CRAB client).
  The run script now uses `apptainer exec --cleanenv` and a private `JUPYTER_RUNTIME_DIR`.
  **A re-run needs human approval.**
- Static checks pass: every code cell parses, and the student notebooks regenerate identically from `solutions/`.

## Execution status (2026-12-01)

First test run in the mirror image (commit 63b5fc8): `LLP_lifetimes`, `ABCD_validation` and `event_display` ran;
the others failed. Fixes (no re-run yet; the course lead runs the next round):
- `coffea_arrays`: kernelspec `py3-preamble` (saved from EAF) → `python3`.
- `MDS_reconstruction`: `lib/util.py` `pack` built `PtEtaPhiMLorentzVector` records, which coffea 2026 rejects for the
  capitalized `Phi`/`Eta` fields → plain records (no vector method is used).
- `analysis_strategy`: hist axis `sample` is a protected keyword of `hist.fill` → `dataset`.
- `create_datacard`: the `processor.Runner` rewrite failed when merging chunks → back to the 2025 notebook with only the
  coffea port (`load_events`, `ak.sum`, `ak.to_numpy`, `lib/config.py` paths); `limitPlot` and Combine follow from it.
- Run script: the proxy is visible in the container (`-B /uscms/homes`) and the exit code is recorded correctly.

## Human to-dos

- Copy the course data to `/store/user/cmsdas/2026/long_exercises/MDS/`.
- ~~Run `scripts/reinterpretation/run_grid.sh`~~ (done 2026-12-07: 8 masses incl. 2.25 GeV; sample list and reference
  yields are in `data/reinterpretation/`). Copy the per-mass `delphes.root` to
  `/store/user/cmsdas/2026/long_exercises/MDS/reinterpretation/hnl_e/e_mN<m>/delphes.root`.
- Digitize (or obtain) the published e-mixing curve of arXiv:2210.17446 Fig. 2 (right) as
  `data/reinterpretation/published_e_mixing.csv` (columns `mN,V2`).
- Refine the limitations list.
- Final check of each notebook on EAF.
