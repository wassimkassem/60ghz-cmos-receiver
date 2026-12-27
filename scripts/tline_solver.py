"""Quasi-static 2-D field solve of an M6 microstrip over an M1 ground plane in the 90-nm metal stack,
giving per-unit-length L', C', R' at 60 GHz and the shorted-stub inductors used
in the receiver.

Method
  * Finite-difference Laplace solve on a uniform grid (0.25 um), strip at 1 V, M1 plane at 0 V,
    open (Neumann) outer boundaries.
  * C' from the strip charge with the real dielectric stack (oxide 4.1 / nitride 7 / polyimide 3.4 / air).
  * L' = 1/(c^2 C'_air) from the same geometry solved with all dielectrics replaced by air.
  * R' by perturbation: the air-filled surface charge density is proportional to the TEM surface current,
    so R' = Rs_M6 * sum(q_strip^2)/dl/Q^2 + Rsh_M1 * sum(q_gnd^2)/dl/Q^2,
    with Rs_M6 = sqrt(pi f mu0 rho) (skin-effect, t = 4 um >> skin depth) and Rsh_M1 = 89 mOhm/sq
    (M1 is thinner than its skin depth, so its DC sheet resistance applies).

Usage: python tline_solver.py <output data dir>
"""
import os, sys, time
import numpy as np
import pandas as pd
import scipy.sparse as sps
import scipy.sparse.linalg as spl

eps0, mu0 = 8.854e-12, 4e-7 * np.pi
c0 = 1 / np.sqrt(eps0 * mu0)
f = 60e9
w = 2 * np.pi * f

# ---- stack, in um, y = 0 at the top of M1 (M1: d = 1.56, t = 0.23 above the bottom of the oxide) ----
y_m1 = 1.56 + 0.23
h = 15.52 - y_m1            # M6 bottom above M1 top
tm = 4.0                    # M6 thickness
y_ox = 20.87 - y_m1         # top of oxide
y_nit = y_ox + 0.45
y_pi = y_nit + 2.5
rho6 = 7e-3 * 4e-6          # M6: 7 mOhm/sq at t = 4 um
Rs6 = np.sqrt(np.pi * f * mu0 * rho6)
skin6 = np.sqrt(rho6 / (np.pi * f * mu0))
Rsh_m1 = 89e-3


def solve(W, dx=0.25, Xh=100.0, Yt=120.0):
    nx, ny = int(round(2 * Xh / dx)) + 1, int(round(Yt / dx)) + 1
    x = (np.arange(nx) - (nx - 1) / 2) * dx
    y = np.arange(ny) * dx
    yc = (y[:-1] + y[1:]) / 2
    er_row = np.where(yc < y_ox, 4.1, np.where(yc < y_nit, 7.0, np.where(yc < y_pi, 3.4, 1.0)))
    X, Y = np.meshgrid(x, y, indexing="ij")
    strip = (abs(X) <= W / 2 + 1e-9) & (Y >= h - 1e-9) & (Y <= h + tm + 1e-9)
    gnd = np.zeros_like(strip)
    gnd[:, 0] = True
    res = {}
    for tag, er in (("diel", er_row), ("air", np.ones_like(er_row))):
        ec = np.tile(er, (nx - 1, 1))
        ex = np.zeros((nx - 1, ny))
        ex[:, 1:-1] = (ec[:, :-1] + ec[:, 1:]) / 2
        ex[:, 0], ex[:, -1] = ec[:, 0] / 2, ec[:, -1] / 2
        ey = np.zeros((nx, ny - 1))
        ey[1:-1, :] = (ec[:-1, :] + ec[1:, :]) / 2
        ey[0, :], ey[-1, :] = ec[0, :] / 2, ec[-1, :] / 2
        idx = np.arange(nx * ny).reshape(nx, ny)
        r = np.concatenate([idx[:-1, :].ravel(), idx[1:, :].ravel(), idx[:, :-1].ravel(), idx[:, 1:].ravel()])
        cc = np.concatenate([idx[1:, :].ravel(), idx[:-1, :].ravel(), idx[:, 1:].ravel(), idx[:, :-1].ravel()])
        v = np.concatenate([ex.ravel(), ex.ravel(), ey.ravel(), ey.ravel()])
        Aoff = sps.csr_matrix((v, (r, cc)), shape=(nx * ny, nx * ny))
        A = (sps.diags(np.asarray(Aoff.sum(1)).ravel()) - Aoff).tocsr()
        fixed = (strip | gnd).ravel()
        V = np.zeros(nx * ny)
        V[strip.ravel()] = 1.0
        fi = np.where(~fixed)[0]
        Af = A[fi]
        V[fi] = spl.spsolve(Af[:, fi].tocsc(), -(Af @ V))
        q = (A @ V).reshape(nx, ny)                  # charge per node, in units of eps0 (per unit length)
        res[tag] = dict(Q=q[strip].sum(), qs=q[strip], qg=q[:, 0])
    C, Ca = res["diel"]["Q"] * eps0, res["air"]["Q"] * eps0
    L = 1 / (c0 ** 2 * Ca)
    qa = res["air"]
    Rstrip = Rs6 * np.sum(qa["qs"] ** 2) / (dx * 1e-6) / qa["Q"] ** 2
    Rg = Rsh_m1 * np.sum(qa["qg"] ** 2) / (dx * 1e-6) / qa["Q"] ** 2
    return dict(W_um=W, L_nH_per_m=L * 1e9, C_pF_per_m=C * 1e12, Z0_ohm=np.sqrt(L / C), eps_eff=C / Ca,
                R_strip_ohm_per_m=Rstrip, R_gnd_ohm_per_m=Rg, R_ohm_per_m=Rstrip + Rg)


