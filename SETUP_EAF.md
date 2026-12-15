# Running the MDS exercise on EAF

The full instructions are on the lesson's [Setup page](https://kakwok.github.io/MDS_CMSDAS/setup.html). In short:

1. Log in to [https://analytics-hub.fnal.gov](https://analytics-hub.fnal.gov) and start the image `cmslpc-dasklatest-notebook:alma9_22`.
2. In a JupyterLab terminal:
   ```bash
   ln -s /uscms_data/d3/$USER ~/uscmswork   # first time only
   cd ~/uscmswork && mkdir -p cmsdas && cd cmsdas
   source /cvmfs/cms.cern.ch/cmsset_default.sh
   cmsrel CMSSW_14_1_0_pre4 && cd CMSSW_14_1_0_pre4/src && cmsenv
   git clone https://github.com/kakwok/MDS_CMSDAS.git -b eaf-upgrade-2026
   ```
3. Grid proxy for EOS (xrootd) access. You need a CERN grid certificate registered in the CMS VO (a CMSDAS pre-exercise requirement).
   The first time, upload your `mycert.p12` with the JupyterLab file browser to the EAF home (the top folder of the file browser), then, from the EAF home:
   ```bash
   cd ~
   mkdir -p ~/.globus && mv ~/mycert.p12 ~/.globus/ && cd ~/.globus
   rm -f usercert.pem userkey.pem
   openssl pkcs12 -in mycert.p12 -clcerts -nokeys -out usercert.pem
   openssl pkcs12 -in mycert.p12 -nocerts -out userkey.pem
   chmod 400 userkey.pem usercert.pem
   ```
   Every session (the proxy is valid for 192 h): `voms-proxy-init --valid 192:00 -voms cms`.
   An "Auth failed" error when a notebook opens a `root://cmseos.fnal.gov//...` file means the proxy is missing or expired.
4. Open the notebooks in `MDS_CMSDAS/scripts/` with the default Python 3 kernel, starting with `coffea_arrays.ipynb`.

Input files are configured in `lib/config.py` (xrootd by default; a commented EOS FUSE path is there for the cmslpc backup setup).

Package chain: coffea 2026 (event processing) → hist (histograms) → mplhep (plots). Combine (CMSSW) is used for the limits.

Maintainers: the student notebooks in `scripts/` are generated from the full notebooks on the `solutions-2026` branch with
`python3 tools/make_student_notebooks.py solutions/ scripts/`. In the solution notebooks, the student code is between
`# ✏️ ==== STUDENT CODE: <hint> ====` and `# ✏️ ==== END STUDENT CODE ====`, and the first cell lists all exercises.
