# Two-Stage CMOS Op Amp — Current Simulation Report

## Requirements and source files

Requirements were read from the instructor's `Two_Stage_OpAmp_180nm.docx`; the pasted AI prompt was treated as workflow guidance. Targets are gain >3000 V/V, 5 MHz unity-gain frequency, phase margin 60°, slew rate >10 V/µs, output range 0.4–1.4 V, input common-mode range 1.1–1.4 V, VDD=1.8 V, CL=10 pF, power ≤1 mW, and L=1 µm.

## Circuit and current candidate

M1/M2 form an NMOS differential pair, M3/M4 a PMOS mirror load, M5 the tail source, and M6/M7 the common-source second stage. CCOMP is in series with RCOMP from the first-stage output to the output. All MOS channel lengths are 1 µm. Current sizing is:

| Devices | Width |
|---|---:|
| M1, M2 | 6.0 µm |
| M3, M4 | 3.0 µm |
| M5 | 2.0 µm |
| M6 | 11.1 µm |
| M7 | 92.5 µm |

Biases are VBN=0.85 V and VBP=1.075 V. VDD=1.8 V, CCOMP=7.60 pF, RCOMP=2.7 kΩ, and CL=10 pF.

The slew target is met in simulation using a 75 µA ideal behavioral current booster in the transient deck. It injects/sinks current at the first-stage output when the differential input exceeds a smooth 50 mV threshold. This is a feasibility model, not transistor-level circuitry. The seven amplifier MOSFETs use the supplied BSIM3 Level 49 model; the booster must be implemented with MOS devices before calling this a complete transistor-level design.

## Measured results

| Specification | Target | LTspice result | Status |
|---|---:|---:|---|
| Open-loop gain | >3000 V/V | 3041.30 V/V | Pass |
| Unity-gain frequency | 5 MHz | 5.00251 MHz | Pass within 0.06% |
| Phase margin | 60° | 95.425° | Pass |
| Slew rate | >10 V/µs | 11.178 rising; 17.348 falling | Pass with behavioral booster |
| Output range | 0.4–1.4 V | Both endpoints crossed | Pass in static range test |
| Input common-mode range | 1.1–1.4 V | 1.1–1.4 V; max follower error 0.383 mV | Pass in nominal-model sweep |
| Quiescent power | ≤1 mW | 0.554 mW | Pass |
| Peak VDD power during transient | ≤1 mW | 0.748 mW | Pass |
| Channel length | 1 µm | 1 µm for all MOSFETs | Pass |

The output-range test uses an open-loop differential sweep centered at VCM=1.25 V with CL=10 pF. Both input pins stay within 1.1–1.4 V. The output crosses 0.4 V at VINP=1.250378 V and VINN=1.249622 V, and crosses 1.4 V at VINP=1.249660 V and VINN=1.250340 V. This checks endpoint availability under the stated input common mode; it is not a closed-loop linearity test.

The common-mode check is a closed-loop follower sweep of 31 points from 1.10 V through 1.40 V. The output tracks 1.099890–1.399617 V. The transient check uses a 1.1-to-1.4 V follower step. Its peak output is 1.399621 V. Peak instantaneous power is computed from the simulated VDD source current, including the behavioral booster.

## Earlier iterations and tradeoff

The best all-MOS candidate without a booster had 39.002 MHz UGF and slew of 11.910/37.011 V/µs. A larger Miller capacitor brought UGF near 5 MHz but reduced slew to about 3.6 V/µs. Iteration H combines the near-5 MHz sizing with transient-only ideal current assistance. Full data are in `results/iteration_log.csv`.

## Reproduction and limitations

From the project root, generate and run the default OP, AC, CM, and TRAN decks using `src/generate.py` and the corresponding LTspice batch commands described in `README.md`. The transient generator includes the ideal behavioral booster by default; set `--set ibst=0` to see the unboosted slew result. The separate `sim/opamp_output_swing.cir` deck checks output endpoint crossings while both inputs remain in the specified common-mode range.

This is a nominal-model simulation. The ideal booster needs a transistor-level implementation and fresh verification. The fixed bias sources are testbench values, not a designed bias reference. PVT corners, extracted parasitics, layout, and DRC have not been checked. LTspice logs report ignored XL/XW model parameters and zero source/drain area warnings; the analyses converge but those model warnings should be reviewed for the intended PDK.
