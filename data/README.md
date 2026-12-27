# Data

Parsed simulator output. Every number and figure in the report is produced from these files.

| File | Content |
|---|---|
| `summary.json` | Headline numbers of every block and of the receiver, device operating points, node voltages |
| `device_characterization.csv` | 10 µm / 100 nm NMOS against gate bias: fT, fmax, gm, capacitances, maximum stable gain, NFmin |
| `tline_model.csv` | Microstrip parameters against width, from the field solver |
| `tline_lines_used.csv` | Every stub and interconnect in the design: length, electrical length, inductance, Q |
| `varactor_cv.csv`, `mim_caps.csv` | Passive characterization |
| `lna_sparams_noise.csv`, `lna_stability.csv` | LNA S-parameters, noise figure, stability factor |
| `lna_loaded_gain.csv`, `lna_compression.csv` | LNA gain into the mixer gate; compression curve |
| `mixer_gain.csv`, `mixer_nf.csv`, `mixer_compression.csv` | Mixer and baseband gain, noise, compression |
| `rx_s11.csv` | Receiver input match |
| `rx_gain_usb.csv`, `rx_gain_lsb.csv` | Receiver conversion gain, upper and lower sideband |
| `rx_nf.csv` | Receiver single-sideband noise figure |
| `rx_compression.csv` | Receiver compression curve |
| `rx_phase_noise.csv` | Phase noise against offset |
| `rx_tuning_sweep.csv` | 11-point sweep of control voltage: frequency, amplitudes, phase noise, gain, noise figure, junction voltages |
| `rx_noise_contributors.csv` | Share of output noise by source at 100 MHz IF |
| `rx_operating_points.csv` | Device operating points |
| `rx_lo_waveforms.csv` | Steady-state LO waveforms at the mixer switches |
