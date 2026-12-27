"""Build every data figure of the report from the CSV tables in the data folder.

Usage: python make_figures.py <data dir> <figure dir>
Each function returns a matplotlib Figure; main() saves them as PNG (400 dpi).
"""
import json, os, sys
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

DATA = sys.argv[1] if len(sys.argv) > 1 else "../data"
FIGS = sys.argv[2] if len(sys.argv) > 2 else "../figures"

BLUE, ORANGE, GREY, DARK, LIGHT = "#1f5fa8", "#d9822b", "#7a7a7a", "#222222", "#c9c9c9"
COL = 3.5      # one IEEE column, inches
PAGE = 7.16    # two columns


def style():
    plt.rcParams.update({
        "font.family": "serif", "font.serif": ["Times New Roman", "Nimbus Roman", "DejaVu Serif"],
        "mathtext.fontset": "stix", "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
        "legend.fontsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
        "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
        "xtick.direction": "out", "ytick.direction": "out", "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "xtick.major.size": 3, "ytick.major.size": 3, "xtick.minor.size": 1.8, "ytick.minor.size": 1.8,
        "lines.linewidth": 1.3, "lines.markersize": 3.5, "legend.frameon": False,
        "savefig.dpi": 400, "savefig.bbox": "tight", "savefig.pad_inches": 0.03, "figure.dpi": 150,
    })


def rd(name):
    return pd.read_csv(os.path.join(DATA, name))


def letter(ax, s, dx=0.0, dy=1.04):
    ax.text(dx, dy, s, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom", ha="left")


def spec(ax, y, text, x=None, va="bottom", ha="right"):
    ax.axhline(y, color=GREY, lw=0.8, ls=(0, (4, 2)), zorder=1)
    x = ax.get_xlim()[1] if x is None else x
    ax.text(x, y, text, color=GREY, fontsize=7, va=va, ha=ha)


S = None


def summary():
    global S
    if S is None:
        S = json.load(open(os.path.join(DATA, "summary.json")))
    return S


# ------------------------------------------------------------------ device
def fig_device():
    d = rd("device_characterization.csv")
    J = d.J_mA_per_um
    fig, axs = plt.subplots(2, 3, figsize=(PAGE * 1.14, 3.9), sharex=True)
    a = axs[0, 0]
    a.plot(J, d.fT_GHz, color=BLUE, marker="o")
    a.plot(J, d.fmax_GHz_Rg10, color=ORANGE, marker="s")
    a.text(0.70, 175, r"$f_T$", color=BLUE, ha="right", fontsize=8)
    a.text(0.70, 385, r"$f_{max}$", color=ORANGE, ha="right", fontsize=8, va="bottom")
    a.set_ylabel("Frequency (GHz)")
    a.set_ylim(0, 460)
    a = axs[0, 1]
    a.plot(J, d.gm_W_mS_per_um, color=BLUE, marker="o")
    a.set_ylabel(r"$g_m/W$ (mS/$\mu$m)")
    a.set_ylim(0, 1.3)
    a = axs[0, 2]
    a.plot(J, d.gm_gds, color=BLUE, marker="o")
    a.set_ylabel(r"Intrinsic gain $g_m/g_{ds}$")
    a.set_ylim(0, 13)
    a = axs[1, 0]
    a.plot(J, d.Cgs_W_fF_per_um, color=BLUE, marker="o")
    a.plot(J, d.Cgd_W_fF_per_um, color=ORANGE, marker="s")
    a.text(0.70, 0.80, r"$C_{gs}/W$", color=BLUE, ha="right", va="top", fontsize=8)
    a.text(0.70, 0.31, r"$C_{gd}/W$", color=ORANGE, ha="right", va="bottom", fontsize=8)
    a.set_ylabel(r"Capacitance (fF/$\mu$m)")
    a.set_ylim(0, 1.0)
    a = axs[1, 1]
    a.plot(J, d.MSG60_dB_Rg10, color=BLUE, marker="o")
    a.set_ylabel("MSG at 60 GHz (dB)")
    a.set_ylim(4, 11.5)
    a = axs[1, 2]
    a.plot(J, d.NFmin60_dB, color=BLUE, marker="o")
    a.set_ylabel(r"$NF_{min}$ at 60 GHz (dB)")
    a.set_ylim(0, 1.0)
    for ax, s in zip(axs.ravel(), "abcdef"):
        letter(ax, "(%s)" % s)
        ax.set_xlim(0, 0.75)
        ax.margins(x=0.04)
    for ax in axs[1]:
        ax.set_xlabel(r"Current density $J$ (mA/$\mu$m)")
    fig.subplots_adjust(wspace=0.42, hspace=0.32)
    return fig


# ------------------------------------------------------------------ varactor
def fig_varactor():
    v = rd("varactor_cv.csv")
    v = v[v.vctrl_V <= 1.0001]
    fig, axs = plt.subplots(2, 1, figsize=(COL, 3.1), sharex=True)
    a = axs[0]
    a.plot(v.vctrl_V, v.C_fF, color=BLUE, marker="o")
    a.set_ylabel("Capacitance (fF)")
    a.set_ylim(20, 50)
    a.annotate("46.5 fF", (0, v.C_fF.iloc[0]), (0.12, 48), fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.5, color=GREY))
    a.annotate("28.0 fF", (1.0, v.C_fF.iloc[-1]), (0.80, 23.0), fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.5, color=GREY))
    a = axs[1]
    a.plot(v.vctrl_V, v.Q_with_series_R, color=BLUE, marker="o")
    a.set_ylabel("Q at 60 GHz")
    a.set_ylim(3, 9)
    a.set_xlim(-0.03, 1.03)
    spec(a, 5.0, "Q = 5 (project rule, high-C state)", x=1.03, va="top")
    a.set_xlabel(r"Control voltage $V_{ctrl}$ (V)")
    for ax, s in zip(axs, "ab"):
        letter(ax, "(%s)" % s)
    fig.subplots_adjust(hspace=0.22)
    return fig


