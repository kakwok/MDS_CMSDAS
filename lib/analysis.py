# Shared MDS signal-region selection, used by the ABCD, datacard and event-display notebooks.
# The selection is built step by step in analysis_strategy.ipynb; this is the final version.
import awkward as ak
import numpy as np
from coffea.nanoevents import NanoEventsFactory, BaseSchema


def load_events(path, tree="MuonSystem", **kwargs):
    """Open a flat ntuple as coffea NanoEvents (lazy "virtual" mode: branches are read on first use)."""
    return NanoEventsFactory.from_root({path: tree}, schemaclass=BaseSchema, mode="virtual", **kwargs).events()


def cluster_selection(ev, time_region="in-time"):
    """Per-cluster mask: vetoes, eta, time spread and time window.

    time_region: "in-time" (-5 < t < 12.5 ns, signal region) or "oot" (t < -12.5 ns, out-of-time validation region)
    """
    sel = abs(ev.cscRechitClusterEta) < 2.0
    # no hits in the first stations (ME1/1, ME1/2) and no matched MB1 / RE12 / RB1 activity
    for station in ["Plus11", "Plus12", "Minus11", "Minus12"]:
        sel = sel & (ev[f"cscRechitClusterNRechitChamber{station}"] == 0)
    sel = sel & (ev.cscRechitCluster_match_MB1Seg_0p4 == 0)
    sel = sel & (ev.cscRechitCluster_match_RE12_0p4 == 0)
    sel = sel & (ev.cscRechitCluster_match_RB1_0p4 == 0)
    # punch-through jet and muon vetoes
    sel = sel & (ev.cscRechitClusterJetVetoPt < 10)
    sel = sel & (ev.cscRechitClusterMuonVetoPt < 20)
    sel = sel & (ev.cscRechitClusterTimeSpread < 20)

    t = ev.cscRechitClusterTime
    if time_region == "in-time":
        sel = sel & (t > -5.0) & (t < 12.5)
    elif time_region == "oot":
        sel = sel & (t < -12.5)
    else:
        raise ValueError(f"unknown time_region {time_region}")
    return sel


def jet_selection(ev):
    return (ev.jetPt > 30) & (abs(ev.jetEta) < 2.4) & ev.jetTightPassId


def event_selection(ev, sel_cluster):
    return (
        ev.METTrigger
        & (ev.met > 200)
        & ev.metFilters
        & (ak.sum(jet_selection(ev), axis=1) >= 1)
        & (ak.sum(sel_cluster, axis=1) >= 1)
    )


def cut_based_id(nstation, avgstation, eta):
    """Cluster ID: eta requirement that depends on the number of stations and the average station."""
    avg, aeta = abs(avgstation), abs(eta)
    cond2 = (avg == 2) & (aeta < 1.6)
    cond3 = (avg == 3) & (aeta < 1.6)
    cond4 = (avg == 4) & (aeta < 1.8)
    single_station = (nstation == 1) & ((avg == 1) | cond2 | cond3 | cond4)
    multi_station = (nstation > 1) & (aeta < 1.9)
    return single_station | multi_station | cond3 | cond4


def select_events(ev, time_region="in-time", extra_fields=()):
    """Apply the full selection and return a dict of flat numpy arrays, one entry per selected event.

    The cluster branches are stored leading first, so the first selected cluster ([:, 0]) is the leading one;
    every selected event has at least one selected cluster.
    Always returns Nhits and dPhi of that cluster; MC samples also get the event weight
    and the LLP proper decay lengths (gLLP_ctau). extra_fields are additional event-level branches.
    """
    sel_cls = cluster_selection(ev, time_region)
    sel_ev = event_selection(ev, sel_cls)

    cls = ev[sel_ev]
    sel_cls = sel_cls[sel_ev]
    nhits = ak.to_numpy(cls.cscRechitClusterSize[sel_cls][:, 0])
    dphi = ak.to_numpy(abs(cls.cscRechitClusterMet_dPhi[sel_cls][:, 0]))
    passid = ak.to_numpy(cut_based_id(
        cls.cscRechitClusterNStation[sel_cls][:, 0],
        cls.cscRechitClusterAvgStation[sel_cls][:, 0],
        cls.cscRechitClusterEta[sel_cls][:, 0],
    ))

    out = {"Nhits": nhits[passid], "dPhi": dphi[passid]}
    if "weight" in ev.fields:
        out["weight"] = ak.to_numpy(cls.weight * cls.pileupWeight * cls.metSF)[passid]
        out["gLLP_ctau"] = ak.to_numpy(cls.gLLP_ctau)[passid]
    for f in extra_fields:
        out[f] = ak.to_numpy(cls[f])[passid]
    return out


def abcd_counts(nhits, dphi, nhits_cut=130, dphi_cut=0.75, weight=None):
    """Event counts (or sum of weights) in bins A, B, C, D.

    A: Nhits >= cut, dPhi <  cut (signal-enriched)
    B: Nhits >= cut, dPhi >= cut
    C: Nhits <  cut, dPhi >= cut
    D: Nhits <  cut, dPhi <  cut
    """
    w = np.ones(len(nhits)) if weight is None else weight
    hi, close = nhits >= nhits_cut, dphi < dphi_cut
    return np.array([w[hi & close].sum(), w[hi & ~close].sum(), w[~hi & ~close].sum(), w[~hi & close].sum()])
