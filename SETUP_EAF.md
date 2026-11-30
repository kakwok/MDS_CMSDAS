# Running the MDS exercise on EAF

The full instructions are on the lesson's [Setup page](https://kakwok.github.io/MDS_CMSDAS/setup.html). In short:

1. Log in to [https://analytics-hub.fnal.gov](https://analytics-hub.fnal.gov) and start the image `cmslpc-dasklatest-notebook:alma9_22`.
2. In a JupyterLab terminal:
   ```bash
   ln -s /uscms_data/d3/$USER ~/nobackup   # only once
   cd ~/nobackup && mkdir -p cmsdas && cd cmsdas
   source /cvmfs/cms.cern.ch/cmsset_default.sh
   cmsrel CMSSW_14_1_0_pre4 && cd CMSSW_14_1_0_pre4/src && cmsenv
   git clone https://github.com/kakwok/MDS_CMSDAS.git -b eaf-upgrade-2026
   ```
3. Open the notebooks in `MDS_CMSDAS/scripts/` with the default Python 3 kernel.

Input files are configured in `lib/config.py` (xrootd by default; a commented EOS FUSE path is there for the cmslpc backup setup).

Package chain: coffea 2026 (event processing) → hist (histograms) → mplhep (plots). Combine (CMSSW) is used for the limits.

Maintainers: the student notebooks in `scripts/` are generated from the full notebooks on the `solutions-2026` branch with
`python3 tools/make_student_notebooks.py solutions/ scripts/`.