# ------------------------------------------------------------------ LNA
def fig_lna():
    s, g, c = rd("lna_sparams_noise.csv"), rd("lna_loaded_gain.csv"), rd("lna_compression.csv")
    fig, axs = plt.subplots(3, 1, figsize=(COL, 5.3))
    a = axs[0]
    a.plot(g.f_Hz / 1e9, g.Av_loaded_dB, color=BLUE)
    a.plot(s.f_Hz / 1e9, s.S11_dB, color=ORANGE)
    a.text(41, 16.5, "voltage gain into mixer gate", color=BLUE, fontsize=7, ha="left", va="bottom")
    a.text(79.5, -7.0, r"$S_{11}$", color=ORANGE, fontsize=8, ha="right", va="bottom")
    a.set_xlim(40, 80)
    a.set_ylim(-28, 22)
    spec(a, -15, r"$S_{11}$ spec $-15$ dB", x=41, ha="left", va="top")
    a.set_ylabel("Magnitude (dB)")
    a.set_xlabel("Frequency (GHz)")
    a = axs[1]
    a.plot(s.f_Hz / 1e9, s.NF, color=BLUE)
    a.plot(s.f_Hz / 1e9, s.NFmin, color=GREY, ls="--")
    a.text(79.5, float(s.NF.iloc[-1]) + 0.12, "NF", color=BLUE, fontsize=8, ha="right", va="bottom")
    a.text(79.5, float(s.NFmin.iloc[-1]) - 0.12, r"$NF_{min}$", color=GREY, fontsize=8, ha="right", va="top")
    a.set_xlim(40, 80)
    a.set_ylim(0, max(6, s.NF.max() * 1.05))
    a.set_ylabel("Noise figure (dB)")
    a.set_xlabel("Frequency (GHz)")
    a = axs[2]
    c = c[c.Pin_dBm <= 0]
    a.plot(c.Pin_dBm, 20 * np.log10(c.Av), color=BLUE, marker="o")
    a.set_ylabel("Voltage gain (dB)")
    a.set_xlabel("Input power (dBm)")
    g0 = 20 * np.log10(c.Av.iloc[0])
    a.set_ylim(g0 - 5.2, g0 + 0.9)
    a.set_xlim(-52, 2)
    ip = float(np.interp(-1, (20 * np.log10(c.Av) - g0).values[::-1], c.Pin_dBm.values[::-1]))
    a.plot([ip], [g0 - 1], marker="D", color=ORANGE, ms=4.5, zorder=5)
    a.annotate("$P_{1dB}$ = $%.1f$ dBm" % ip, (ip, g0 - 1), (-27, g0 - 3.3), fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.5, color=GREY))
    spec(a, g0 - 1, "1 dB compression", x=-51, ha="left", va="top")
    a.axvline(-30, color=LIGHT, lw=0.8, zorder=0)
    a.text(-30.6, g0 - 5.0, "receiver spec level", color=GREY, fontsize=7, ha="right", va="bottom")
    for ax, t in zip(axs, "abc"):
        letter(ax, "(%s)" % t)
    fig.subplots_adjust(hspace=0.55)
    return fig


