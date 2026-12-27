"""Minimal readers for Spectre PSF-ASCII result files (written with `-format psfascii`)."""
import re
import numpy as np
import pandas as pd


def blocks(fn, key="freq"):
    """Swept complex/real results (sp, ac, pac, pss fd) -> DataFrame, one row per sweep point."""
    val = open(fn).read().split("\nVALUE\n", 1)[1]
    out = []
    for blk in re.split(r'\n?"%s" ' % re.escape(key), val):
        if not blk.strip():
            continue
        dd = {"freq": float(blk.split()[0])}
        for n, a, b in re.findall(r'"([\w:.]+)" \(([-+0-9.eE]+) ([-+0-9.eE]+)\)', blk):
            dd[n] = complex(float(a), float(b))
        for n, a in re.findall(r'\n"([\w:.]+)" ([-+0-9.eE]+)(?=\n|$)', blk):
            dd[n] = float(a)
        out.append(dd)
    return pd.DataFrame(out)


def readpsf(fn):
    """Real-valued waveforms (tran, pss td) -> dict of arrays."""
    sig, inval = {}, False
    for line in open(fn):
        if line.startswith("VALUE"):
            inval = True
            continue
        if inval:
            m = re.match(r'"([^"]+)"\s+([-+0-9.eE]+)', line)
            if m:
                sig.setdefault(m.group(1), []).append(float(m.group(2)))
    return {k: np.array(v) for k, v in sig.items()}


def dcvals(fn):
    """DC node voltages / branch currents -> dict."""
    return {a: float(v) for a, v in re.findall(r'"([\w:.]+)" "[VI]" ([-+0-9.eE]+)', open(fn).read())}


def oppoint(fn, model="bsim4"):
    """Device operating-point table from a `dc oppoint=rawfile` .info file -> DataFrame indexed by instance."""
    txt = open(fn).read()
    head, val = txt.split("\nVALUE\n", 1)
    st = head.split('"%s" STRUCT(' % model, 1)[1]
    names, depth = [], 0
    for line in st.split("\n"):
        m = re.match(r'^"(\w+)" FLOAT DOUBLE PROP\($', line)
        if m and depth == 0:
            names.append(m.group(1))
            depth = 1
        elif line.strip() == ")" and depth == 1:
            depth = 0
        elif line.startswith(") PROP(") or (line.strip() == ")" and depth == 0 and names):
            break
    rows = {}
    for inst, body in re.findall(r'"([\w.]+)" "%s" \(\n([^)]*)\)' % model, val):
        v = [float(x) for x in body.split()]
        rows[inst] = dict(zip(names, v))
    return pd.DataFrame(rows).T


def pnoise_curve(fn, key="freq"):
    """pnoise total output noise and NF (if present) vs frequency."""
    val = open(fn).read().split("\nVALUE\n", 1)[1]
    f = np.array([float(x) for x in re.findall(r'"%s" ([-+0-9.eE]+)' % re.escape(key), val)])
    out = np.array([float(x) for x in re.findall(r'\n"out" ([-+0-9.eE]+)', val)])
    nf = np.array([float(x) for x in re.findall(r'\n"NF" ([-+0-9.eE]+)', val)])
    return f, out, nf, val


def pnoise_contrib(val, f, f_pick, key="freq"):
    """Per-instance share of output noise power at the sweep point nearest f_pick."""
    blk = val.split('"%s" ' % key)[1:]
    b = blk[int(np.argmin(abs(f - f_pick)))]
    con = {nm: float(body.split()[-1]) for nm, body in re.findall(r'"([\w.]+)" \(\s*([^)]*)\)', b)}
    tot = sum(con.values())
    return {k: v / tot for k, v in con.items()}


def lsfit(t, x, f, t0, t1, n=40000):
    """Least-squares amplitude of a tone at f in x(t) over [t0, t1] (with a DC term)."""
    tu = np.linspace(t0, t1, n)
    xu = np.interp(tu, t, x)
    M = np.c_[np.cos(2 * np.pi * f * tu), np.sin(2 * np.pi * f * tu), np.ones(n)]
    c = np.linalg.lstsq(M, xu, rcond=None)[0]
    return float(np.hypot(c[0], c[1])), float(np.sum((xu - M @ c) ** 2))


def fit_tone(t, x, f0, t0, t1, span=40e6):
    """Tone amplitude with the frequency refined around f0 by minimum residual."""
    fs = np.linspace(f0 - span, f0 + span, 81)
    r = [lsfit(t, x, f, t0, t1, 8000)[1] for f in fs]
    f = fs[int(np.argmin(r))]
    return lsfit(t, x, f, t0, t1)[0], f


def osc_freq(t, d, t0):
    """Oscillation frequency from rising zero crossings of d(t) after t0."""
    m = t > t0
    dd, tt = d[m], t[m]
    zc = np.where((dd[:-1] < 0) & (dd[1:] >= 0))[0]
    tz = tt[zc] - dd[zc] * (tt[zc + 1] - tt[zc]) / (dd[zc + 1] - dd[zc])
    return (len(tz) - 1) / (tz[-1] - tz[0])
