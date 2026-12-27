# Design notes

How the receiver was budgeted, what went wrong along the way, and how each problem was found and fixed.
The report states the final design; this file keeps the reasoning.

## 1. Budget

### Gain

The output drives 100 Ω differentially from a 50 Ω source. With $V_{inc}$ the incident (matched-source)
amplitude, the power gain is

$$G_P = \frac{|V_{out}|^2/(2\cdot 100)}{|V_{inc}|^2/(2\cdot 50)} = \frac12\left|\frac{V_{out}}{V_{inc}}\right|^2$$

so the power gain is the voltage gain in dB less 3 dB. More than 30 dB needs a voltage gain above 44.7.

### Noise

In a direct-conversion receiver the LNA noise from both sidebands folds onto the IF:

$$F_{SSB} \approx 2F_{LNA} + \frac{\overline{v_{n,mix}^2}}{A_{LNA}^2\,kTR_s}$$

The first term alone is 3 dB above the LNA noise figure. A 2 dB LNA already costs 5 dB, so the mixer term
has to stay near 1. With the simulated block values, $F_{SSB} = 2(1.583) + (2.84/2.63)^2 = 4.33$, or
6.4 dB, against 6.2 dB simulated for the complete receiver.

### Linearity, and where to put the gain

With $G$ the small-signal gain, $IP_{1dB} = OP_{1dB} - G + 1$ dB. Adding the margins on the two
specifications gives

$$(G - 30) + (IP_{1dB} + 30) = OP_{1dB} + 1 \quad \text{(dB, dBm)}$$

Two consequences:

- Both specifications can be met only if the output compression point is above −1 dBm.
- The total margin available is whatever the output compression point exceeds that by. It is set by the
  output stage and by nothing else.

For a given output level, every stage ahead of the output sees a smaller signal when more of the gain sits
after it. So the output compression point is maximized by back-loading the gain, and the limit is noise
through the second term of the noise equation. The final split is 15.3 dB in the LNA and 19.0 dB after it.

## 2. Problems found and how they were fixed

### 2.1 A series gate line cannot match this LNA

**Symptom.** With the usual series element at the gate, S11 stayed near −9 dB for any line length.

**Diagnosis.** De-embedding the impedance looking into the gate gave 44.2 − j73.5 Ω. A real line of 76 Ω
characteristic impedance has both series inductance and shunt capacitance. Its shunt capacitance moves the
real part away from 50 Ω as the length grows, so the locus never passes through the centre of the chart.
The textbook series inductor works only as an ideal lumped element.

**Fix.** A two-element match: a shunt shorted stub (240 µm) at the pad, then a shorter series line
(235 µm). Result: −24.6 dB at 60 GHz and below −15 dB from 54.5 to 67.5 GHz. The stub also gives the pad a
DC return.

### 2.2 Receiver gain changed by 9 dB with one stub length

**Symptom.** With the LO buffer load damped by one resistor between its two outputs, the receiver gain
changed by 9 dB for a 30 µm change in the buffer stub length, and at one length the bandwidth collapsed to
0.7 GHz.

**First hypothesis (incomplete).** The buffer load Q was too high. Lower Q does help, but it does not
explain why the effect was so sharp.

**Diagnosis.** A resistor across the outputs damps only the differential mode. For the common mode the two
stubs remain a tank of Q about 18, tuned at the LO frequency. RF current from the mixer transconductor
couples onto it through the gate capacitance of both switches, and switches with a resonant gate and a
capacitive source regenerate.

**Fix.** Split the resistor into two 600 Ω halves, each from one output to the supply. The differential
load is unchanged, and both modes are now damped to a loaded Q of 4.1. The same stub sweep then gave a
smooth 2.3 dB variation over 40 µm that simply follows the LO swing. The low Q also keeps the swing flat
over the tuning range.

**Lesson.** A differential circuit has two resonances. Damping placed across the outputs only reaches one.

### 2.3 LNA peak 4 GHz low

**Symptom.** With lines in place of ideal inductors, the LNA gain peaked at 56 GHz.

**Cause.** The line's own capacitance adds to the load, so a stub sized for its inductance alone resonates
low.

