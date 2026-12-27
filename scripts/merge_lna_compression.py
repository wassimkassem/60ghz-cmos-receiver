"""Extend the LNA compression curve past its 1-dB point.

lnab2.scs is lnab.scs with the power list changed to -12 ... +4 dBm. This script reads its results and
merges them into data/lna_compression.csv (run it after parse_final.py).

Usage: python merge_lna_compression.py <dir holding lnab2.raw> <data dir>
"""
import json, os, sys
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spectre_psf import blocks, readpsf

d, out = sys.argv[1], sys.argv[2]
old = pd.read_csv(f"{out}/lna_compression.csv")
av0 = old.Av.iloc[0]
rows = []
for k, pr in enumerate([-12, -10, -8, -6, -4, -2, 0, 2, 4]):
    fd = blocks(f"{d}/lnab2.raw/swp-{k:03d}_pssl.fd.pss")
    i1 = int(np.argmin(abs(fd.freq - 60e9)))
    td = readpsf(f"{d}/lnab2.raw/swp-{k:03d}_pssl.td.pss")
    vinc = np.sqrt(2 * 50 * 1e-3 * 10 ** (pr / 10))
    rows.append(dict(Pin_dBm=pr, Vinc_mVpk=vinc * 1e3, Vgate_mVpk=abs(fd.grf[i1]) * 1e3, Av=abs(fd.grf[i1]) / vinc,
                     lno_max_V=td["lno"].max(), m2_vdg_max=(td["lno"] - 1.2).max(), m1_vgd_max=(td["gi1"] - td["d1"]).max()))
new = pd.DataFrame(rows)
new["compression_dB"] = 20 * np.log10(new.Av / av0)
m = pd.concat([old[old.Pin_dBm < -12], new[old.columns]], ignore_index=True)
m.to_csv(f"{out}/lna_compression.csv", index=False)
ip = float(np.interp(-1, m.compression_dB.values[::-1], m.Pin_dBm.values[::-1]))
S = json.load(open(f"{out}/summary.json"))
S["lna"]["IP1dB_dBm"] = ip
json.dump(S, open(f"{out}/summary.json", "w"), indent=1)
print("LNA input P1dB = %.2f dBm" % ip)
