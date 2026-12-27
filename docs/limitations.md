# Assumptions and limitations

This is a schematic-level design verified by simulation. Nothing here has been laid out, extracted or
fabricated. The list below says what the numbers do and do not cover.

## Modelling assumptions

1. **Gate resistance.** The kit's transistor model has no gate resistance. A series resistor of
   100 Ω·µm / W is added to every transistor that carries RF or LO signal. Maximum oscillation frequency
   and noise depend strongly on this value.
2. **Transmission lines.** Line parameters come from my own two-dimensional quasi-static field solve of the
   metal stack, not from a full-wave EM simulator. Series resistance is fixed at its 60 GHz value. Each
   line is a 6-section RLC ladder.
3. **Capacitors.** RF coupling capacitors carry a Q of 10 as a series resistor. The kit MIM model is
   lossless and is used only at baseband and bias nodes.
4. **Control voltage** range is 0 to 1.0 V.
5. **Not modelled:** bond pads, supply-rail impedance, coupling between lines, substrate coupling.
6. All bulks are grounded. Temperature is 27 °C.

## What has not been done

- **No layout.** The floorplan is to scale and its interconnect lengths are in the netlist, but there is no
  layout, no parasitic extraction and no post-layout simulation.
- **No corners.** Typical process, nominal supply, one temperature. No process, voltage or temperature
  sweep, no Monte Carlo, no mismatch. In particular, DC offset and second-order distortion of the
  direct-conversion path, which depend on mismatch, are not evaluated.
- **No electromagnetic verification** of the stubs, bends or junctions.
- **No intermodulation test.** Linearity is characterized by 1 dB compression only.

## Known weak points of the design

- **Thin margins.** 1.2 dB on gain and 1.3 dB on compression. They are tied together through the output
  stage, so one cannot be widened without the other or without more output-stage current.
- **Gain at the low end of the tuning range.** 29.3 dB at 57.4 GHz, because the LO swing falls there. Above
  30 dB from 58.4 to 63.0 GHz.
- **Junction voltage headroom.** The mixer switch reaches 1.12 V at the compression point and 1.17 V at
  −24 dBm, against a 1.2 V limit.
- **Optimistic device noise.** The model's channel-noise factor (0.24) and minimum noise figure are lower
  than values usually measured at this node, and flicker noise is effectively absent. Noise figure and
  phase noise in silicon would be worse, and the simulated phase noise below about 300 kHz offset is not a
  prediction.
- **Power.** More than half of the 40.2 mW is the output stage driving 100 Ω.

## What I would do next

1. Full-wave EM models for the stubs and the input match, then retune.
2. Corners and Monte Carlo, then widen the gain and compression margins with what that shows.
3. Layout of the LNA and VCO first, since their line lengths set the centre frequencies.
4. Two-tone test for third-order intercept, and a mismatch study for DC offset and second-order distortion.
