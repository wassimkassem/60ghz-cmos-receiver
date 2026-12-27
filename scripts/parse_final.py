"""Parse the final Spectre runs (full receiver, block benches, passives) into CSV tables and a summary.

Usage: python parse_final.py <dir with *.raw> <output data dir>
"""
import json, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spectre_psf import blocks, readpsf, dcvals, oppoint, pnoise_curve, pnoise_contrib, fit_tone, lsfit, osc_freq

d, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
dB = lambda x: 20 * np.log10(np.abs(x))
S = {}


def pss_point(p):
    dc = dcvals(p + "dcw.dc")
    fd = blocks(p + "pss1.fd.pss")
    i1 = int(np.argmin(abs(fd.freq - fd.freq[fd.freq > 1e9].min())))
    f0, td = fd.freq[i1], readpsf(p + "pss1.td.pss")
    A = abs(fd.a[i1] - fd.b[i1])
    m1, z = blocks(p + "pac1.-1.pac"), blocks(p + "pac1.0.pac")
    vg, o = abs(z.grf), abs(m1.outp - m1.outn)
    bb, o1 = abs(m1.bbp - m1.bbn), abs(m1.o1p - m1.o1n)
    # port pacmag = 1 V incident (matched) -> Pin = 1/(2*50); Pout = |Vout|^2/(2*100)
    G = np.array(10 * np.log10(o ** 2 / 100 / (1 / 50)))
    IF = np.array(m1.freq.abs())
    bw = float(np.interp(G[0] - 3, G[::-1], IF[::-1]))
    fr, on, nf, val = pnoise_curve(p + "pn1.pnoise")
    f2, o2, _, _ = pnoise_curve(p + "pn2.pnoise", key="relative frequency")
    L = 10 * np.log10(o2 ** 2 / (A ** 2 / 2))
    stress = dict(sw_vgs=float((td["lopm"] - td["s"]).max()), sw_vgd=float((td["lopm"] - td["bbp"]).max()),
                  xpair_vgd=float(abs(td["a"] - td["b"]).max()), vco_node_max=float(td["a"].max()),
                  buf_out_max=float(td["lop"].max()))
    return dict(dc=dc, f0=f0, A=A, LOsw=abs(fd.lopm[i1] - fd.lonm[i1]), LObuf=abs(fd.lop[i1] - fd.lon[i1]), IF=IF,
                G=G, bw=bw, fr=fr, nf=nf, on=on, f2=f2, L=L, vg=np.array(vg), core=np.array(bb / vg),
                bb1=np.array(o1 / bb), bb2=np.array(o / o1), RF=np.array(z.freq), stress=stress, val=val, td=td, fd=fd)


# ---------------- full receiver, nominal ----------------
n = pss_point(f"{d}/rx.raw/")
dc = n["dc"]
m2, z2 = blocks(f"{d}/rx.raw/pac2.-1.pac"), blocks(f"{d}/rx.raw/pac2.0.pac")
G2 = np.array(10 * np.log10(abs(m2.outp - m2.outn) ** 2 / 100 / (1 / 50)))
IF2 = np.array(abs(m2.freq))
sp = blocks(f"{d}/rx.raw/sp1.sp")
s11 = dB(sp.s11)
b15 = sp.freq[s11 < -15]
pn = lambda f: float(np.interp(np.log10(f), np.log10(n["f2"]), n["L"]))
inband = n["fr"] <= n["bw"]
S["rx"] = dict(f0_GHz=n["f0"] / 1e9, IDD_mA=-dc["VDD:p"] * 1e3, P_mW=-dc["VDD:p"] * 1.2e3, VCO_diff_Vpk=n["A"],
               buf_out_diff_Vpk=n["LObuf"], LO_at_switch_diff_Vpk=n["LOsw"], Vgate_per_Vinc=n["vg"][0],
               core=n["core"][0], bb1=n["bb1"][0], bb2=n["bb2"][0], Gp_10M=n["G"][0],
               Gp_500M=float(np.interp(5e8, n["IF"], n["G"])), Gp_1G=float(np.interp(1e9, n["IF"], n["G"])),
               Gp_lsb_1G=float(np.interp(1e9, IF2[::-1], G2[::-1])), BW_IF_GHz=n["bw"] / 1e9,
               NF_10M=n["nf"][0], NF_100M=float(np.interp(1e8, n["fr"], n["nf"])),
               NF_1G=float(np.interp(1e9, n["fr"], n["nf"])), NF_BWedge=float(np.interp(n["bw"], n["fr"], n["nf"])),
               NF_max_inband=float(n["nf"][inband].max()), PN_10k=pn(1e4), PN_100k=pn(1e5), PN_1M=pn(1e6),
               PN_10M=pn(1e7), S11_60=float(np.interp(60e9, sp.freq, s11)),
               S11_worst_57_64=float(s11[(sp.freq >= 57e9) & (sp.freq <= 64e9)].max()),
               S11_m15_lo_GHz=b15.min() / 1e9, S11_m15_hi_GHz=b15.max() / 1e9, **n["stress"])
