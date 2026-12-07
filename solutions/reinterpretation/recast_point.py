"""Recast one HNL (m_N, flavour) sample with generator-level information and the EXO-20-015 HEPData maps.

Instructor validation tool for Ep08 (arXiv:2210.17446, sec. 3.3). Not part of the student notebooks.

usage: python3 recast_point.py <gen output dir> <mN [GeV]> <|V_lN|^2 of the sample> [--k-nnlo 2.6]

Input: a sample from scripts/reinterpretation/gen_hnl_delphes.sh (HNL decayed by Pythia at a displaced vertex with its
physical c*tau, so Delphes MET and jets only see decay products from HNLs that decay inside the calorimeters). Only generator-level HNL information is used from
Delphes (branch `llp`: eta, phi, E, beta, EM and hadronic energy of the decay products), plus MET and jets.

Instead of sampling the map efficiency (what the Delphes CscCluster modules do), every event gets its expected
efficiency as a weight, and the decay position is integrated analytically along the HNL direction:
    w = sum over decay regions of  eps_map(Ehad, Eem) * integral (1/lambda) exp(-L/lambda) eps_ID(L) dL ,
with lambda = beta*gamma*c*tau and the limits from the region geometry and the cluster-time window.
Event-level cuts: MET >= 200 GeV, |dphi(N, MET)| < 0.75, no jet (pT > 10 GeV; Delphes jets start at 20) within dR < 0.4.
The signal region is the paper's bin D (= bin A in our Ep06/Ep07 notebooks).
"""
import argparse
import os
import re

import awkward as ak
import numpy as np
import uproot
import yaml
from scipy.stats import poisson

C_MM_PER_NS = 299.792458
LUMI_FB = 137.0
MAPS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "reinterpretation")


# ---------------------------------------------------------------- statistics (unchanged from the first version)
def cls_upper_limit(n_obs=3, b=2.0, sigma_b=1.0, sigma_s_rel=0.2, n_toys=200_000, seed=1):
    """95% CL CLs upper limit on the signal yield for one counting bin (hybrid: Gaussian nuisances, truncated at 0)."""
    rng = np.random.default_rng(seed)
    bs = np.clip(rng.normal(b, sigma_b, n_toys), 0, None)
    fs = np.clip(rng.normal(1.0, sigma_s_rel, n_toys), 0, None)
    clb = poisson.cdf(n_obs, bs).mean()

    def cls(s):
        return poisson.cdf(n_obs, s * fs + bs).mean() / clb

    lo, hi = 0.0, 50.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if cls(mid) > 0.05 else (lo, mid)
    return 0.5 * (lo + hi)


def pythia_sigma_mb(log_path):
    """Matched cross section from the Pythia statistics table printed at the end of the Delphes run (in mb)."""
    text = open(log_path, errors="replace").read()
    m = re.findall(r"\|\s*sum\s*\|\s*\d+\s+\d+\s+(\d+)\s*\|\s*([0-9.eE+-]+)\s+([0-9.eE+-]+)\s*\|", text)
    if not m:
        raise RuntimeError(f"no Pythia cross section table in {log_path}")
    n_acc, sigma, err = m[-1]
    return float(sigma), float(err), int(n_acc)


# ---------------------------------------------------------------- HEPData maps
class BinnedMap:
    """Efficiency from a HEPData table with (possibly irregular) bins in one or two variables.

    A bin with low == high == 0 means "exactly 0"; the highest bin edge of each variable is open-ended (overflow).
    """

    def __init__(self, path):
        d = yaml.safe_load(open(path))
        self.vars = [[(v["low"], v["high"]) for v in iv["values"]] for iv in d["independent_variables"]]
        self.eff = np.array([v["value"] for v in d["dependent_variables"][0]["values"]])
        self.top = [max(h for _, h in var) for var in self.vars]
        # only a variable with an "exactly 0" bin (hadronic energy) excludes 0 from its [0, ...) bins
        self.has_zero_bin = [any(lo == hi == 0 for lo, hi in var) for var in self.vars]

    def __call__(self, *xs):
        xs = [np.asarray(x, float) for x in xs]
        out = np.zeros(np.broadcast(*xs).shape)
        for i, e in enumerate(self.eff):
            ok = np.ones_like(out, bool)
            for var, top, zero_bin, x in zip(self.vars, self.top, self.has_zero_bin, xs):
                lo, hi = var[i]
                if lo == hi == 0:
                    ok &= x == 0
                else:
                    ok &= (x >= lo) & ((x < hi) | (hi == top))
                    if zero_bin and lo == 0:
                        ok &= x > 0
            out[ok] = e
        return out