def fig_lna_stab():
    k = rd("lna_stability.csv")
    fig, ax = plt.subplots(figsize=(COL, 2.1))
    ax.semilogy(k.f_Hz / 1e9, k.K, color=BLUE)
    ax.set_xlim(0, 110)
    ax.set_ylim(0.5, max(3e4, k.K.max() * 2))
    ax.set_yticks([1, 1e2, 1e4, 1e6])
    ax.minorticks_off()
    spec(ax, 1.0, "K = 1", x=109, va="bottom")
    ax.set_xlabel("Frequency (GHz)")
    ax.set_ylabel("Stability factor K")
    i = int(k.K.idxmin())
    ax.annotate("min K = %.1f at %.1f GHz" % (k.K[i], k.f_Hz[i] / 1e9), (k.f_Hz[i] / 1e9, k.K[i]), (62, 300), fontsize=7,
                arrowprops=dict(arrowstyle="-", lw=0.5, color=GREY))
    return fig


# ------------------------------------------------------------------ VCO + buffer
def fig_vco():
    v, p = rd("rx_tuning_sweep.csv"), rd("rx_phase_noise.csv")
    fig, axs = plt.subplots(3, 1, figsize=(COL, 6.0))
    a = axs[0]
    a.plot(v.vctrl_V, v.f0_GHz, color=BLUE, marker="o")
    a.set_xlabel(r"Control voltage $V_{ctrl}$ (V)")
    a.set_ylabel("LO frequency (GHz)")
    a.set_ylim(56.5, 64)
    a.set_xlim(-0.03, 1.03)
    a.text(1.0, 57.0, "%.1f to %.1f GHz (%.1f%%)" % (v.f0_GHz.min(), v.f0_GHz.max(),
           200 * (v.f0_GHz.max() - v.f0_GHz.min()) / (v.f0_GHz.max() + v.f0_GHz.min())), fontsize=7, ha="right")
    a = axs[1]
    a.plot(v.f0_GHz, v.LO_at_switch_diff_Vpk, color=BLUE, marker="o")
    a.plot(v.f0_GHz, v.buf_out_diff_Vpk, color=ORANGE, marker="s")
    a.plot(v.f0_GHz, v.VCO_diff_Vpk, color=GREY, marker="^")
    a.text(63.1, 1.075, "mixer switch gates", color=BLUE, fontsize=7, ha="right", va="bottom")
    a.text(63.1, 0.915, "buffer output", color=ORANGE, fontsize=7, ha="right", va="top")
    a.text(63.1, 0.79, "VCO tank", color=GREY, fontsize=7, ha="right", va="top")
    a.set_xlabel("LO frequency (GHz)")
    a.set_ylabel("Differential amplitude (V pk)")
    a.set_ylim(0.5, 1.2)
    a.set_xlim(57, 63.3)
    a = axs[2]
    p = p[(p.offset_Hz >= 1e4) & (p.offset_Hz <= 1e8)]
    a.semilogx(p.offset_Hz, p.L_dBc_Hz, color=BLUE)
    a.set_xlim(1e4, 1e8)
    a.set_ylim(-140, -10)
    l1 = float(np.interp(6, np.log10(p.offset_Hz), p.L_dBc_Hz))
    a.plot([1e6], [l1], marker="o", color=BLUE, ms=4)
    a.annotate("$%.1f$ dBc/Hz at 1 MHz" % l1, (1e6, l1), (1.6e6, -62), fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.5, color=GREY))
    a.plot([1e6], [-90], marker="_", color=GREY, ms=9, mew=1.2)
    a.annotate("spec $-90$ dBc/Hz", (1e6, -90), (1.4e4, -118), fontsize=7, color=GREY, arrowprops=dict(arrowstyle="-", lw=0.5, color=GREY))
    a.set_xlabel("Offset frequency (Hz)")
    a.set_ylabel("Phase noise (dBc/Hz)")
    for ax, t in zip(axs, "abc"):
        letter(ax, "(%s)" % t)
    fig.subplots_adjust(hspace=0.55)
    return fig