pd.DataFrame({"f_Hz": sp.freq, "S11_dB": s11}).to_csv(f"{out}/rx_s11.csv", index=False)
pd.DataFrame({"IF_Hz": n["IF"], "RF_Hz": n["RF"], "Gp_dB": n["G"], "Vgate_per_Vinc": n["vg"], "core": n["core"],
              "bb1": n["bb1"], "bb2": n["bb2"]}).to_csv(f"{out}/rx_gain_usb.csv", index=False)
pd.DataFrame({"IF_Hz": IF2, "RF_Hz": z2.freq, "Gp_dB": G2}).to_csv(f"{out}/rx_gain_lsb.csv", index=False)
pd.DataFrame({"IF_Hz": n["fr"], "NF_ssb_dB": n["nf"], "out_noise_V_rtHz": n["on"]}).to_csv(f"{out}/rx_nf.csv", index=False)
pd.DataFrame({"offset_Hz": n["f2"], "L_dBc_Hz": n["L"]}).to_csv(f"{out}/rx_phase_noise.csv", index=False)
con = pnoise_contrib(n["val"], n["fr"], 1e8)
grp = {}
for k, v in con.items():
    grp[k.split(".")[0]] = grp.get(k.split(".")[0], 0) + v
nc = pd.DataFrame(sorted(grp.items(), key=lambda x: -x[1]), columns=["source", "share_of_output_noise_at_100MHz"])
nc.to_csv(f"{out}/rx_noise_contributors.csv", index=False)
# LO waveforms over one period
td = n["td"]
pd.DataFrame({"t_s": td["time"], "vco_a": td["a"], "vco_b": td["b"], "sw_gate_p": td["lopm"], "sw_gate_n": td["lonm"],
              "sw_source": td["s"], "bbp": td["bbp"]}).to_csv(f"{out}/rx_lo_waveforms.csv", index=False)
# operating points
op = oppoint(f"{d}/rx.raw/dcop.info")
cols = [c for c in ["ids", "vgs", "vds", "vth", "vdsat", "gm", "gds", "cgs", "cgd", "cgg", "cdb", "cdd"] if c in op.columns]
op[cols].to_csv(f"{out}/rx_operating_points.csv")
S["op"] = {k: {c: float(op.loc[k, c]) for c in cols} for k in op.index}
S["dc_nodes"] = {k: dc[k] for k in ["lno", "d1", "rfg", "s", "bbp", "o1p", "outp", "tap", "a", "nt", "t1", "t2", "pgf"] if k in dc}
branch = {k: v for k, v in dcvals(f"{d}/rx.raw/dcop.dc").items() if ":" in k}
S["branch_currents"] = branch

