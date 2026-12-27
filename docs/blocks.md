# Block-level design

Each block with its circuit, the hand analysis behind it, and its simulated results. All simulations use
the final netlist, in which every inductor and interconnect is a line model. Block testbenches are cut
from that netlist, so devices and lines are identical to those in the receiver.

## Technology

### Active device

<p align="center"><img src="../figures/fig_device.png" width="900" alt="NMOS characterization"></p>

A 10 µm / 100 nm NMOS at V<sub>DS</sub> = 1 V:

| Quantity | Value |
|---|---|
| Peak f<sub>T</sub> | 157 GHz |
| Peak g<sub>m</sub>/W | 1.18 mS/µm, near 0.37 to 0.43 mA/µm |
| C<sub>gs</sub>/W, C<sub>gd</sub>/W | 0.84 to 0.88 fF/µm, 0.26 to 0.28 fF/µm |
| Peak f<sub>max</sub> with R<sub>g</sub> = 10 Ω | 411 GHz |
| Maximum stable gain at 60 GHz | 10.8 dB |
| NF<sub>min</sub> at 60 GHz | 0.45 dB minimum, at 0.11 to 0.15 mA/µm |

The model has no gate resistance, and without one Mason's gain is unphysical. A series gate resistor of
100 Ω·µm / W is therefore added to every transistor that carries RF or LO signal. f<sub>max</sub> is very
sensitive to this choice (1833 GHz at 0.5 Ω down to 410 GHz at 10 Ω for the 10 µm device).

Consequences for the design:

- The device is conditionally stable (K < 1) at every bias and C<sub>gd</sub>/C<sub>gs</sub> is about 0.3,
  so every RF gain stage is a cascode.
- The LNA is biased at 0.17 mA/µm, near the noise optimum. The mixer transconductor is at 0.29 mA/µm,
  toward peak g<sub>m</sub>.
- The model is optimistic on noise (channel-noise factor 0.24, almost no flicker), so margin is kept on
  noise figure and phase noise.

### Transmission lines

<p align="center"><img src="img/microstrip_stack.png" width="430" alt="Microstrip cross-section"></p>

Top metal (M6, 4 µm thick) over an M1 ground plane, 13.73 µm of oxide between them. Parameters at 60 GHz
from the 2D field solve in [`scripts/tline_solver.py`](../scripts/tline_solver.py):

| Width (µm) | Z<sub>0</sub> (Ω) | L (nH/m) | C (pF/m) | R (Ω/m) | Loss (dB/mm) | Line Q |
|---|---|---|---|---|---|---|
| 4 | 83.1 | 528.7 | 76.5 | 7709 | 0.40 | 25.9 |
| **6** | **76.4** | **484.5** | **83.0** | **6405** | **0.36** | **28.5** |
| 10 | 66.6 | 420.9 | 95.0 | 4967 | 0.32 | 31.9 |
| 16 | 56.4 | 356.5 | 112.1 | 3860 | 0.30 | 34.8 |

The 6 µm line is used everywhere. Each line in the netlist is a 6-section RLC ladder.

| Line | Role | Length (µm) | Equivalent inductance (pH) | Q |
|---|---|---|---|---|
| Input shunt stub | shorted stub to ground | 240 | 131 | 25.2 |
| LNA gate line | series line | 235 | 114 | |
| LNA source stub | shorted stub to ground | 81 | 39.7 | 28.2 |
| LNA load stub | shorted stub to supply | 304 | 180 | 23.1 |
| VCO tank stubs (two) | shorted stubs to tail node | 172 | 88.4 | 26.9 |
| LO buffer load stubs (two) | shorted stubs to supply | 410 | 302 | 18.3 |
| Interconnects | LNA to mixer 60, VCO to buffer 40, buffer to switches 80, baseband 50 and 60, output 100 | | | |

### Varactor and capacitors

<p align="center"><img src="../figures/fig_varactor.png" width="620" alt="Varactor C-V and Q"></p>

- MOS varactor, 40 µm / 100 nm with an 11.5 Ω series resistor: 46.5 fF to 28.0 fF over 0 to 1 V (ratio
  1.66), Q of 4.8 at high capacitance and 8.1 at low capacitance, at 60 GHz.