# ------------------------------------------------------------------ mixer block
def fig_mixer():
    g, n, c = rd("mixer_gain.csv"), rd("mixer_nf.csv"), rd("mixer_compression.csv")
    fig, axs = plt.subplots(2, 1, figsize=(COL, 4.0))
    a = axs[0]
    a.semilogx(g.IF_Hz, g.conv_gain_dB, color=BLUE)
    a.semilogx(n.IF_Hz, n.NF_ssb_dB, color=ORANGE)
    a.text(1.2e7, g.conv_gain_dB.iloc[0] + 0.35, "voltage conversion gain", color=BLUE, fontsize=7, va="bottom")
    a.text(1.2e7, n.NF_ssb_dB.iloc[0] - 0.35, "SSB noise figure", color=ORANGE, fontsize=7, va="top")
    a.set_xlim(1e7, 3e9)
    a.set_ylim(8, 20)
    a.set_xlabel("IF (Hz)")
    a.set_ylabel("Magnitude (dB)")
    a = axs[1]
    x = c.Vgate_mVpk
    a.semilogx(x, c.compression_dB, color=BLUE, marker="o")
    a.semilogx(x, c.bb2_comp_dB, color=ORANGE, marker="s", lw=1.0)
    a.semilogx(x, c.bb1_comp_dB, color=GREY, marker="^", lw=1.0)
    a.semilogx(x, c.core_comp_dB, color=DARK, marker="v", lw=1.0, ls=":")
    a.set_ylim(-5, 0.4)
    a.set_xlim(3, 700)
    spec(a, -1, "1 dB", x=3.2, ha="left", va="top")
    a.text(205, c.compression_dB.iloc[-1], "total", color=BLUE, fontsize=7, ha="left", va="center")
    a.text(205, c.bb2_comp_dB.iloc[-1], "output stage", color=ORANGE, fontsize=7, ha="left", va="center")
    a.text(205, c.bb1_comp_dB.iloc[-1], "gain stage", color=GREY, fontsize=7, ha="left", va="center")
    a.text(205, c.core_comp_dB.iloc[-1], "mixer core", color=DARK, fontsize=7, ha="left", va="center")
    a.set_xlabel("RF amplitude at mixer gate (mV pk)")
    a.set_ylabel("Gain compression (dB)")
    for ax, t in zip(axs, "ab"):
        letter(ax, "(%s)" % t)
    fig.subplots_adjust(hspace=0.45)
    return fig


# ------------------------------------------------------------------ full receiver
def fig_rx_freq():
    s, u, l, n = rd("rx_s11.csv"), rd("rx_gain_usb.csv"), rd("rx_gain_lsb.csv"), rd("rx_nf.csv")
    R = summary()["rx"]
    fig, axs = plt.subplots(3, 1, figsize=(COL, 5.4))
    a = axs[0]
    a.plot(s.f_Hz / 1e9, s.S11_dB, color=BLUE)
    a.set_xlim(40, 80)
    a.set_ylim(-32, 0)
    spec(a, -15, "spec $-15$ dB", x=41, ha="left", va="bottom")
    a.set_xlabel("RF frequency (GHz)")
    a.set_ylabel(r"$S_{11}$ (dB)")
    a = axs[1]
    rf = np.r_[l.RF_Hz.values, u.RF_Hz.values] / 1e9
    gp = np.r_[l.Gp_dB.values, u.Gp_dB.values]
    o = np.argsort(rf)
    o = o[(rf[o] >= 57.1) & (rf[o] <= 63.1)]
    a.plot(rf[o], gp[o], color=BLUE)
    a.set_xlim(57, 63.2)
    a.set_ylim(23, 33)
    spec(a, 30, "spec 30 dB", x=57.1, ha="left", va="bottom")
    a.axvline(R["f0_GHz"], color=LIGHT, lw=0.8, zorder=0)
    a.text(R["f0_GHz"] + 0.08, 23.4, "LO", color=GREY, fontsize=7)
    a.annotate("", (R["f0_GHz"] - R["BW_IF_GHz"], R["Gp_10M"] - 3), (R["f0_GHz"] + R["BW_IF_GHz"], R["Gp_10M"] - 3),
               arrowprops=dict(arrowstyle="<->", lw=0.6, color=DARK))
    a.text(R["f0_GHz"], R["Gp_10M"] - 3.25, "$-3$ dB: %.1f GHz" % (2 * R["BW_IF_GHz"]), fontsize=7, ha="center", va="top")
    a.set_xlabel("RF frequency (GHz)")
    a.set_ylabel("Conversion gain (dB)")
    a = axs[2]
    a.semilogx(n.IF_Hz, n.NF_ssb_dB, color=BLUE)
    a.set_xlim(1e7, 3e9)
    a.set_ylim(4, 9)
    spec(a, 8, "spec 8 dB", x=1.1e7, ha="left", va="top")
    a.axvline(R["BW_IF_GHz"] * 1e9, color=LIGHT, lw=0.8, zorder=0)
    a.text(R["BW_IF_GHz"] * 1e9 * 0.93, 4.2, "$-3$ dB\nband edge", color=GREY, fontsize=7, ha="right")
    a.set_xlabel("IF (Hz)")
    a.set_ylabel("SSB noise figure (dB)")
    for ax, t in zip(axs, "abc"):
        letter(ax, "(%s)" % t)
    fig.subplots_adjust(hspace=0.50)
    return fig