# ---------------- tuning sweep ----------------
rows = []
for i in range(11):
    q = pss_point(f"{d}/rxv.raw/swv-{i:03d}_")
    p = lambda f: float(np.interp(np.log10(f), np.log10(q["f2"]), q["L"]))
    rows.append(dict(vctrl_V=round(0.1 * i, 1), f0_GHz=q["f0"] / 1e9, VCO_diff_Vpk=q["A"], buf_out_diff_Vpk=q["LObuf"],
                     LO_at_switch_diff_Vpk=q["LOsw"], PN_100k=p(1e5), PN_1M=p(1e6), PN_10M=p(1e7), Gp_10M=q["G"][0],
                     Gp_1G=float(np.interp(1e9, q["IF"], q["G"])), BW_IF_GHz=q["bw"] / 1e9, NF_10M=q["nf"][0],
                     NF_1G=float(np.interp(1e9, q["fr"], q["nf"])), IDD_mA=-q["dc"]["VDD:p"] * 1e3, **q["stress"]))
V = pd.DataFrame(rows)
V.to_csv(f"{out}/rx_tuning_sweep.csv", index=False)
S["tuning"] = dict(f_lo=V.f0_GHz.min(), f_hi=V.f0_GHz.max(),
                   range_pct=200 * (V.f0_GHz.max() - V.f0_GHz.min()) / (V.f0_GHz.max() + V.f0_GHz.min()),
                   PN_1M_worst=V.PN_1M.max(), PN_1M_best=V.PN_1M.min(), Gp_min=V.Gp_10M.min(), Gp_max=V.Gp_10M.max(),
                   NF_max=V.NF_10M.max(), sw_vgs_max=V.sw_vgs.max(), xpair_max=V.xpair_vgd.max(),
                   vco_node_max=V.vco_node_max.max())

# ---------------- receiver compression ----------------
P = [-50, -40, -35, -32, -30, -29, -28, -27, -26, -24, -20]
res = []
for k, pr in enumerate(P):
    s = readpsf(f"{d}/rxp.raw/swp-{k:03d}_tr.tran.tran")
    t = s["time"]
    m = t > 6e-9
    flo = osc_freq(t, s["a"] - s["b"], 6e-9)
    vo, fif = fit_tone(t, s["outp"] - s["outn"], abs(60.3e9 - flo), 6e-9, 24e-9)
    res.append(dict(Pin_dBm=pr, fLO_GHz=flo / 1e9, IF_MHz=fif / 1e6, Vout_diff_mVpk=vo * 1e3,
                    Pout_dBm=10 * np.log10(vo ** 2 / 2 / 100 / 1e-3), sw_vgs=(s["lopm"] - s["s"])[m].max(),
                    sw_vgd=(s["lopm"] - s["bbp"])[m].max(), xpair_vgd=abs(s["a"] - s["b"])[m].max(),
                    IDD_mA=-s["VDD:p"][m].mean() * 1e3))
C = pd.DataFrame(res)
C["G_dB"] = C.Pout_dBm - C.Pin_dBm
C["compression_dB"] = C.G_dB - C.G_dB.iloc[0]
C.to_csv(f"{out}/rx_compression.csv", index=False)
ip = float(np.interp(-1, C.compression_dB.values[::-1], C.Pin_dBm.values[::-1]))
S["rx_p1db"] = dict(IP1dB_dBm=ip, OP1dB_dBm=ip + C.G_dB.iloc[0] - 1, G_tran_dB=C.G_dB.iloc[0], IF_MHz=C.IF_MHz.iloc[0],
                    G_pss_at_IF=float(np.interp(C.IF_MHz.iloc[0] * 1e6, n["IF"], n["G"])),
                    sw_vgs_at_m30=float(C.sw_vgs[C.Pin_dBm == -30].iloc[0]), sw_vgs_at_m26=float(C.sw_vgs[C.Pin_dBm == -26].iloc[0]),
                    sw_vgs_at_IP1dB=float(np.interp(ip, C.Pin_dBm, C.sw_vgs)))

