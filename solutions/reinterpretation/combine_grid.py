"""Excluded region in the (m_N, |V_eN|^2) plane from the per-mass recast outputs (instructor check for Ep08 cell 8.9).

usage: python3 combine_grid.py <dir with e_mN<m>/yields_vs_V2.csv or e_mN<m>_yields_vs_V2.csv> [output.png] [--lo]

Reads N_sig(|V|^2) of every mass (column N_sig_k: x 2.6; with --lo: N_sig_LO) and draws the N_sig = s95 contour.
Smoothing between the generated masses ("lifetime-aligned" interpolation): log N_sig is interpolated linearly in m_N at
fixed x = log10(|V|^2 m_N^6). The HNL lab decay length is beta*gamma*c*tau ~ (p/m)/(|V|^2 m^5) ~ 1/(|V|^2 m^6), so at fixed
x every mass has about the same decay-length distribution and the N_sig peak sits at about the same x; only its height
changes with the mass. Interpolating in log|V|^2 instead would also have to move the peak and gives a lumpy contour.
The yields_vs_V2.csv tables stop at |V|^2 = 1e-2, so the upper edge at the lowest masses is not drawn.
"""
import glob
import os
import re
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

S95 = 6.89  # recast_point.py: CLs, n = 3, b = 2 +- 1, 20 % signal uncertainty


def read_grid(base, column):
    files = glob.glob(os.path.join(base, "e_mN*", "yields_vs_V2.csv")) + glob.glob(os.path.join(base, "e_mN*_yields_vs_V2.csv"))
    rows = []
    for f in files:
        m = float(re.search(r"e_mN([0-9.]+?)(?:/|_yields)", f).group(1))
        d = np.genfromtxt(f, delimiter=",", names=True)
        rows.append((m, d["V2"], d[column]))
    rows.sort(key=lambda r: r[0])
    return rows


def smooth_contour(rows, n_mass=301, n_x=600):
    masses = np.array([r[0] for r in rows])
    xs = [np.log10(r[1] * r[0] ** 6) for r in rows]
    x_fine = np.linspace(min(x.min() for x in xs), max(x.max() for x in xs), n_x)
    # log N_sig of each mass on the common x grid (NaN outside the tabulated |V|^2 range)
    logn = np.array([np.interp(x_fine, x, np.log10(np.maximum(r[2], 1e-30)), left=np.nan, right=np.nan)
                     for x, r in zip(xs, rows)])
    m_fine = np.linspace(masses[0], masses[-1], n_mass)
    logn_fine = np.array([np.interp(m_fine, masses, logn[:, i]) for i in range(n_x)]).T  # (mass, x)
    v2_fine = 10 ** x_fine[None, :] / m_fine[:, None] ** 6
    return m_fine, v2_fine, logn_fine


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    column = "N_sig_LO" if "--lo" in sys.argv else "N_sig_k"
    base = args[0]
    out = args[1] if len(args) > 1 else os.path.join(base, "excluded_region.png")
    rows = read_grid(base, column)
    print(f"{len(rows)} masses from {base}, column {column}, s95 = {S95}")
    for m, v2, n in rows:
        excl = n > S95
        rng = f"{v2[excl][0]:.2g} - {v2[excl][-1]:.2g}" if excl.any() else "none"
        print(f"  mN = {m:5.2f} GeV: max N_sig {n.max():8.3g} at |V|^2 = {v2[n.argmax()]:.2g}; excluded {rng}")

    m_fine, v2_fine, logn_fine = smooth_contour(rows)
    peak = np.nanmax(logn_fine, axis=1)
    above = peak > np.log10(S95)
    if above.any() and not above.all():
        i = np.flatnonzero(above)[-1]
        tip = np.interp(np.log10(S95), [peak[i + 1], peak[i]], [m_fine[i + 1], m_fine[i]])
        print(f"tip of the excluded region (max N_sig = s95): mN = {tip:.2f} GeV")

    fig, ax = plt.subplots(figsize=(7, 5))
    mm = np.broadcast_to(m_fine[:, None], v2_fine.shape)
    ax.contourf(mm, v2_fine, logn_fine, levels=[np.log10(S95), 99], colors=["tab:blue"], alpha=0.3)
    ax.contour(mm, v2_fine, logn_fine, levels=[np.log10(S95)], colors=["tab:blue"])
    for m, v2, n in rows:  # excluded interval of each generated mass
        excl = n > S95
        if excl.any():
            ax.plot([m, m], [v2[excl][0], v2[excl][-1]], "k-", lw=1)
        ax.plot([m], [v2[n.argmax()]], "kx")
    ax.set_yscale("log")
    ax.set_ylim(1e-6, 1e-1)
    ax.set_xlabel(r"$m_N$ [GeV]")
    ax.set_ylabel(r"$|V_{eN}|^2$")
    ax.set_title(f"MDS recast, 137 fb$^{{-1}}$ ({'LO' if column == 'N_sig_LO' else 'x 2.6'})", fontsize=11)
    fig.savefig(out, bbox_inches="tight")
    print(f"plot written to {out}")


if __name__ == "__main__":
    main()