# ---------------------------------------------------------------- cut-based ID (numpy port of HEPData cut_based_id.py)
def avg_station(z_cm, r_cm):
    z, r = np.abs(z_cm), np.abs(r_cm)
    st = np.where(z < 850, 2, np.where(z < 970, 3, 4)).astype(float)
    st[(z < 632) | ((z < 724) & (r > 275))] = 1
    return st


def cut_based_id(z_cm, r_cm, had_e, eta, region, eff_nstation):
    """Probability to pass the cut-based ID. region: 'a' or 'b' (outside A and B the caller gives 0)."""
    f = np.ones_like(had_e) if region == "a" else eff_nstation(had_e)
    eta_cut = np.where(avg_station(z_cm, r_cm) == 2, 1.6, np.where(avg_station(z_cm, r_cm) == 3, 1.6, 1.8))
    return f * (np.abs(eta) < 1.9) + (1 - f) * (np.abs(eta) < eta_cut)


# ---------------------------------------------------------------- geometry along the HNL direction (lengths in mm)
def segments(eta, beta, had_e, eff_nstation):
    """Pieces [a, b] of path length L in decay region A or B (and in the cluster-time window) on which the ID
    efficiency is constant; returns (region, a, b, eps_id) for each piece."""
    s, c = 1 / np.cosh(eta), abs(np.tanh(eta))
    l_time = 12.5 * C_MM_PER_NS / (1 / beta - 1) if beta < 1 else np.inf  # delay L(1/beta - 1)/c < 12.5 ns
    out = []
    regions = {"a": (max(3910 / s, 4000 / c if c > 0 else np.inf), min(6955 / s, 6710 / c if c > 0 else np.inf))}
    if abs(eta) < 2 and c > 0:
        regions["b"] = (6710 / c, min(11000 / c, 6955 / s))
    for reg, (a, b) in regions.items():
        b = min(b, l_time)
        if b <= a:
            continue
        # ID efficiency changes where |z| crosses 632, 724, 850, 970 cm or r crosses 275 cm
        cuts = [6320 / c, 7240 / c, 8500 / c, 9700 / c, 2750 / s] if c > 0 else [2750 / s]
        edges = np.unique(np.clip([a, b] + [x for x in cuts if a < x < b], a, b))
        for lo, hi in zip(edges[:-1], edges[1:]):
            mid = 0.5 * (lo + hi)
            z_cm, r_cm = mid * c / 10, mid * s / 10
            eps = cut_based_id(np.array([z_cm]), np.array([r_cm]), np.array([had_e]), np.array([eta]), reg, eff_nstation)[0]
            out.append((reg, lo, hi, eps))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir")
    ap.add_argument("mN", type=float)
    ap.add_argument("V2", type=float)
    ap.add_argument("--k-nnlo", type=float, default=1.3 * 2.0, help="NNLO sigma (1.3) x W pT (2) correction of the paper")
    args = ap.parse_args()

    txt = open(f"{args.outdir}/width.txt").read()
    width = float(re.search(r"Gamma\(N\) = ([0-9.eE+-]+)", txt).group(1))
    ctau0_mm = 1.97326980e-13 / width
    sigma_mb, sigma_err_mb, n_acc = pythia_sigma_mb(f"{args.outdir}/delphes.log")
    sigma_fb = sigma_mb * 1e12
    map_a = BinnedMap(f"{MAPS}/additional_figure_7a.yaml")
    map_b = BinnedMap(f"{MAPS}/additional_figure_7b.yaml")
    eff_nst = BinnedMap(f"{MAPS}/additional_figure_8.yaml")

    t = uproot.open(f"{args.outdir}/delphes.root")["Delphes"]
    a = t.arrays(["llp.Eta", "llp.Phi", "llp.E", "llp.beta", "llp.Ehad", "llp.Eem", "llp.R", "llp.Z",
                  "MissingET.MET", "MissingET.Phi", "Jet.PT", "Jet.Eta", "Jet.Phi", "Electron.PT", "Electron.Eta"])
    n_events = len(a)
    n_llp = ak.num(a["llp.Eta"])
    print(f"mN = {args.mN} GeV, |V_lN|^2 = {args.V2:.3g}: Gamma = {width:.4g} GeV, physical c*tau = {ctau0_mm:.4g} mm")
    print(txt.strip().splitlines()[-1])
    print(f"matched sigma = {sigma_fb:.4g} +- {sigma_err_mb*1e12:.2g} fb; {n_events} events "
          f"(llp per event: {dict(zip(*np.unique(ak.to_numpy(n_llp), return_counts=True)))})")
    # Pythia keeps a copy of the HNL at each step of the event history (hard process, then recoil copies from the
    # shower), and the Delphes LLP filter keeps them all. Every copy gets the same Ehad/Eem (the filter follows the
    # mother chain of the decay products up to it), but only the last copy has the final momentum. The decay position
    # (llp.X/Y/Z/R) is always 0: DelphesPythia8 does not fill it (only the HepMC readers do), so it is not used here.
    has_llp = n_llp >= 1
    last = lambda f: ak.to_numpy(ak.fill_none(ak.firsts(a[f"llp.{f}"][:, -1:]), np.nan))
    eta, phi, e, beta, ehad, eem = (last(f) for f in ("Eta", "Phi", "E", "beta", "Ehad", "Eem"))
    print(f"sanity: Ehad == 0 in {np.mean(ehad == 0):.1%} (invisible and leptonic decays); "
          f"median (Ehad + Eem)/E = {np.nanmedian((ehad + eem) / e):.2f}")

    met = ak.to_numpy(ak.firsts(a["MissingET.MET"]))
    dphi = np.abs((phi - ak.to_numpy(ak.firsts(a["MissingET.Phi"])) + np.pi) % (2 * np.pi) - np.pi)
    dr = np.sqrt((a["Jet.Eta"] - eta) ** 2 + (np.abs((a["Jet.Phi"] - phi + np.pi) % (2 * np.pi) - np.pi)) ** 2)
    jet_near = ak.to_numpy(ak.any((dr < 0.4) & (a["Jet.PT"] > 10), axis=1))
    cuts = [("has an HNL", ak.to_numpy(has_llp)), ("MET >= 200 GeV", met >= 200), ("|dphi(N, MET)| < 0.75", dphi < 0.75),
            ("no jet within dR < 0.4", ~jet_near)]
    sel = np.ones(n_events, bool)
    print("event-level cutflow (cumulative):")
    for name, c in cuts:
        sel &= c
        print(f"  {name:28s} {sel.sum():7d}  {sel.mean():.3%}")

    # per selected event: pieces of decay length with their map and ID efficiencies
    pieces = []  # (event index, a, b, eps_map, eps_id, region)
    for i in np.flatnonzero(sel):
        bg = beta[i] / np.sqrt(1 - beta[i] ** 2)
        for reg, lo, hi, eps_id in segments(eta[i], beta[i], ehad[i], eff_nst):
            eps_map = float((map_a if reg == "a" else map_b)(ehad[i], eem[i]))
            pieces.append((i, lo / bg, hi / bg, eps_map, eps_id, reg))  # lengths divided by beta*gamma: proper lengths
    p_lo = np.array([p[1] for p in pieces])
    p_hi = np.array([p[2] for p in pieces])
    p_map = np.array([p[3] for p in pieces])
    p_id = np.array([p[4] for p in pieces])
    p_reg = np.array([p[5] for p in pieces])

    def n_sig(v2, k=1.0, region=None, use_map=True, use_id=True):
        """Expected signal events in 137/fb. use_map/use_id = False drop that efficiency (for the cutflow)."""
        ct = ctau0_mm * args.V2 / v2  # c*tau ~ 1/|V|^2 at fixed mN (one mixing flavour)
        m = np.ones_like(p_lo, bool) if region is None else p_reg == region
        eps = (p_map[m] if use_map else 1.0) * (p_id[m] if use_id else 1.0)
        w = eps * (np.exp(-p_lo[m] / ct) - np.exp(-p_hi[m] / ct))
        return sigma_fb * (v2 / args.V2) * LUMI_FB * w.sum() / n_events * k

    # ---- signal yields as intermediate products (expected events in 137/fb, LO), for comparison with the exercise
    n_prod = sigma_fb * LUMI_FB
    lines = [f"Expected signal yields, 137/fb, LO (k = 1); mN = {args.mN} GeV, |V_lN|^2 = {args.V2:.3g}, "
             f"c*tau = {ctau0_mm:.4g} mm",
             f"(generator cuts pT(N) >= 100 GeV, |eta(N)| < 3; sigma = {sigma_fb:.4g} fb)",
             f"{'step':58s} {'total':>10s} {'region A':>10s} {'region B':>10s}"]
    sel_steps = np.ones(n_events, bool)
    for name, c in cuts:
        sel_steps &= c
        lines.append(f"{'produced, ' + name:58s} {n_prod * sel_steps.mean():10.4g} {'':>10s} {'':>10s}")
    # for comparison (not part of the MDS selection): events a single-electron trigger could keep, without the MET cut
    ele = ak.to_numpy(ak.any((a["Electron.PT"] > 30) & (np.abs(a["Electron.Eta"]) < 2.5), axis=1)) & ak.to_numpy(has_llp)
    lines.append(f"{'[compare] produced, electron pT > 30, |eta| < 2.5 (no MET cut)':58s} "
                 f"{n_prod * ele.mean():10.4g} {'':>10s} {'':>10s}")
    for name, kw in (("x P(decay in region and -5 < t < 12.5 ns)", dict(use_map=False, use_id=False)),
                     ("x cluster efficiency (Additional Fig. 7)", dict(use_id=False)),
                     ("x cut-based ID (Additional Fig. 8, cut_based_id.py)", {})):
        lines.append(f"{name:58s} {n_sig(args.V2, **kw):10.4g} {n_sig(args.V2, region='a', **kw):10.4g} "
                     f"{n_sig(args.V2, region='b', **kw):10.4g}")
    lines.append(f"{'x ' + format(args.k_nnlo, '.2g') + ' (paper: NNLO sigma x 1.3, W pT x 2)':58s} "
                 f"{n_sig(args.V2, args.k_nnlo):10.4g}")
    print("\n" + "\n".join(lines))
    open(f"{args.outdir}/yields_cutflow.txt", "w").write("\n".join(lines) + "\n")

    s95 = cls_upper_limit()
    print(f"\n95% CL CLs upper limit (n = 3, b = 2 +- 1, 20% signal unc.): s95 = {s95:.2f} events")

    # yield vs |V|^2 table (c*tau and sigma change together)
    table = np.logspace(-6, -2, 41)
    with open(f"{args.outdir}/yields_vs_V2.csv", "w") as f:
        f.write("V2,ctau_mm,sigma_fb,N_sig_LO,N_sig_regionA_LO,N_sig_regionB_LO,N_sig_k\n")
        for v in table:
            f.write(f"{v:.4g},{ctau0_mm * args.V2 / v:.5g},{sigma_fb * v / args.V2:.5g},{n_sig(v):.5g},"
                    f"{n_sig(v, region='a'):.5g},{n_sig(v, region='b'):.5g},{n_sig(v, args.k_nnlo):.5g}\n")
    print(f"yield vs |V|^2 written to {args.outdir}/yields_vs_V2.csv; cutflow to {args.outdir}/yields_cutflow.txt")

    grid = np.logspace(-8, -1, 1401)
    for label, k in (("LO", 1.0), (f"x {args.k_nnlo:.2g} (NNLO sigma, W pT)", args.k_nnlo)):
        ns = np.array([n_sig(v, k) for v in grid])
        excl = ns > s95
        if excl.any():
            print(f"excluded |V_lN|^2 at mN = {args.mN} GeV, {label}: {grid[excl][0]:.3g} - {grid[excl][-1]:.3g} "
                  f"(max N_sig {ns.max():.3g} at {grid[ns.argmax()]:.3g})")
        else:
            print(f"excluded |V_lN|^2 at mN = {args.mN} GeV, {label}: none (max N_sig {ns.max():.3g} at {grid[ns.argmax()]:.3g})")


if __name__ == "__main__":
    main()
