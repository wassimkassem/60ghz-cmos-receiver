# 60 GHz Direct-Conversion Receiver Front-End in 90 nm CMOS

A complete mmWave receiver front-end designed at transistor level and verified in Cadence Spectre:
low-noise amplifier, active mixer, baseband amplifier, LC voltage-controlled oscillator and LO buffer,
running from a single 1.2 V supply. Every inductor and every interconnect is a microstrip line whose
parameters come from a field solve of the actual metal stack, and all of them are in every simulation.

**It meets every specification in simulation of the complete receiver, with the oscillator running.**

<p align="center"><img src="docs/img/architecture.png" width="430" alt="Receiver architecture with per-stage voltage gain"></p>

| Parameter | Specification | This design |
|---|---|---|
| Input match S11 (50 Ω) | < −15 dB | **−24.6 dB** at 60 GHz; < −15 dB from 54.5 to 67.5 GHz |
| Conversion gain | > 30 dB | **31.2 dB** |
| SSB noise figure | < 8 dB in band | **6.2 dB** (6.4 dB at the band edge) |
| −3 dB bandwidth | > 1 GHz | **1.55 GHz** IF, 3.1 GHz RF |
| Input 1 dB compression | > −30 dBm | **−28.7 dBm** (output +1.3 dBm) |
| VCO tuning range, buffer attached | > 7% | **57.4 to 63.0 GHz (9.3%)** |
| Phase noise at 1 MHz offset | < −90 dBc/Hz | **−92.7 dBc/Hz** |
| Largest junction voltage | ≤ 1.2 V | 1.12 V at the compression point |
| Supply | 1.2 V | 33.5 mA, **40.2 mW** |

Nominal point: LO = 60.07 GHz, control voltage 0.25 V.

**Full write-up:** [`report/60GHz_CMOS_Receiver_Report.pdf`](report/60GHz_CMOS_Receiver_Report.pdf) (11 pages, IEEE style).

## Results at a glance

**Complete receiver.** Input match, conversion gain in both sidebands, and single-sideband noise figure.

<p align="center"><img src="figures/fig_rx_freq.png" width="900" alt="Receiver S11, conversion gain and noise figure"></p>

**Compression.** Transient simulation of the whole receiver at eleven input powers. The small-signal gain
from the transient (31.02 dB) agrees with the periodic-AC result at the same IF (31.00 dB).

<p align="center"><img src="figures/fig_rx_comp.png" width="620" alt="Receiver compression"></p>

**Across the tuning range.** Gain, noise figure and phase noise at eleven control voltages.

<p align="center"><img src="figures/fig_rx_tuning.png" width="900" alt="Performance across the VCO tuning range"></p>

**Where the noise and the power go.**

<p align="center"><img src="figures/fig_budget.png" width="760" alt="Noise and supply-current breakdown"></p>

## Circuits

| LNA | VCO and LO buffer |
|---|---|
| <img src="docs/img/schematic_lna.png" width="380" alt="LNA schematic"> | <img src="docs/img/schematic_vco_buffer.png" width="520" alt="VCO and buffer schematic"> |

<p align="center"><img src="docs/img/schematic_mixer_baseband.png" width="900" alt="Mixer, gain stage, output stage and bias"></p>

- **LNA:** inductively degenerated cascode, 24 µm devices at 4.1 mA. 15.7 dB loaded gain, 2.0 dB noise
  figure, unconditionally stable from 1 to 110 GHz (K ≥ 14), input compression at −8.7 dBm.
- **Mixer and baseband:** single-balanced active mixer into two resistively self-biased differential
  stages. 17.7 dB conversion gain and 1.63 GHz bandwidth with an ideal LO.
- **VCO:** NMOS cross-coupled pair with a PMOS tail, microstrip tank and MOS varactors, 2.5 mA.
- **LO buffer:** differential cascode with shorted-stub loads and split common-mode damping.

Per-block design, hand analysis and results: [`docs/blocks.md`](docs/blocks.md).

## What is interesting in this design