# ---------------- LNA ----------------
s = blocks(f"{d}/lnas.raw/spn.sp")
nz = blocks(f"{d}/lnas.raw/spn.noise.sp")
k = blocks(f"{d}/lnas.raw/spk.sp")
def stab(q):
    D = q.s11 * q.s22 - q.s12 * q.s21
    K = (1 - abs(q.s11) ** 2 - abs(q.s22) ** 2 + abs(D) ** 2) / (2 * abs(q.s12 * q.s21))
    mu = (1 - abs(q.s11) ** 2) / (abs(q.s22 - D * np.conj(q.s11)) + abs(q.s12 * q.s21))
    return K, abs(D), mu
K, Dl, mu = stab(k)
pd.DataFrame({"f_Hz": k.freq, "K": K, "abs_Delta": Dl, "mu": mu, "S21_dB": dB(k.s21), "S12_dB": dB(k.s12)}).to_csv(f"{out}/lna_stability.csv", index=False)
Ks, _, _ = stab(s)
lna = pd.DataFrame({"f_Hz": s.freq, "S11_dB": dB(s.s11), "S21_dB": dB(s.s21), "S12_dB": dB(s.s12), "S22_dB": dB(s.s22), "K": Ks})
for c in ("NF", "NFmin", "RN"):
    lna[c] = np.interp(s.freq, nz.freq, nz[c].astype(float))
lna.to_csv(f"{out}/lna_sparams_noise.csv", index=False)
ac = blocks(f"{d}/lnab.raw/acl.ac")
av, fa = np.array(abs(ac.grf)), np.array(ac.freq)
bwm = fa[av >= av.max() / np.sqrt(2)]
pd.DataFrame({"f_Hz": fa, "Av_loaded": av, "Av_loaded_dB": dB(av)}).to_csv(f"{out}/lna_loaded_gain.csv", index=False)
dcl = dcvals(f"{d}/lnab.raw/dcl.dc")
PL = [-50, -40, -35, -30, -27, -24, -22, -20, -18, -16, -14, -12, -10]
rows = []
for kk, pr in enumerate(PL):
    fd = blocks(f"{d}/lnab.raw/swp-{kk:03d}_pssl.fd.pss")
    i1 = int(np.argmin(abs(fd.freq - 60e9)))
    tdl = readpsf(f"{d}/lnab.raw/swp-{kk:03d}_pssl.td.pss")
    vinc = np.sqrt(2 * 50 * 1e-3 * 10 ** (pr / 10))
    rows.append(dict(Pin_dBm=pr, Vinc_mVpk=vinc * 1e3, Vgate_mVpk=abs(fd.grf[i1]) * 1e3, Av=abs(fd.grf[i1]) / vinc,
                     lno_max_V=tdl["lno"].max(), m2_vdg_max=(tdl["lno"] - 1.2).max(), m1_vgd_max=(tdl["gi1"] - tdl["d1"]).max()))
LC = pd.DataFrame(rows)
LC["compression_dB"] = dB(LC.Av / LC.Av[0])
LC.to_csv(f"{out}/lna_compression.csv", index=False)
i60 = int(np.argmin(abs(s.freq - 60e9)))
S["lna"] = dict(S21_60=float(dB(s.s21[i60])), S11_60=float(dB(s.s11[i60])), S22_60=float(dB(s.s22[i60])),
                S12_60=float(dB(s.s12[i60])), NF_60=float(np.interp(60e9, nz.freq, nz.NF)),
                NFmin_60=float(np.interp(60e9, nz.freq, nz.NFmin)), F_60=float(np.interp(60e9, nz.freq, nz.F)),
                K_min=float(K.min()), K_min_f_GHz=float(k.freq[K.argmin()] / 1e9), Delta_max=float(Dl.max()),
                mu_min=float(mu.min()), K_60=float(np.interp(60e9, k.freq, K)), Av_60=float(np.interp(60e9, fa, av)),
                Av_peak=float(av.max()), Av_peak_f_GHz=float(fa[av.argmax()] / 1e9), Av_57p4=float(np.interp(57.4e9, fa, av)),
                Av_63=float(np.interp(63e9, fa, av)), bw_lo_GHz=bwm.min() / 1e9, bw_hi_GHz=bwm.max() / 1e9,
                IP1dB_dBm=float(np.interp(-1, LC.compression_dB.values[::-1], LC.Pin_dBm.values[::-1])),
                IDD_bench_mA=-dcl["VDD:p"] * 1e3)

