# Central input locations for all MDS exercise notebooks.
# The xrootd URL works from both EAF and the cmslpc nodes.
DATA_PATH = "root://cmseos.fnal.gov//store/user/cmsdas/2026/long_exercises/MDS/"
# Jupyter on the cmslpc node (backup setup): EOS FUSE mount
# DATA_PATH = "/eos/uscms/store/user/cmsdas/2026/long_exercises/MDS/"

# High-MET skim of Run 2 data (2016-2018), clusters already reconstructed
DATA_FILE = DATA_PATH + "data/Run2_displacedJetMuonNtupler_V1p17_Data2016_Data2017_Data2018-HighMET_goodLumi.root"

# Rechit-level ntuples used in the reconstruction episode
RECO_DATA_FILE = DATA_PATH + "data/displacedJetMuon_ntupler.root"
RECO_SIGNAL_FILE = DATA_PATH + "signal/displacedJetMuon_ntupler.root"

SIGNAL_DIR = DATA_PATH + "signal/nocuts/"


def signal_file(mass, ctau_mm):
    """H->SS->4b signal sample, m_S = mass [GeV], c*tau = ctau_mm [mm], weighted to 137/fb."""
    return SIGNAL_DIR + f"ggH_HToSSTobbbb_MH-125_MS-{mass}_ctau-{ctau_mm}_137000pb_weighted.root"