def fig_rx_comp():
    c = rd("rx_compression.csv")
    P = summary()["rx_p1db"]
    fig, axs = plt.subplots(2, 1, figsize=(COL, 3.9), sharex=True)
    a = axs[0]
    x = np.array([-52, -22])
    a.plot(x, x + c.G_dB.iloc[0], color=GREY, lw=0.8, ls="--")
    a.plot(c.Pin_dBm, c.Pout_dBm, color=BLUE, marker="o")
    a.plot([P["IP1dB_dBm"]], [P["OP1dB_dBm"]], marker="D", color=ORANGE, ms=4.5, zorder=5)
    a.annotate("$P_{1dB}$: $%.1f$ dBm in,\n$%+.1f$ dBm out" % (P["IP1dB_dBm"], P["OP1dB_dBm"]), (P["IP1dB_dBm"], P["OP1dB_dBm"]),
               (-36.5, -15.5), fontsize=7, arrowprops=dict(arrowstyle="-", lw=0.5, color=GREY))
    a.text(-47.5, -12.0, "linear", color=GREY, fontsize=7, ha="right")
    a.set_ylabel("Output power (dBm)")
    a.set_ylim(-22, 10)
    a = axs[1]
    a.plot(c.Pin_dBm, c.G_dB, color=BLUE, marker="o")
    a.set_ylabel("Conversion gain (dB)")
    a.set_xlabel("RF input power (dBm)")
    a.set_ylim(24.5, 32)
    a.set_xlim(-52, -18)
    spec(a, 30, "spec 30 dB", x=-51.5, ha="left", va="top")
    a.axvline(-30, color=LIGHT, lw=0.8, zorder=0)
    a.text(-30.4, 24.8, "spec $-30$ dBm", color=GREY, fontsize=7, ha="right")
    for ax, t in zip(axs, "ab"):
        letter(ax, "(%s)" % t)
    fig.subplots_adjust(hspace=0.2)
    return fig


def fig_rx_tuning():
    v = rd("rx_tuning_sweep.csv")
    fig, axs = plt.subplots(3, 1, figsize=(COL, 4.6), sharex=True)
    a = axs[0]
    a.plot(v.f0_GHz, v.Gp_10M, color=BLUE, marker="o")
    a.set_ylim(28, 32.5)
    a.set_ylabel("Conv. gain (dB)")
    spec(a, 30, "spec 30 dB", x=63.25, va="top")
    a = axs[1]
    a.plot(v.f0_GHz, v.NF_10M, color=BLUE, marker="o")
    a.set_ylim(5, 8.6)
    a.set_ylabel("SSB NF (dB)")
    spec(a, 8, "spec 8 dB", x=63.25, va="top")
    a = axs[2]
    a.plot(v.f0_GHz, v.PN_1M, color=BLUE, marker="o")
    a.set_ylim(-97, -88)
    a.set_ylabel("PN at 1 MHz\n(dBc/Hz)")
    spec(a, -90, "spec $-90$ dBc/Hz", x=63.25, va="bottom")
    a.set_xlabel("LO frequency (GHz)")
    a.set_xlim(57, 63.3)
    for ax, t in zip(axs, "abc"):
        letter(ax, "(%s)" % t)
    fig.subplots_adjust(hspace=0.25)
    return fig