# ---------------- mixer + baseband ----------------
dcm = dcvals(f"{d}/mixb.raw/dcm.dc")
m1, z = blocks(f"{d}/mixb.raw/pac1.-1.pac"), blocks(f"{d}/mixb.raw/pac1.0.pac")
vg, ov = abs(z.grf), abs(m1.outp - m1.outn)
bb, o1 = abs(m1.bbp - m1.bbn), abs(m1.o1p - m1.o1n)
IF = np.array(abs(m1.freq))
cg = np.array(ov / vg)
bwi = float(np.interp(cg[0] / np.sqrt(2), cg[::-1], IF[::-1]))
fr, on, nf, _ = pnoise_curve(f"{d}/mixb.raw/pn1.pnoise")
vn = on / np.interp(fr, IF, cg)
pd.DataFrame({"IF_Hz": IF, "conv_gain_V_per_V": cg, "conv_gain_dB": dB(cg), "core": np.array(bb / vg), "bb1": np.array(o1 / bb),
              "bb2": np.array(ov / o1)}).to_csv(f"{out}/mixer_gain.csv", index=False)
pd.DataFrame({"IF_Hz": fr, "NF_ssb_dB": nf, "out_noise_V_rtHz": on, "vn_gate_V_rtHz": vn}).to_csv(f"{out}/mixer_nf.csv", index=False)
PM = [-45, -35, -30, -26, -23, -20, -18, -16, -14, -12, -10]
rows = []
for kk, pr in enumerate(PM):
    sg = readpsf(f"{d}/mixp.raw/swp-{kk:03d}_tr.tran.tran")
    t = sg["time"]
    f = lambda x, fq: lsfit(t, x, fq, 4e-9, 14e-9)[0]
    vo, vgt = f(sg["outp"] - sg["outn"], 0.4e9), f(sg["grf"], 60.4e9)
    vb, v1 = f(sg["bbp"] - sg["bbn"], 0.4e9), f(sg["o1p"] - sg["o1n"], 0.4e9)
    rows.append(dict(Pavail_dBm=pr, Vgate_mVpk=vgt * 1e3, Vbb_mVpk=vb * 1e3, Vo1_mVpk=v1 * 1e3, Vout_mVpk=vo * 1e3,
                     Pout_dBm=10 * np.log10(vo ** 2 / 2 / 100 / 1e-3), conv_gain=vo / vgt, core=vb / vgt, bb1=v1 / vb, bb2=vo / v1))
MC = pd.DataFrame(rows)
MC["compression_dB"] = dB(MC.conv_gain / MC.conv_gain[0])
for c in ("core", "bb1", "bb2"):
    MC[c + "_comp_dB"] = dB(MC[c] / MC[c][0])
MC.to_csv(f"{out}/mixer_compression.csv", index=False)
ix = lambda col: float(np.interp(-1, MC.compression_dB.values[::-1], MC[col].values[::-1]))
S["mixer"] = dict(IDD_mA=-dcm["VDD:p"] * 1e3, conv_gain=cg[0], conv_gain_dB=float(dB(cg[0])), core=(bb / vg)[0],
                  bb1=(o1 / bb)[0], bb2=(ov / o1)[0], conv_gain_1G=float(np.interp(1e9, IF, cg)), BW_IF_GHz=bwi / 1e9,
                  NF_10M=nf[0], NF_100M=float(np.interp(1e8, fr, nf)), NF_1G=float(np.interp(1e9, fr, nf)),
                  vn_gate_nV=float(np.interp(1e8, fr, vn) * 1e9), Vgate_per_Vinc=vg[0], Vgate_1dB_mV=ix("Vgate_mVpk"),
                  Pout_1dB_dBm=ix("Pout_dBm"), core_at_1dB=ix("core_comp_dB"), bb1_at_1dB=ix("bb1_comp_dB"), bb2_at_1dB=ix("bb2_comp_dB"))

