# Adaptive Modulation-Based OFDM for Multi-Hop Inter-Satellite FSO Links

> 4-channel WDM-OFDM over **3 amplify-and-forward inter-satellite hops**, with **QPSK / 16-QAM / 64-QAM adaptation**
> (100 to 300 Gb/s aggregate). OptiSystem model (built by a Python script) + MATLAB analysis and adaptive controller.

![MATLAB](https://img.shields.io/badge/MATLAB-R2026b-orange) ![OptiSystem](https://img.shields.io/badge/OptiSystem-23.1-blue) ![Python](https://img.shields.io/badge/Python-3.x-green) ![Status](https://img.shields.io/badge/status-work%20in%20progress-yellow)

CSE 312 (Lab) research project, University of Asia Pacific (UAP), Dhaka.

## Why this project

Optical inter-satellite links lose power geometrically and every amplifier adds noise (ASE). After several hops the
accumulated noise can make a high-order modulation fail. This project studies **how impairments accumulate over multiple
inter-satellite hops** and shows how **adaptive modulation** keeps the link usable when the channel gets worse.

## What is in the repository

| Part | What it does |
|---|---|
| **OptiSystem model** | 4 WDM channels (193.1 to 193.4 THz, 100 GHz spacing), OFDM (128 subcarriers, 256-point FFT, 16-point prefix), 3 hops of `Booster EDFA -> Satellite FSO Channel -> Pre-amp -> Gaussian filter`, 4 coherent-free IM/DD receivers with BER, constellation, eye and spectrum analyzers |
| **Python builder** (`Model/build_model.py`) | Creates and wires the whole 100+ component layout through OptiSystem's COM automation API, sets parameters, calibrates the pre-amp gain, runs the three modulations and exports results |
| **MATLAB code** (`Matlab Code/`) | `run_all.m` reproduces the link analytically with an OFDM Monte-Carlo and draws 10 figures; `pick_modulation.m` is the adaptive decision; `hop_monitor*.m` are scripts for the OptiSystem Matlab component |
| **Documentation** (`Docs/`) | Step-by-step Word blueprint (components, values, wiring, expected results, troubleshooting) |

![System diagram](docs/images/system_diagram.png)

## Design at a glance

| Item | Value |
|---|---|
| WDM | 4 channels, 100 GHz spacing |
| OFDM per channel | 128 subcarriers, 12.5 GBaud, RF carrier 15 GHz |
| Aggregate rate | QPSK 100 / 16-QAM 200 / 64-QAM 300 Gb/s |
| Hop | 300 km, 20 cm Tx / 40 cm Rx aperture, 0.01 mrad divergence, 3 dB extra loss, hop loss about 21 dB |
| Amplifiers | Booster 14 dB + pre-amp about 7 dB, noise figure 4.5 dB; power per channel is 0 dBm in, +14 dBm after the booster, about -7 dBm after the FSO link, 0 dBm after the pre-amp |
| Adaptive rule (BER target 1e-3) | SNR >= 22.5 dB: 64-QAM, >= 16.5 dB: 16-QAM, >= 9.8 dB: QPSK |

![One hop](docs/images/hop_block.png)

## Results (MATLAB analytical model)

| Hop | OSNR (dB, 0.1 nm) | SNR (dB) | BER 64-QAM | Adaptive choice |
|---|---|---|---|---|
| 1 | 46.4 | 25.1 | 2.6e-5 | 64-QAM, 300 Gb/s |
| 2 | 43.4 | 22.7 | 8.5e-4 | 64-QAM, 300 Gb/s |
| 3 | 41.7 | 21.2 | 3.7e-3 | **16-QAM, 200 Gb/s (BER about 1e-7)** |

Accumulated ASE forces the modulation down at hop 3; the adaptive scheme keeps the BER far below the target at a lower rate.

![BER vs hop](docs/images/ber_vs_hop.png)
![Eye and decision histogram](docs/images/eye_and_decision_histogram.png)
![Pointing loss sweep and decision map](docs/images/pointing_sweep_decision_map.png)

> These numbers come from the MATLAB model (signal-ASE beating, shot and thermal noise, a 32 dB modulator distortion limit).
> They are a design reference, not OptiSystem measurements. See *Status*.

## Getting started

### MATLAB analysis (works stand-alone)
1. Open MATLAB, set the current folder to `Matlab Code`.
2. `check_setup` (environment self-test), then `run_all`.
3. Figures are written to `Matlab Code/figures`, tables to `Matlab Code/results`.
   `run_all('range_km',400,'m_rms',0.25)` overrides any parameter in `default_params`.

### OptiSystem model (Windows, OptiSystem 23.1)
1. `pip install pywin32` (64-bit Python).
2. In OptiSystem: *File > New*, save as `Model/Adaptive_OFDM_4ch_3hop.osd`, close OptiSystem.
3. Edit the `ROOT` path at the top of `Model/build_model.py` (and `codeDir` in `Matlab Code/hop_monitor.m`) if your folders differ.
4. `python build_model.py --calibrate`, then `python build_model.py --diagnose`.
   More options: see `Model/README_MODEL.txt` and `python build_model.py --help`.

## Repository structure

```
Adaptive-OFDM-Inter-Satellite-FSO/
├── Matlab Code/        run_all.m, pick_modulation.m, hop_monitor*.m, check_setup.m
├── Model/              build_model.py, README_MODEL.txt, TROUBLESHOOTING.txt, (your .osd file)
├── Docs/               Full_Blueprint_4ch_3hop.docx (A to Z build guide)
└── docs/images/        figures used in this README
```

## Status and limitations (honest)

- `run_all.m` runs in MATLAB R2026b and GNU Octave and produces all 10 figures.
- The OptiSystem layout is created and fully wired by the script on OptiSystem 23.1. **End-to-end BER, constellation and
  eye results from OptiSystem are still being validated** (work in progress).
- An OFDM time-domain eye never opens like an NRZ eye; link quality is judged by constellation, EVM and BER (the MATLAB
  decision histogram shows the eye opening).
- The Matlab component inside OptiSystem is optional and only logs measurements; the modulation is chosen between runs.
- Some OptiSystem parameter names were found by trial; the script reports anything it could not set.

## Roadmap

- [ ] Validate OptiSystem BER and EVM against the MATLAB model
- [ ] 400 Gb/s mode (16.67 GBaud)
- [ ] Coherent detection variant
- [ ] Per-hop BER with monitor receivers, automated sweeps over pointing loss

## Team

- Saif ([@Nazmuz-Saif](https://github.com/Nazmuz-Saif))
- Md. Momin Ali Rifat
- Kamrul Hasan Siam

## Related work (papers studied)

1. OFDM UAV-based free-space optical transmission with scintillation mitigation, *Optical and Quantum Electronics* 56:837 (2024)
2. Performance analysis of a 400-Gbps DWDM-FSO system using advanced modulation formats under adverse weather, *Discover Sustainability* (2024)
3. Performance of a threshold-based WDM and ACM for FSO communication between mobile platforms in maritime environments, arXiv:2410.10335 (2024)
4. Direct uplink connectivity in space MIMO systems with THz and FSO inter-satellite links, arXiv:2502.00824 (2025)
5. Robust high-capacity FSO communication using OAM-based structured light and intelligent adaptive signal processing, *Scientific Reports* (2026)
6. Pre-emphasis for high-baud DP-64QAM transmission simulated in OptiSystem, *Photonics* 12 (2025)
7. Doped-fibre-amplifier-assisted hybrid UWOC-fibre-FSO link, *Scientific Reports* (2026)

## License

MIT (see `LICENSE`).