GROUPS = [
    ("50 $\\Omega$ source", ["PIN"]),
    ("LNA", ["RQ", "RG1", "RG2", "M1", "M2", "MBL", "RBBL", "RB1", "XLG", "XLSH", "XLD", "XLS", "RCIN", "RCOUT", "XTM"]),
    ("Mixer core", ["MRF", "MS1", "MS2", "RL1", "RL2", "RGRF", "RGS1", "RGS2", "MB0", "RB0", "RBG", "XC1", "XC2", "XTLO1", "XTLO2"]),
    ("Baseband", ["M11", "M12", "MP11", "MP12", "RC11", "RC12", "RG11", "RG12", "MT0", "MT1", "RT0", "M21", "M22", "MP21", "MP22",
                  "RC1", "RC2", "RG21", "RG22", "MT2", "XTB1", "XTB2", "XTB3", "XTB4", "XTO1", "XTO2", "POUT"]),
    ("VCO and buffer", ["MX1", "MX2", "MP0", "MP1", "RREF", "RF", "XCF", "MV1", "MV2", "RV1", "RV2", "XLA", "XLB", "MBF1", "MBF2",
                        "MCF1", "MCF2", "RGB1", "RGB2", "RGC1", "RGC2", "XLO1", "XLO2", "RBD1", "RBD2", "XTV1", "XTV2", "RGX1", "RGX2"]),
]


def noise_groups():
    n = rd("rx_noise_contributors.csv").set_index("source").iloc[:, 0]
    out, used = [], set()
    for name, members in GROUPS:
        v = sum(n.get(m, 0.0) for m in members)
        used.update(m for m in members if m in n.index)
        out.append((name, 100 * v))
    rest = 100 * n[[i for i in n.index if i not in used]].sum()
    return out, rest


def power_blocks():
    op = pd.read_csv(os.path.join(DATA, "rx_operating_points.csv"), index_col=0)
    i = lambda k: abs(op.loc[k, "ids"]) * 1e3
    return [("LNA", i("M1") + i("MBL")), ("Mixer core", i("MRF") + i("MB0")), ("Gain stage", i("MT1")),
            ("Output stage", i("MT2")), ("VCO", i("MP1") + i("MP0")), ("LO buffer", i("MBF1") + i("MBF2")),
            ("Bias reference", i("MT0"))]


def fig_budget():
    ng, rest = noise_groups()
    pw = power_blocks()
    fig, axs = plt.subplots(2, 1, figsize=(COL, 3.9), gridspec_kw=dict(height_ratios=[5, 7]))
    a = axs[0]
    names, vals = [x[0] for x in ng][::-1], [x[1] for x in ng][::-1]
    a.barh(names, vals, color=[BLUE] * (len(vals) - 1) + [LIGHT], height=0.62)
    for y, v in enumerate(vals):
        a.text(v + 0.8, y, "%.1f%%" % v, va="center", fontsize=7)
    a.set_xlim(0, 60)
    a.set_xlabel("Share of output noise power at 100 MHz IF (%)")
    a = axs[1]
    names, vals = [x[0] for x in pw][::-1], [x[1] for x in pw][::-1]
    a.barh(names, vals, color=BLUE, height=0.62)
    for y, v in enumerate(vals):
        a.text(v + 0.3, y, "%.2f mA" % v, va="center", fontsize=7)
    a.set_xlim(0, 22)
    a.set_xlabel("Supply current (mA), total %.1f mA at 1.2 V" % sum(vals))
    for ax, t in zip(axs, "ab"):
        ax.tick_params(axis="y", length=0)
        letter(ax, "(%s)" % t, dx=-0.75)
    fig.subplots_adjust(hspace=0.62, left=0.50, right=0.88)
    return fig