# ---------------- passives ----------------
w60 = 2 * np.pi * 60e9
av_ = blocks(f"{d}/pas.raw/acv.ac", key="vcc")
Yv, Yi = -av_["VGV:p"], -av_["VGI:p"]      # current into the source's + terminal is -I(load)
var = pd.DataFrame({"vctrl_V": av_.freq, "Vgate_minus_Vctrl_V": 0.486 - av_.freq, "C_fF": Yv.apply(lambda y: y.imag) / w60 * 1e15,
                    "Q_with_series_R": Yv.apply(lambda y: y.imag / y.real), "C_intrinsic_fF": Yi.apply(lambda y: y.imag) / w60 * 1e15,
                    "Q_intrinsic": Yi.apply(lambda y: y.imag / y.real)})
var.to_csv(f"{out}/varactor_cv.csv", index=False)
af = blocks(f"{d}/pas.raw/acf.ac")
c1 = (-af["VGC1:p"]).apply(lambda y: y.imag) / (2 * np.pi * af.freq) * 1e15
c2 = (-af["VGC2:p"]).apply(lambda y: y.imag) / (2 * np.pi * af.freq) * 1e12
pd.DataFrame({"f_Hz": af.freq, "C_17x17_fF": c1, "C_150x150_pF": c2}).to_csv(f"{out}/mim_caps.csv", index=False)
v01 = var[var.vctrl_V <= 1.0001]
S["passives"] = dict(var_Cmax_fF=float(v01.C_fF.max()), var_Cmin_fF=float(v01.C_fF.min()), var_ratio=float(v01.C_fF.max() / v01.C_fF.min()),
                     var_Q_highC=float(v01.Q_with_series_R[v01.C_fF.idxmax()]), var_Q_lowC=float(v01.Q_with_series_R[v01.C_fF.idxmin()]),
                     var_Cint_max_fF=float(v01.C_intrinsic_fF.max()), var_Cint_min_fF=float(v01.C_intrinsic_fF.min()),
                     var_C_at_0p25=float(np.interp(0.25, var.vctrl_V, var.C_fF)),
                     mim17_fF=float(np.interp(1e9, af.freq, c1)), mim150_pF=float(np.interp(1e9, af.freq, c2)),
                     mim17_density_fF_um2=float(np.interp(1e9, af.freq, c1)) / 17 ** 2)


def clean(o):
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, (np.floating, np.integer)):
        return float(o)
    return o


json.dump(clean(S), open(f"{out}/summary.json", "w"), indent=1)
for sec in ("rx", "rx_p1db", "tuning", "lna", "mixer", "passives"):
    print(sec, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in clean(S[sec]).items()})
print(V[["vctrl_V", "f0_GHz", "VCO_diff_Vpk", "buf_out_diff_Vpk", "LO_at_switch_diff_Vpk", "PN_1M", "Gp_10M", "Gp_1G", "BW_IF_GHz", "NF_10M", "NF_1G", "sw_vgs", "xpair_vgd"]].round(2).to_string(index=False))
print(C.round(3).to_string(index=False))
print(nc.head(14).round(4).to_string(index=False))
print(op[cols].loc[[i for i in ["M1", "M2", "MRF", "MS1", "M11", "M21", "MP11", "MP21", "MX1", "MP1", "MBF1", "MCF1", "MT1", "MT2", "MV1"] if i in op.index]].to_string())