1. **A common-mode resonance in the LO buffer, found and removed.** Receiver gain moved by 9 dB with small
   changes of one stub length. The cause was a regenerative common-mode resonance at the mixer switch
   gates, which a single differential damping resistor cannot see. Splitting it into two resistors to the
   supply damps both modes and removed the sensitivity.
2. **Gain placed by a compression identity.** For this receiver,
   (G − 30) + (IP1dB + 30) = OP1dB + 1, so the combined margin on the gain and linearity specifications
   is set by the output stage alone. That led to deliberately lowering the LNA gain and recovering it
   after the mixer, trading 0.6 dB of noise figure for 0.8 dB of output compression.
3. **A two-element line match instead of a series gate inductor.** The de-embedded gate impedance is
   44.2 − j73.5 Ω, and no series line length reaches 50 Ω from there (best case about −9 dB). A shunt
   shorted stub plus a shorter series line gives −24.6 dB and a DC return for the pad.
4. **Field-solved transmission lines.** A 2D quasi-static finite-difference solver
   ([`scripts/tline_solver.py`](scripts/tline_solver.py)) gives the line parameters for the real stack,
   including ground-plane loss: 76.4 Ω, 0.36 dB/mm, line Q of 28.5 at 60 GHz for the 6 µm line. Each line
   is a 6-section RLC ladder so it works in periodic steady state.
5. **Hand analysis checked against simulation** for every block
   ([table](docs/results.md#hand-analysis-against-simulation)): amplifier gains agree within 5%, and the
   places that do not agree are explained.

The reasoning, the dead ends and the debugging are in [`docs/design-notes.md`](docs/design-notes.md).

## Floorplan

Drawn to scale. Every thick line is a microstrip that exists in the netlist.

<p align="center"><img src="figures/fig_floorplan.png" width="640" alt="Floorplan"></p>

## Repository map

| Path | Contents |
|---|---|
| [`report/`](report) | The report (PDF) and its LaTeX source |
| [`docs/`](docs) | Design notes, per-block write-up, full results, limitations, how to reproduce |
| [`netlists/`](netlists) | Spectre netlist of the complete receiver, block and passive testbenches, run script |
| [`scripts/`](scripts) | PSF-ASCII result parser, microstrip field solver, figure builder |
| [`data/`](data) | Every number behind the report as CSV, plus `summary.json` |
| [`figures/`](figures) | All data figures (PNG, 400 dpi), regenerated by `scripts/make_figures.py` |

## Reproducing

The figures and tables can be rebuilt from the data in this repository with Python alone:

```bash
pip install -r requirements.txt
python scripts/tline_solver.py data          # microstrip parameters from the metal stack (about 30 s)
python scripts/make_figures.py data figures  # every data figure of the report
```

Re-running the simulations needs Spectre and the 90 nm reference kit, which is not distributed here.
See [`docs/reproduce.md`](docs/reproduce.md).

## Scope and limitations

This is a schematic-level design verified by simulation. It has not been laid out or fabricated.

- The line model is quasi-static (my own field solve), not a full-wave EM simulation.
- Pads, supply-rail impedance and coupling between lines are not modelled.
- Results are at the typical corner and 27 °C; no process, voltage or temperature sweep and no mismatch.
- The kit's device model is optimistic on noise and has almost no flicker noise, so close-in phase noise
  is model-limited.
- Conversion gain falls to 29.3 dB at the lowest LO frequency (57.4 GHz); it is above 30 dB from 58.4 to
  63.0 GHz.
- The margins are thin by design: 1.2 dB on gain and 1.3 dB on compression, tied together through the
  output stage.

Details: [`docs/limitations.md`](docs/limitations.md).

## Tools

Cadence Spectre 23.1 (DC, S-parameter, autonomous PSS, PAC, PNoise, transient), driven from netlists.
Python (NumPy, SciPy, pandas, Matplotlib) for the field solver, result parsing and figures. LaTeX with
CircuiTikZ for the report and schematics.

## Author

Wassim Kassem, M.S. Electrical Engineering, Columbia University.
[github.com/wassimkassem](https://github.com/wassimkassem) · [linkedin.com/in/wassimkassem](https://linkedin.com/in/wassimkassem)