def fig_lo_wave():
    w = rd("rx_lo_waveforms.csv")
    t = (w.t_s - w.t_s.iloc[0]) * 1e12
    fig, ax = plt.subplots(figsize=(COL, 2.5))
    ax.plot(t, w.sw_gate_p, color=BLUE)
    ax.plot(t, w.sw_gate_n, color=BLUE, ls="--", lw=1.0)
    ax.plot(t, w.sw_source, color=GREY)
    ax.plot(t, w.sw_gate_p - w.sw_source, color=ORANGE)
    te = float(t.iloc[-1])
    ax.set_xlim(0, te * 1.33)
    ax.set_ylim(0, 1.9)
    lab = lambda y, s, c: ax.text(te * 1.02, y, s, color=c, fontsize=7, va="center")
    lab(float(w.sw_gate_p.iloc[-1]) + 0.06, "switch gate (+)", BLUE)
    lab(float(w.sw_gate_n.iloc[-1]) - 0.06, "switch gate ($-$)", BLUE)
    lab(float(w.sw_source.iloc[-1]) - 0.05, "common source", GREY)
    lab(float((w.sw_gate_p - w.sw_source).iloc[-1]) + 0.0, r"$V_{GS}$ of switch", ORANGE)
    ax.plot([0, te], [1.2, 1.2], color=GREY, lw=0.8, ls=(0, (4, 2)))
    lab(1.2, "1.2 V limit", GREY)
    ax.set_xlabel("Time (ps)")
    ax.set_ylabel("Voltage (V)")
    return fig


