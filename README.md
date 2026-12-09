# Omni Wavelength Photonics Engineering Tools

Zero-dependency Python 3 utilities and RS232/SCPI serial integration examples for laser engineers, optical test labs, and OEM system integrators.

Interactive web versions of these calculators (no signup required) are hosted at:
- [Pulsed Laser Peak Power & Pulse Energy Calculator](https://omniwavelength.com/en/tools/pulsed-laser-peak-power-calculator)
- [Laser Linewidth & Coherence Length Calculator](https://omniwavelength.com/en/tools/laser-linewidth-coherence-calculator)
- [dBm / mW & Fiber Link Power Budget Calculator](https://omniwavelength.com/en/tools/dbm-mw-power-budget-calculator)
- [Laser Wavelength Selector](https://omniwavelength.com/en/tools/laser-wavelength-selector)

---

## Included Modules

| File | Purpose |
|---|---|
| `photonics_calc.py` | Pure-Python module & CLI for pulsed peak power / energy, linewidth (Hz ↔ nm) & coherence length (Lorentzian / Gaussian), and dBm / mW fiber link loss budgets |
| `scpi_laser_example.py` | Safe RS232/SCPI laser control template with soft power ramping, status checks, and built-in `--dry-run` mock mode |
| `test_photonics_calc.py` | Unit test suite (`unittest`) verifying analytical laser & fiber-link formulas |

---

## Quickstart

Requires Python 3.9+ (standard library only for `photonics_calc.py` and `test_photonics_calc.py`; optional `pyserial` for hardware RS232 control).

```bash
# 1. Run unit tests
python3 -m unittest discover -v

# 2. Pulsed laser peak power & pulse energy (100 mW avg, 100 kHz PRF, 10 ns pulse)
python3 photonics_calc.py pulse --avg-mw 100 --prf-khz 100 --pulse-ns 10

# 3. Linewidth & coherence length at 1550 nm (3 kHz Lorentzian linewidth in SMF n=1.468)
python3 photonics_calc.py linewidth --linewidth-khz 3 --wavelength-nm 1550 --lineshape lorentzian --index 1.468

# 4. Fiber link power budget (+13 dBm launch, 20 km SMF @ 0.20 dB/km, 2 connectors)
python3 photonics_calc.py budget --launch-dbm 13 --km 20 --atten-db-km 0.20 --connectors 2

# 5. Test RS232/SCPI laser control sequence in dry-run mode (no hardware required)
python3 scpi_laser_example.py --dry-run --target-mw 50
```

---

## Formulas Implemented

1. **Pulsed Laser Metrics**:
   - Pulse Energy: $E_p = P_{\text{avg}} / f_{\text{rep}}$
   - Peak Power (rectangular approximation): $P_{\text{peak}} = E_p / \tau_p$
   - Duty Cycle: $D = f_{\text{rep}} \cdot \tau_p$
2. **Linewidth Conversion & Coherence Length**:
   - Spectral width conversion: $\Delta\lambda \approx \frac{\lambda^2}{c}\,\Delta\nu$ ($c = 299{,}792{,}458\text{ m/s}$)
   - Lorentzian coherence length: $L_c = \frac{c}{\pi\,n\,\Delta\nu}$
   - Gaussian coherence length: $L_c = \sqrt{\frac{2\ln 2}{\pi}}\,\frac{c}{n\,\Delta\nu} \approx 0.6643\,\frac{c}{n\,\Delta\nu}$
3. **Optical Power & Link Budget**:
   - $P_{\text{mW}} = 10^{P_{\text{dBm}} / 10}$, $\quad P_{\text{dBm}} = 10\log_{10}(P_{\text{mW}})$
   - $P_{\text{rx,dBm}} = P_{\text{tx,dBm}} - (\alpha L + N_{\text{conn}} L_{\text{conn}} + N_{\text{splice}} L_{\text{splice}} + M)$

---

## About Omni Wavelength

[Omni Wavelength](https://omniwavelength.com/en/lasers) (operated by **SENTEK INC. LIMITED**) manufactures precision fiber-coupled lasers (405–2400 nm), sub-10 kHz ultra-narrow-linewidth single-frequency fiber lasers, ultrafast ps/fs/ns fiber lasers, ASE broadband light sources, and EDFA/YDFA optical amplifiers for research laboratories and [OEM/ODM integration](https://omniwavelength.com/en/oem-odm).

Contact: `info@omniwavelength.com`
