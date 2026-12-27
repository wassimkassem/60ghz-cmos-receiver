# Reproducing the results

## Without a simulator

The data tables in [`data/`](../data) are the parsed simulator output. Everything downstream of them runs
with Python alone.

```bash
pip install -r requirements.txt
python scripts/tline_solver.py data          # microstrip parameters against width (about 30 s)
python scripts/make_figures.py data figures  # all data figures
cd report && pdflatex main.tex && pdflatex main.tex && pdflatex main.tex
```

`main.tex` uses the IEEEtran class if it is installed and an equivalent two-column layout otherwise. The
PDF in this repository was built with the fallback layout.

## With Spectre

You need Cadence Spectre (23.1 was used) and the 90 nm reference kit. The kit is not distributed here.

1. Point the netlists at the kit. Every netlist starts with

   ```
   include "PDK_ROOT/refPDK/hspice/reference_models.inc"
   ```

   Replace `PDK_ROOT` with the kit's location:

   ```bash
   sed -i 's|PDK_ROOT|/path/to/kit|' netlists/*.scs
   ```

   The netlists use the model names `N` and `P` and the MIM subcircuit `cmim_2t`.

2. Run everything (about 15 minutes):

   ```bash
   cd netlists && ./run_all.sh
   ```

   This builds the analysis netlists from `rx_final3.scs`, runs the eight Spectre jobs and packs the
   results into `final_results.tar.gz`. For the extended LNA compression sweep, also run

   ```bash
   spectre -format psfascii lnab2.scs -raw lnab2.raw
   ```

3. Parse the results into tables:

   ```bash
   mkdir results && tar xzf netlists/final_results.tar.gz -C results
   python scripts/parse_final.py results data
   python scripts/merge_lna_compression.py results data   # needs lnab2.raw in the same folder
   ```

4. Rebuild the figures and the report as in the first section.

## Simulation setup

| Result | Analysis |
|---|---|
| Operating points, currents | DC |
| Input match | S-parameter, 40 to 80 GHz |
| Oscillation frequency, amplitudes, waveforms | Autonomous periodic steady state on the tank nodes, 10 harmonics |
| Conversion gain | Periodic AC, both sidebands, the port's incident amplitude as reference |
| Noise figure | Periodic noise, output at the 100 Ω port, reference sideband 1 |
| Phase noise | Periodic noise, output across the tank |
| Compression | Transient, 11 input powers, least-squares fit of the IF tone |
| Tuning sweep | The periodic analyses repeated at 11 control voltages |

Power gain is defined from the 50 Ω source to the 100 Ω differential load:
G = ½·|V<sub>out</sub>/V<sub>inc</sub>|², with V<sub>inc</sub> the incident amplitude at the input port.
