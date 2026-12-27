# Results

All numbers are from Spectre simulation of the final netlist
([`netlists/rx_final3.scs`](../netlists/rx_final3.scs)). The underlying tables are in [`data/`](../data).

## Specification compliance

Nominal point: LO = 60.07 GHz, control voltage 0.25 V, 1.2 V supply, typical corner, 27 °C.

| Parameter | Specification | Simulated | Margin |
|---|---|---|---|
| S11 at 60 GHz | < −15 dB | −24.6 dB | 9.6 dB |
| Conversion gain | > 30 dB | 31.24 dB | 1.2 dB |
| SSB noise figure | < 8 dB | 6.22 dB (6.39 dB at band edge) | 1.6 dB |
| −3 dB bandwidth | > 1 GHz | 1.55 GHz IF (3.1 GHz RF) | 0.55 GHz |
| Input 1 dB compression | > −30 dBm | −28.74 dBm | 1.3 dB |
| VCO tuning range | > 7% | 9.34% (57.36 to 62.98 GHz) | 2.3 points |
| Phase noise at 1 MHz | < −90 dBc/Hz | −92.7 dBc/Hz | 2.7 dB |
| Largest junction voltage | ≤ 1.2 V | 1.12 V at input P1dB | 0.08 V |
| Power | | 33.5 mA from 1.2 V, 40.2 mW | |

## Small-signal performance

<p align="center"><img src="../figures/fig_rx_freq.png" width="900" alt="Receiver S11, conversion gain, noise figure"></p>

- **Input match:** −24.6 dB at 60 GHz, below −15 dB from 54.5 to 67.5 GHz, worst case −18.8 dB from 57 to
  64 GHz.
- **Conversion gain** (periodic AC, incident amplitude as reference): 31.24 dB at 10 MHz IF, 30.87 dB at
  500 MHz, 29.87 dB at 1 GHz. The two sidebands differ by less than 0.1 dB.
- **Noise figure** (periodic noise, single sideband): 6.22 dB at low IF, 6.30 dB at 1 GHz, 6.39 dB at the
  band edge.

Stage voltage gains in the complete receiver: LNA 5.79, mixer core 1.17, gain stage 4.38, output stage
1.74. They total 34.25 dB of voltage gain, which is 31.24 dB of power gain from 50 Ω to 100 Ω.

## Compression

<p align="center"><img src="../figures/fig_rx_comp.png" width="620" alt="Receiver compression"></p>

Transient simulation of the complete receiver, oscillator running, with a 60.3 GHz tone at eleven power
levels. The 397 MHz IF tone is extracted by least-squares fit over seven cycles.

- Input 1 dB compression: **−28.7 dBm**, where the output is **+1.3 dBm**.
- Gain is down 0.74 dB at −30 dBm.
- Small-signal gain from the transient, 31.02 dB, against 31.00 dB from periodic AC at the same IF.

## Across the tuning range

<p align="center"><img src="../figures/fig_rx_tuning.png" width="900" alt="Gain, noise figure and phase noise across tuning"></p>

| V<sub>ctrl</sub> (V) | LO (GHz) | Gain (dB) | NF (dB) | IF bandwidth (GHz) | Phase noise at 1 MHz (dBc/Hz) | Switch drive (V, diff. peak) |
|---|---|---|---|---|---|---|
| 0.0 | 57.36 | 29.29 | 6.71 | 1.74 | −93.8 | 0.66 |
| 0.1 | 58.44 | 30.56 | 6.38 | 1.67 | −93.8 | 0.76 |
| 0.2 | 59.56 | 31.14 | 6.24 | 1.59 | −93.1 | 0.86 |
| 0.3 | 60.56 | 31.25 | 6.21 | 1.52 | −92.5 | 0.95 |
| 0.4 | 61.41 | 31.09 | 6.23 | 1.46 | −92.7 | 1.01 |
| 0.5 | 62.04 | 30.84 | 6.27 | 1.43 | −93.7 | 1.03 |
| 0.6 | 62.41 | 30.66 | 6.31 | 1.41 | −94.6 | 1.04 |
| 0.7 | 62.61 | 30.55 | 6.33 | 1.40 | −94.9 | 1.04 |
| 0.8 | 62.75 | 30.47 | 6.35 | 1.40 | −95.0 | 1.04 |
| 0.9 | 62.88 | 30.39 | 6.36 | 1.39 | −95.0 | 1.04 |
| 1.0 | 62.98 | 30.33 | 6.38 | 1.39 | −95.1 | 1.04 |