def line(L, C, R, wf=w):
    g = np.sqrt((R + 1j * wf * L) * (1j * wf * C))
    Zc = np.sqrt((R + 1j * wf * L) / (1j * wf * C))
    return g, Zc


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    tl = pd.DataFrame([solve(W) for W in (4, 6, 10, 16)])
    tl["Q_line"] = w * tl.L_nH_per_m * 1e-9 / tl.R_ohm_per_m
    tl["beta_rad_per_mm"] = w * np.sqrt(tl.L_nH_per_m * 1e-9 * tl.C_pF_per_m * 1e-12) / 1e3
    tl["alpha_dB_per_mm"] = 8.686 * tl.R_ohm_per_m / (2 * tl.Z0_ohm) / 1e3
    tl["lambda_mm"] = 2 * np.pi / tl.beta_rad_per_mm
    tl.to_csv(f"{out}/tline_model.csv", index=False)
    print("h = %.2f um, M6 skin depth %.3f um, Rs(M6) %.4f ohm/sq" % (h, skin6 * 1e6, Rs6))
    print(tl.round(3).to_string(index=False))
    # grid check at W = 6 um
    for dx in (0.5, 0.25):
        r = solve(6, dx=dx)
        print("grid %.2f um: L' %.1f nH/m, C' %.2f pF/m, R' %.0f ohm/m" % (dx, r["L_nH_per_m"], r["C_pF_per_m"], r["R_ohm_per_m"]))
    # lines used in the receiver (W = 6 um; values as rounded in the netlist)
    Lp, Cp, Rp = 484.5e-9, 83.0e-12, 6405.0
    g, Zc = line(Lp, Cp, Rp)
    rows = []
    stubs = [("XLSH", "input shunt stub (to ground)", 240), ("XLS", "LNA source stub (to ground)", 81),
             ("XLD", "LNA load stub (to VDD)", 304), ("XLA/XLB", "VCO tank stubs (to tail node)", 172),
             ("XLO1/XLO2", "LO buffer load stubs (to VDD)", 410)]
    for inst, role, l in stubs:
        Z = Zc * np.tanh(g * l * 1e-6)
        rows.append(dict(instance=inst, role=role, kind="shorted stub", length_um=l, elec_deg=np.degrees(g.imag * l * 1e-6),
                         L_eq_pH=Z.imag / w * 1e12, R_series_ohm=Z.real, Q=Z.imag / Z.real, C_line_fF=Cp * l * 1e-6 * 1e15))
    thru = [("XLG", "LNA gate series line", 235), ("XTM", "LNA output to mixer gate", 60), ("XTV1/2", "VCO to buffer gates", 40),
            ("XTLO1/2", "buffer to mixer switch gates", 80), ("XTB1/2", "mixer to first baseband stage", 50),
            ("XTB3/4", "first to second baseband stage", 60), ("XTO1/2", "output stage to pads", 100)]
    for inst, role, l in thru:
        rows.append(dict(instance=inst, role=role, kind="through line", length_um=l, elec_deg=np.degrees(g.imag * l * 1e-6),
                         L_eq_pH=Lp * l * 1e-6 * 1e12, R_series_ohm=Rp * l * 1e-6, Q=np.nan, C_line_fF=Cp * l * 1e-6 * 1e15))
    st = pd.DataFrame(rows)
    st.to_csv(f"{out}/tline_lines_used.csv", index=False)
    print(st.round(2).to_string(index=False))
    print("%.0f s" % (time.time() - t0))
