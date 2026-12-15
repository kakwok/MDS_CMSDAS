---
title: Setup
---

The exercises run in Jupyter notebooks on the **Elastic Analysis Facility (EAF)** at Fermilab.
The notebooks use the 2026 Python analysis stack:
[coffea](https://coffea-hep.readthedocs.io) (event processing), [hist](https://hist.readthedocs.io) (histograms)
and [mplhep](https://mplhep.readthedocs.io) (plotting). ROOT is only used through
[Combine](https://cms-analysis.github.io/HiggsAnalysis-CombinedLimit/) in the statistics episode.

If EAF is not available, use the [backup setup](#backup-jupyter-on-the-cmslpc-node) on the cmslpc login nodes.

# Run exercises on EAF

## 1. Connecting to EAF

1. Go to [https://eaf.fnal.gov/](https://eaf.fnal.gov/) and log in with your Fermilab Services account.
2. In the server options, choose the CMS LPC image (AlmaLinux 9, coffea 2026) and start the server.
3. In JupyterLab, open a terminal: **File → New → Terminal**.

## 2. Prepare your working area (EAF terminal)

Your EAF home directory (`~`) is separate from your cmslpc home, but your cmslpc areas are mounted on EAF:
your cmslpc home directory at `/uscms/home/$USER` and your uscms work area at `/uscms_data/d3/$USER`.
Work in the uscms work area. The first time, link it into your EAF home so that it shows up in the JupyterLab file browser:

~~~
ln -s /uscms_data/d3/$USER ~/uscmswork   # first time only
cd ~/uscmswork
mkdir -p cmsdas && cd cmsdas
~~~
{: .language-bash}

Set up CMSSW (only needed for Combine in the statistics episode) and clone the exercise repository:

~~~
source /cvmfs/cms.cern.ch/cmsset_default.sh
cmsrel CMSSW_14_1_0_pre4
cd CMSSW_14_1_0_pre4/src
cmsenv

git clone https://github.com/kakwok/MDS_CMSDAS.git -b eaf-upgrade-2026
cd MDS_CMSDAS
~~~
{: .language-bash}

Combine is installed later, in the [statistics episode]({{ page.root }}{% link _episodes/07-Limits.md %}).

## 3. Grid proxy for EOS access (EAF terminal)

The notebooks read their input files from EOS through xrootd, which needs a grid proxy.

You need a CERN grid certificate registered in the CMS VO; this is one of the CMSDAS pre-exercises.
The first time, put your grid certificate in `~/.globus` of your EAF home.

**If you already have a certificate on cmslpc**, it is in the `.globus` directory of your cmslpc home, which is mounted on EAF.
Find it and copy it:

~~~
ls -l /uscms/home/$USER/.globus/          # should list usercert.pem and userkey.pem
mkdir -p ~/.globus
cp /uscms/home/$USER/.globus/usercert.pem /uscms/home/$USER/.globus/userkey.pem ~/.globus/
chmod 400 ~/.globus/usercert.pem ~/.globus/userkey.pem
~~~
{: .language-bash}

**Otherwise**, upload your certificate file (here `mycert.p12`) to your EAF home with the JupyterLab file browser
(the upload goes to the folder open in the file browser: go to the top folder first).
The commands below expect the file in the EAF home, so start them from there (`cd ~`), not from the exercise directory:

~~~
cd ~
mkdir -p ~/.globus && mv ~/mycert.p12 ~/.globus/ && cd ~/.globus
rm -f usercert.pem userkey.pem
openssl pkcs12 -in mycert.p12 -clcerts -nokeys -out usercert.pem
openssl pkcs12 -in mycert.p12 -nocerts -out userkey.pem
chmod 400 userkey.pem usercert.pem
~~~
{: .language-bash}

Then start a proxy. Do this at the start of each session, or whenever the proxy has expired (it is valid for 192 hours):

~~~
voms-proxy-init --valid 192:00 -voms cms
voms-proxy-info   # check the time left
~~~
{: .language-bash}

If a notebook fails to open a `root://cmseos.fnal.gov//...` file with an authentication or permission error,
renew the proxy and restart the kernel.

## 4. Check the environment

Open `scripts/LLP_lifetimes.ipynb` from the JupyterLab file browser (`uscmswork/cmsdas/CMSSW_14_1_0_pre4/src/MDS_CMSDAS/scripts/`)
with the default **Python 3** kernel. In a new cell, check the key packages:

~~~
import coffea, hist, mplhep, awkward, sklearn
print(coffea.__version__, hist.__version__, mplhep.__version__, awkward.__version__, sklearn.__version__)
~~~
{: .language-python}

You should see coffea 2026.x. If `sklearn` is missing (it is needed for the clustering exercise), install it once in a terminal with
`pip install --user scikit-learn` and restart the kernel.

## Data location

All notebooks read their input files from `lib/config.py`. The default is the xrootd URL, which works on EAF and on cmslpc:
~~~
DATA_PATH = "root://cmseos.fnal.gov//store/user/cmsdas/2026/long_exercises/MDS/"
~~~
{: .language-python}

# Backup: Jupyter on the cmslpc node

Use this setup only if EAF is not available. Click below to expand the instructions and the useful tips.

<details markdown="1">
<summary><b>Backup setup on the cmslpc node, and useful tips</b></summary>

Open a terminal/console, connect to cmslpc-el9 and prepare your working area:

~~~
kinit username@FNAL.GOV
ssh -L localhost:8888:localhost:8888 <YOUR USERNAME>@cmslpc-el9.fnal.gov
~~~
{: .language-bash}

If you haven't done it yet, go to your `nobackup` area (`/uscms_data/d3/<YOUR USERNAME>/`) and create a folder for the CMSDAS exercises. Once you are there you can setup the CMSSW environment and clone our repository:

~~~
cmsrel CMSSW_14_1_0_pre4
cd CMSSW_14_1_0_pre4/src
cmsenv

git clone git@github.com:kakwok/MDS_CMSDAS.git -b eaf-upgrade-2026
cd MDS_CMSDAS
~~~
{: .language-bash}

The following commands one has to do *every time you log in to a new session*. They load the
environment and the packages needed for the exercises (`LCG_110` provides coffea 2026, hist and mplhep) and open a jupyter notebook:
~~~
source /cvmfs/sft.cern.ch/lcg/views/LCG_110/x86_64-el9-gcc13-opt/setup.sh
jupyter notebook --no-browser --port=8888 --ip 127.0.0.1
~~~
{: .language-bash}

On the cmslpc node you can also read the input files through the EOS FUSE mount: in `lib/config.py`, switch to the commented line
`DATA_PATH = "/eos/uscms/store/user/cmsdas/2026/long_exercises/MDS/"`.

> ## Remember
> The port number `8888` needs to match the port number you log-in to `cmslpc`.
>
> If someone has taken the `8888` port on the cmslpc node, you will need to use another one.
{: .callout}

If these two lines run successfully, you should see something like this:
~~~
[I 16:02:17.479 NotebookApp] Serving notebooks from local directory: /uscms_data/d3/kkwok/cmsdas/MDS_Ex/MDS_CMSDAS
[I 16:02:17.480 NotebookApp] Jupyter Notebook is running at:
[I 16:02:17.480 NotebookApp] http://127.0.0.1:8888/?token=6aaf053d114b42696b20bc6df83c1c9078e1253a91cce3b3
[I 16:02:17.480 NotebookApp] Use Control-C to stop this server and shut down all kernels (twice to skip confirmation).
[C 16:02:17.516 NotebookApp]

    To access the notebook, open this file in a browser:
        file:///uscms/homes/k/kkwok/.local/share/jupyter/runtime/nbserver-26071-open.html
    Or copy and paste one of these URLs:
        http://127.0.0.1:8888/?token=6aaf053d114b42696b20bc6df83c1c9078e1253a91cce3b3
~~~
{: .output}

Copy and paste one of the last two urls in your favorite browser and continue with the lesson 1 (Episode 1).

## Useful tips

Since we launch the jupyter server frequently, you can make an `alias` for that command in your `~/.bashrc` file
~~~
alias sourcelcg='source /cvmfs/sft.cern.ch/lcg/views/LCG_110/x86_64-el9-gcc13-opt/setup.sh'
alias launchJupyter='jupyter notebook --no-browser --port=8888 --ip 127.0.0.1'
~~~
{: .language-bash}
then you can just do
~~~
sourcelcg
launchJupyter
~~~
{: .language-bash}
after you login.

</details>

{% include links.md %}
