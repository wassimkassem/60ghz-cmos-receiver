# Scripts

| File | What it does |
|---|---|
| `tline_solver.py` | 2D quasi-static finite-difference solve of the microstrip cross-section. Gives inductance, capacitance, resistance (strip and ground plane), characteristic impedance, loss and Q against strip width. |
| `spectre_psf.py` | Reader for Spectre PSF-ASCII output: sweeps, DC values, operating points, noise curves and contributors, and a least-squares tone fit used for compression. |
| `parse_final.py` | Turns the raw simulator output of the final runs into the CSV tables and `summary.json` in `data/`. |
| `merge_lna_compression.py` | Merges the extended LNA power sweep into the LNA compression table. |
| `make_figures.py` | Builds every data figure of the report from `data/`. |

Usage is in [`docs/reproduce.md`](../docs/reproduce.md).