# ------------------------------------------------------------------ floorplan
def fig_floorplan():
    fig, ax = plt.subplots(figsize=(PAGE * 1.3, 5.45 * 1.3))
    M6, BLK, PAD = "#c98a1b", "#dfe6ee", "#bdbdbd"

    def box(x0, y0, x1, y1, text, fc=BLK, fs=7, ec=DARK, **kw):
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=fc, ec=ec, lw=0.6, zorder=3))
        if text:
            ax.text((x0 + x1) / 2, (y0 + y1) / 2, text, ha="center", va="center", fontsize=fs, zorder=4, **kw)

    def line(pts, lw=2.0, color=M6):
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color=color, lw=lw, solid_capstyle="butt", solid_joinstyle="miter", zorder=2)

    def tag(x, y, s, ha="left", va="center", **kw):
        ax.text(x, y, s, fontsize=7, ha=ha, va=va, zorder=5, **kw)

    def gnd(x, y):
        ax.plot([x - 9, x + 9], [y, y], color=DARK, lw=1.0, zorder=4)
        ax.plot([x - 5, x + 5], [y - 5, y - 5], color=DARK, lw=1.0, zorder=4)
        ax.plot([x - 2, x + 2], [y - 10, y - 10], color=DARK, lw=1.0, zorder=4)

    # chip outline and rails
    ax.add_patch(Rectangle((0, 0), 1090, 960, fc="none", ec=DARK, lw=0.9))
    box(140, 889, 900, 915, "VDD rail (M5, bypassed to the M1 ground plane)", fc="#f1e3c6", fs=7)
    # pads
    for y, s in ((660, "G"), (560, "S"), (460, "G")):
        box(25, y - 38, 101, y + 38, s, fc=PAD)
    tag(63, 708, "RF in\n(GSG)", ha="center", va="bottom")
    for y, s in ((720, "G"), (620, "S+"), (520, "S$-$"), (420, "G")):
        box(985, y - 38, 1061, y + 38, s, fc=PAD)
    tag(1023, 768, "IF out\n(GSSG)", ha="center", va="bottom")
    for x, s in ((240, "VDD"), (350, "GND"), (900, "$V_{ctrl}$"), (1010, "GND")):
        box(x - 38, 20, x + 38, 96, s, fc=PAD)
    # ---- LNA
    line([(101, 560), (150, 560)])
    line([(135, 560), (135, 320)])
    gnd(135, 318)
    tag(142, 430, "XLSH\n240 $\\mu$m", ha="left")
    box(150, 548, 172, 572, "", fc="white")
    tag(161, 592, "$C_{IN}$", ha="center", va="bottom")
    line([(172, 560), (407, 560)])
    tag(290, 568, "XLG  235 $\\mu$m", ha="center", va="bottom")
    box(407, 535, 457, 585, "LNA\ncore")
    line([(432, 535), (432, 454)])
    gnd(432, 452)
    tag(425, 494, "XLS\n81 $\\mu$m", ha="right")
    line([(432, 585), (432, 889)])
    tag(440, 740, "XLD\n304 $\\mu$m", ha="left")
    box(457, 548, 479, 572, "", fc="white")
    tag(468, 592, "$C_{OUT}$", ha="center", va="bottom")
    line([(479, 560), (539, 560)])
    tag(509, 548, "XTM\n60 $\\mu$m", ha="center", va="top")
    # ---- mixer and baseband
    box(539, 535, 607, 585, "Mixer\ncore")
    line([(607, 572), (657, 572)])
    line([(607, 548), (657, 548)])
    tag(632, 590, "XTB1/2\n50 $\\mu$m", ha="center", va="bottom")
    box(657, 528, 717, 592, "Gain\nstage")
    line([(717, 572), (777, 572)])
    line([(717, 548), (777, 548)])
    tag(747, 590, "XTB3/4\n60 $\\mu$m", ha="center", va="bottom")
    box(777, 518, 885, 602, "Output\nstage")
    line([(885, 585), (935, 585), (935, 620), (985, 620)])
    line([(885, 535), (935, 535), (935, 520), (985, 520)])
    tag(935, 632, "XTO1/2\n100 $\\mu$m", ha="center", va="bottom")
    # ---- LO chain
    line([(562, 535), (562, 455)])
    line([(584, 535), (584, 455)])
    tag(592, 497, "XTLO1/2\n80 $\\mu$m", ha="left")
    box(523, 425, 623, 455, "LO buffer")
    line([(562, 425), (562, 385)])
    line([(584, 425), (584, 385)])
    tag(554, 405, "XTV1/2\n40 $\\mu$m", ha="right")
    box(521, 345, 625, 385, "VCO core")
    line([(556, 345), (556, 173), (590, 173), (590, 345)])
    tag(548, 262, "XLA/B\n172 $\\mu$m", ha="right")
    box(543, 138, 603, 168, "tail", fs=7)
    line([(573, 168), (573, 173)], lw=1.2)
    # buffer load stubs to VDD islands
    line([(523, 440), (463, 440), (463, 90)])
    line([(623, 440), (683, 440), (683, 90)])
    tag(456, 250, "XLO1\n410 $\\mu$m", ha="right")
    tag(690, 380, "XLO2\n410 $\\mu$m", ha="left")
    box(433, 62, 493, 90, "VDD", fc="#f1e3c6", fs=7)
    box(653, 62, 713, 90, "VDD", fc="#f1e3c6", fs=7)
    # bias filter capacitor
    box(725, 110, 875, 260, "MIM filter cap\n150 $\\times$ 150 $\\mu$m\n(23 pF)", fc="#e9edf2", fs=7)
    line([(603, 153), (725, 153)], lw=0.8, color=DARK)
    line([(900, 96), (900, 300), (615, 300), (615, 345)], lw=0.8, color=DARK)
    tag(800, 308, "$V_{ctrl}$ (DC, lower metal)", ha="center", va="bottom")
    # scale bar and legend
    ax.plot([60, 260], [935, 935], color=DARK, lw=1.2)
    ax.text(160, 941, "200 $\\mu$m", ha="center", va="bottom", fontsize=7)
    ax.plot([560, 610], [935, 935], color=M6, lw=2.0)
    ax.text(620, 935, "M6 microstrip, W = 6 $\\mu$m, over M1 ground", fontsize=7, va="center")
    ax.set_xlim(-10, 1100)
    ax.set_ylim(-10, 970)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig


FIGURES = {
    "fig_device": fig_device, "fig_varactor": fig_varactor, "fig_lna": fig_lna, "fig_lna_stab": fig_lna_stab,
    "fig_vco": fig_vco, "fig_mixer": fig_mixer, "fig_rx_freq": fig_rx_freq, "fig_rx_comp": fig_rx_comp,
    "fig_rx_tuning": fig_rx_tuning, "fig_budget": fig_budget, "fig_lo_wave": fig_lo_wave, "fig_floorplan": fig_floorplan,
}

if __name__ == "__main__":
    style()
    os.makedirs(FIGS, exist_ok=True)
    for name, fn in FIGURES.items():
        f = fn()
        f.savefig(os.path.join(FIGS, name + ".png"))
        plt.close(f)
        print("saved", name)
