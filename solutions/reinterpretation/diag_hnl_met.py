"""Read-only check on a delphes.root from gen_hnl_delphes.sh: does Delphes see the HNL decay products?

If Pythia displaces the decay (products produced ~ beta*gamma*c*tau away, mostly outside the calorimeters), Delphes drops
them, so MET ~ pT(N) for every decay mode. If the products are placed at the primary vertex, MET ~ pT(N) only for
N -> 3 nu, and the MET >= 200 GeV selection is dominated by invisible decays (Ehad = Eem = 0, map efficiency ~ 1 %).

usage (LCG_110 view): python3 diag_hnl_met.py <delphes.root>
"""
import sys

import awkward as ak
import numpy as np
import uproot

t = uproot.open(sys.argv[1])["Delphes"]
a = t.arrays(["llp.PT", "llp.Eta", "llp.Phi", "llp.E", "llp.Ehad", "llp.Eem",
              "MissingET.MET", "Jet.PT", "Jet.Eta", "Jet.Phi"])
a = a[ak.num(a["llp.PT"]) > 0]
last = lambda f: ak.to_numpy(a[f"llp.{f}"][:, -1])  # last copy = after ISR recoil; all copies share Ehad/Eem
pt, eta, phi, e, eh, ee = (last(f) for f in ("PT", "Eta", "Phi", "E", "Ehad", "Eem"))
met = ak.to_numpy(a["MissingET.MET"][:, 0])
inv = (eh + ee) == 0
vis = (eh + ee) / e > 0.5
dphi = np.abs((a["Jet.Phi"] - phi + np.pi) % (2 * np.pi) - np.pi)
jet_near = ak.to_numpy(ak.any(np.hypot(a["Jet.Eta"] - eta, dphi) < 0.4, axis=1))

print(f"{len(met)} events with an HNL")
for name, m in (("all", np.ones_like(inv)), ("pT(N) >= 200", pt >= 200), ("MET >= 200", met >= 200)):
    print(f"  {name:14s} {m.sum():6d} events, invisible-decay (Ehad = Eem = 0) fraction {inv[m].mean():.2f}")
print("among pT(N) >= 200 GeV:")
for name, m in (("invisible decay", inv), ("visible > 50 %", vis)):
    mm = m & (pt >= 200)
    print(f"  {name:16s} {mm.sum():6d}: median MET/pT(N) = {np.median(met[mm] / pt[mm]):.2f}, "
          f"MET >= 200 in {(met[mm] >= 200).mean():.2f}, jet within dR < 0.4 of N in {jet_near[mm].mean():.2f}")