**Fix.** Shorten the load stub from 346 µm to 304 µm. The loaded gain then peaks at 59.75 GHz.

### 2.4 Compensating gain in the wrong place

**Symptom.** After recentring the LNA, the gain was above target. I lowered the mixer load to bring it
back, and the compression specification failed (−30.9 to −31.5 dBm).

**Diagnosis.** This is the identity of section 1 in action. Lowering gain late in the chain while keeping
the LNA gain high leaves the mixer with a large input signal and a smaller output swing budget.

**Fix.** Take the gain out of the LNA instead (load resistor 800 Ω down to 270 Ω) and put it back after
the mixer (load 220 Ω). Two small grids of full-receiver simulations mapped the trade:

| LNA load R<sub>Q</sub> (Ω) | Mixer load R<sub>L</sub> (Ω) | Gain (dB) | IP1dB (dBm) | OP1dB (dBm) | NF (dB) |
|---|---|---|---|---|---|
| 520 | 160 | 31.6 | −30.1 | +0.4 | 5.7 |
| 640 | 175 | 33.2 | −31.0 | +1.1 | 5.4 |
| 350 | 205 | 32.1 | −29.8 | +1.1 | 5.9 |
| 300 | 220 | 31.8 | −29.4 | +1.2 | 6.1 |
| 260 | 220 | 31.0 | −28.6 | +1.2 | 6.3 |
| **270** | **220** | **31.2** | **−28.7** | **+1.3** | **6.2** |

Moving gain from the LNA load to the mixer load raises the output compression point by 0.8 dB and costs
0.6 dB of noise figure. The last row is the final design; it was interpolated between the two rows above
it and then simulated in full.

### 2.5 An oversized LO buffer overstressed the switches

**Symptom.** In the first complete simulation the mixer switch gate-source voltage reached 1.33 V, above
the 1.2 V limit.

**Fix.** A narrower buffer (6.5 µm devices). The final design peaks at 1.05 V with no input, 1.12 V at the
compression point and 1.17 V at −24 dBm.

## 3. Cross-checks

Checks that compare two independent routes to the same number:

| Quantity | Route 1 | Route 2 |
|---|---|---|
| Receiver gain at 397 MHz IF | 31.02 dB from transient, least-squares tone fit | 31.00 dB from periodic AC |
| LNA compression curve | first power sweep | extended sweep to +4 dBm; overlapping points identical |
| Receiver noise figure | 6.2 dB from periodic noise | 6.4 dB from the block values in the budget equation |
| SSB noise factor | 4.18 from the periodic-noise figure | 1/0.239 from the source's share of the output noise |
| Supply current | 33.51 mA from the supply branch | 33.52 mA summed over the blocks |

One known difference: in the 24 ns transient the oscillator runs at 59.90 GHz, 0.3% below its periodic
steady-state frequency at the same control voltage.

## 4. Where the noise comes from

Share of output noise power at 100 MHz IF (complete receiver):

| Source | Share |
|---|---|
| Source resistance, both sidebands | 47.8% |
| LNA load resistor R<sub>Q</sub> | 9.1% |
| Mixer load resistors (two) | 5.9% each |
| LNA gate resistance | 4.8% |
| LNA cascode device | 2.7% |
| LNA gate series line | 2.5% |
| LNA input device | 2.0% |
| Input shunt stub | 2.0% |
| Mixer transconductor | 1.7% |
| VCO and buffer, total | 1.9% |

The LNA load resistor is the largest single contributor after the source. That is the price of lowering
the LNA gain for linearity (section 2.4).

## 5. Where the power goes

| Block | Current (mA) |
|---|---|
| Output stage | 17.83 |
| LNA | 4.45 |
| Mixer core | 3.85 |
| Gain stage | 3.16 |
| VCO | 2.51 |
| LO buffer | 1.36 |
| Bias references | 0.36 |
| **Total** | **33.5 (40.2 mW)** |

More than half is the output stage that delivers +1.3 dBm into 100 Ω. It can only be reduced by relaxing
the output drive, because the identity of section 1 needs an output compression point above −1 dBm. The RF
and LO circuits together take 12.2 mA.