The gain is above 30 dB for LO frequencies from 58.4 to 63.0 GHz. At the lowest frequency it is 29.3 dB,
because the LO swing there has fallen to 0.66 V. The gain specification is read as applying at the 60 GHz
operating point, with the tuning-range requirement on the oscillator.

## Noise and power breakdown

<p align="center"><img src="../figures/fig_budget.png" width="760" alt="Noise and current breakdown"></p>

The source accounts for 47.8% of the output noise at 100 MHz IF, which includes both sidebands. Counting
one sideband as signal gives F = 1/0.239 = 4.18, the 6.2 dB above. Tables are in
[design notes, sections 4 and 5](design-notes.md#4-where-the-noise-comes-from).

## Reliability: junction voltages

Limit 1.2 V.

| Device and condition | Largest V<sub>GS</sub> or V<sub>GD</sub> (V) |
|---|---|
| Mixer switch, no RF, nominal control voltage | 1.05 |
| Mixer switch, no RF, worst control voltage (0.5 V) | 1.08 |
| Mixer switch, −30 dBm input | 1.11 |
| Mixer switch, at input P1dB | 1.12 |
| Mixer switch, −24 dBm input | 1.17 |
| VCO cross pair, worst control voltage (1.0 V) | 0.83 |
| Varactor gate to control voltage, worst case | 0.96 |
| Buffer cascode drain to gate, worst control voltage | 0.48 |
| LNA cascode drain to gate, −30 dBm input | 0.06 |

## Hand analysis against simulation

| Quantity | Analysis | Simulation |
|---|---|---|
| LNA Re{Z<sub>g</sub>} | 40 to 54 Ω | 44.2 Ω |
| LNA voltage gain | 5.83 | 5.79 (receiver), 6.12 (block) |
| LNA noise figure | 1.6 dB | 2.0 dB |
| LNA S11 at 60 GHz | < −40 dB | −21.1 dB |
| Mixer core gain | 1.47 | 1.17 (receiver), 1.01 (block) |
| Gain-stage gain | 4.36 | 4.38 |
| Output-stage gain | 1.74 | 1.74 |
| IF bandwidth | 1.8 GHz | 1.63 GHz (block) |
| VCO frequency at 0.25 V | 64.4 GHz | 60.07 GHz |
| VCO tuning range | 11.3% | 9.3% |
| VCO amplitude (differential) | 0.87 V | 0.72 V |
| Phase noise at 1 MHz | −96.7 dBc/Hz (F = 1) | −92.7 dBc/Hz |
| Buffer output per side | 0.42 V | 0.42 V |
| Receiver SSB noise figure | 6.4 dB | 6.2 dB |
| Receiver input P1dB | −27.5 dBm | −28.7 dBm |

Where they differ, and why:

- **Amplifier gains** agree within 5%.
- **Mixer core** is 20% below the estimate that includes only the source-node loss, consistent with
  incomplete switching.
- **VCO frequency and tuning.** The oscillator runs 7% lower and tunes less than the small-signal
  capacitance budget predicts. Over a 0.7 V swing the varactor and device capacitances average to a larger
  value with a smaller range.
- **Phase noise** corresponds to an excess noise factor of 4.0 dB in Leeson's expression.
- **LNA S11.** The prediction assumed the first LNA load. The final, shorter stub and lower load resistor
  shift the gate impedance slightly through the cascode's gate-drain capacitance. The input lines were not
  retuned because the match is still 6 dB inside the specification.
- **Receiver compression** predicted from the blocks is the mixer's 77.6 mV divided by the LNA gain,
  −27.5 dBm. The receiver is 1.2 dB worse. The block testbench has an ideal LO of fixed amplitude, whereas
  in the receiver the switch drive comes from the buffer. The difference is not broken down further.