- RF coupling capacitors carry a Q of 10 as a series resistor. The kit MIM capacitor (1.08 fF/µm²,
  lossless in the model) is used only at baseband and bias nodes: 313 fF and 23.2 pF.

## Low-noise amplifier

<p align="center"><img src="img/schematic_lna.png" width="460" alt="LNA schematic"></p>

Inductively degenerated cascode. M<sub>1</sub> and M<sub>2</sub> are 24 µm wide at 4.11 mA.

**Input match.** Looking into the gate, the degenerated device is a series RC:

$$Z_g \approx R_g + \frac{g_m L_s}{C_{in}} + j\left(\omega L_s - \frac{1}{\omega C_{in}}\right)$$

With g<sub>m</sub> = 25.2 mS and the 39.7 pH source stub, the real part is predicted between 40 and 54 Ω.
De-embedding six simulated S11 runs gives Z<sub>g</sub> = 44.2 − j73.5 Ω at 60 GHz, the same to 0.4 Ω in
all six. A real series line cannot resonate this (see
[design notes, section 2.1](design-notes.md#21-a-series-gate-line-cannot-match-this-lna)), so the match
is a 235 µm series line plus a 240 µm shorted shunt stub at the pad.

**Gain.** A lossless match delivers the available power to Re{Z<sub>g</sub>}, so the drain current per
unit incident voltage is

$$G_m = \frac{g_m}{\omega C_{in}}\cdot\frac{1}{\sqrt{R_s\,\mathrm{Re}\{Z_g\}}} = 47.4\ \mathrm{mS}$$

The load is the 304 µm stub resonating the node, in parallel with the de-Q resistor R<sub>Q</sub> = 270 Ω,
for 166 Ω in total. Three factors reduce the ideal G<sub>m</sub>R<sub>L</sub> = 7.85: matching-line loss
(0.955), current lost at the cascode node (0.93) and the capacitive division into the mixer gate (0.84).
Predicted voltage gain: 5.83 (15.3 dB).

**Noise.** Contributions to F − 1: load 0.215, gate resistance 0.083, channel 0.054, shunt stub 0.040,
gate line 0.030, input capacitor 0.011. Total F = 1.43, or 1.6 dB. The load term is the largest because
the LNA gain was lowered on purpose.

**Simulated.**

<p align="center"><img src="../figures/fig_lna.png" width="760" alt="LNA gain, S11 and noise figure"></p>

| Quantity | Simulated |
|---|---|
| Voltage gain into the mixer gate | 6.12 (15.7 dB) at 60 GHz, peak at 59.75 GHz |
| −3 dB band | 50.8 to 68.8 GHz |
| S11 at 60 GHz | −21.1 dB |
| Noise figure | 2.0 dB (0.05 dB above NF<sub>min</sub>), 1.99 to 2.04 dB from 57 to 64 GHz |
| Input 1 dB compression | −8.7 dBm, 21 dB above what the receiver needs |
| Stability, 1 to 110 GHz | K ≥ 14, \|Δ\| ≤ 0.94: unconditionally stable |

<p align="center"><img src="../figures/fig_lna_stab.png" width="430" alt="LNA stability factor"></p>

## Mixer and baseband amplifier

<p align="center"><img src="img/schematic_mixer_baseband.png" width="900" alt="Mixer, gain stage, output stage, bias reference"></p>

**Mixer core.** Single-balanced active mixer. The transconductor (12 µm, 3.45 mA, 13.4 mS) is driven from
the LNA. The 8 µm switches are DC-coupled to the buffer. Loads are 220 Ω with 313 fF capacitors that
remove LO ripple. For ideal switching,

$$A_{core} = \frac{2}{\pi}\,g_{m,RF}\,R_L = 1.87$$

Current lost in the 17.6 fF at the switches' common source against the 8.5 mS of the on switch (factor
0.79) brings this to 1.47. The rest of the gap to simulation is incomplete switching with a sinusoidal LO
of about 0.45 V on switches with 0.16 V of overdrive.

**Baseband.** Two differential stages with PMOS loads whose gates are fed from the outputs through
resistors. For differential signals the PMOS gates are a virtual ground, so the stage has full gain. For
the common mode each PMOS is diode-connected, which sets the output level with no common-mode feedback
loop and allows DC coupling from the mixer to the output.

$$A = \frac{g_{m,n}}{g_{ds,n} + g_{ds,p} + 1/R_C + 1/R_{load}}$$

First stage: 11.7 mS into 372 Ω, gain 4.36. Second stage: 51.7 mS into 33.7 Ω (including the 100 Ω load),
gain 1.74.

**Bandwidth.** Mixer output node 2.05 GHz, first-stage output 3.7 GHz, about 1.8 GHz combined.

**Simulated** (ideal LO of 0.42 V per side, the amplitude found in the receiver):

<p align="center"><img src="../figures/fig_mixer.png" width="760" alt="Mixer conversion gain and noise"></p>

| Quantity | Simulated |
|---|---|
| Voltage conversion gain, gate to 100 Ω output | 7.68 (17.7 dB): core 1.01, gain stage 4.38, output stage 1.74 |
| −3 dB IF bandwidth | 1.63 GHz |
| SSB noise figure (50 Ω at the gate) | 11.6 dB, 3.06 nV/√Hz at the gate |
| 1 dB compression | 77.6 mV at the gate, +1.3 dBm at the output |
| Compression by stage at that point | output stage 0.66 dB, gain stage 0.22 dB, core 0.13 dB |

## Voltage-controlled oscillator

<p align="center"><img src="img/schematic_vco_buffer.png" width="900" alt="VCO, LO buffer and tail bias"></p>

NMOS cross-coupled pair (12 µm) with a PMOS tail source (60 µm, 2.29 mA) at the common point of the two
tank stubs. The tail bias is filtered by 3 MΩ and 23 pF, which removes the reference branch's noise from
the tail current.

**Frequency.** Each 172 µm stub is 88.4 pH, so 60.07 GHz needs 79.4 fF per side. The small-signal budget
(varactor 34.5 fF, cross-coupled pair 23.8 fF, buffer gate and line 10.9 fF) is 69.2 fF, which predicts
64.4 GHz. The oscillator runs 7% lower because over a 0.7 V swing the varactor and device capacitances
average to a larger value than their small-signal values.

**Start-up and amplitude.** Tank Q is 9.0 (stub 26.9, varactor branch 6.5, gate resistance 22.7), so
R<sub>p</sub> = 299 Ω per side and the small-signal loop gain is 2.9. For a fully switched tail the
differential amplitude is (4/π)·I·R<sub>p</sub> = 0.87 V.

**Phase noise.** Leeson's expression with the simulated tank power (0.44 mW) and Q = 9.0 gives
−96.7 dBc/Hz at 1 MHz for F = 1. The simulated −92.7 dBc/Hz corresponds to an excess noise factor of
4.0 dB.

**Simulated** (inside the complete receiver, buffer and its real load attached):

<p align="center"><img src="../figures/fig_vco.png" width="760" alt="VCO tuning curve and amplitudes"></p>

| Quantity | Simulated |
|---|---|
| Tuning range, 0 to 1.0 V | 57.36 to 62.98 GHz (9.3%) |
| Tank amplitude (differential, peak) | 0.61 to 0.84 V |
| Drive at the mixer switch gates | 0.66 to 1.04 V |
| Phase noise at 60.07 GHz | −92.7 dBc/Hz at 1 MHz, −113.7 dBc/Hz at 10 MHz |
| Phase noise at 1 MHz over the range | −92.5 to −95.1 dBc/Hz |

Below about 300 kHz the simulated slope is steeper than 30 dB/decade. In simulation that is the 3 MΩ
bias-filter resistor modulating the tail current. With the model's flicker noise absent, this region is
not a prediction of real close-in phase noise.

## LO buffer

Each side is a 6.5 µm cascode, its gate DC-coupled to the tank, with a 410 µm stub (302 pH) to the supply
as its load. It isolates the tank from the mixer and sets the switch drive.

The load is damped by two 600 Ω resistors, each from an output to the supply. This is the fix for the
common-mode resonance described in
[design notes, section 2.2](design-notes.md#22-receiver-gain-changed-by-9-db-with-one-stub-length).

**Swing.** The small-signal gain does not apply, because the 0.36 V input exceeds the overdrive. The output
is set by the fundamental of the drain current, about 1.3 times the bias current: 0.9 mA × 466 Ω = 0.42 V
per side, which is what simulation gives.

<p align="center"><img src="../figures/fig_lo_wave.png" width="560" alt="LO waveforms at the mixer switches"></p>
