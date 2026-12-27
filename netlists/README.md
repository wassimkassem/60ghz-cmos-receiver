# Netlists

Spectre netlists. Each starts with an `include` of the kit model file; replace `PDK_ROOT` with the kit's
location before running (see [`docs/reproduce.md`](../docs/reproduce.md)).

| File | What it is |
|---|---|
| `rx_final3.scs` | The complete receiver: LNA, mixer, baseband, VCO, LO buffer. Every inductor and interconnect is a 6-section RLC line ladder (subcircuit `mline`). Holds no analysis statements; `run_all.sh` appends them. |
| `lnas.scs` | LNA between 50 Ω ports: S-parameters, noise, stability from 1 to 110 GHz |
| `lnab.scs` | LNA loaded by the mixer input device: voltage gain and compression |
| `lnab2.scs` | Same bench with the power sweep extended to +4 dBm, to reach the LNA's 1 dB compression point |
| `mixb.scs` | Mixer and baseband amplifier with an ideal LO: conversion gain and noise |
| `mixp.scs` | Mixer and baseband amplifier with an ideal LO: compression |
| `pas.scs` | Varactor C-V and Q, and the two MIM capacitors |
| `run_all.sh` | Builds the analysis netlists from `rx_final3.scs`, runs all eight jobs, packs the results |

## Design parameters

The first lines of `rx_final3.scs` hold the tunable values:

| Parameter | Value | Meaning |
|---|---|---|
| `vc` | 0.25 | VCO control voltage (V) |
| `rq` | 270 | LNA de-Q load resistor (Ω) |
| `rl` | 220 | Mixer load resistor (Ω) |
| `wbf` | 6.5u | LO buffer device width |
| `rbd` | 1.2k | LO buffer damping, split as two `rbd/2` resistors to the supply |
| `rref` | 3.2k | VCO tail reference resistor (Ω) |
| `lpl`, `cpl`, `rpl` | 484.5n, 83.0p, 6405 | Line inductance, capacitance, resistance per metre |
| `lgl`, `lsh`, `lsl`, `ldl` | 235u, 240u, 81u, 304u | LNA gate line, input shunt stub, source stub, load stub |
| `lal`, `lol` | 172u, 410u | VCO tank stub, LO buffer load stub |
