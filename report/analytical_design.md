# Analytical first pass and measured sizing

## Assignment targets

The instructor's DOCX specifies K'N=200 µA/V², K'P=60 µA/V², VTN=|VTP|=0.45±0.1 V, λN=0.04 V⁻¹, λP=0.05 V⁻¹, VDD=1.8 V, CL=10 pF, and L=1 µm. Targets are gain >3000 V/V, GB=5 MHz, PM=60°, SR>10 V/µs, output range 0.4–1.4 V, ICMR 1.1–1.4 V, and dissipation ≤1 mW.

## Hand estimate

The handout suggests Cc≥0.2CL=2 pF. At that value, gm1=2π·GB·Cc=62.8 µS. A basic input-stage slew estimate gives Itail≥SR·Cc=20 µA, or about 10 µA per input device at balance. With Vov1≈2I1/gm1, Vov1≈0.318 V. The handout's second-stage estimate is gm6≈10gm1≈628 µS and I7≥SR(CL+Cc)=120 µA. These are starting estimates; final measurements use the supplied BSIM3 models.

## Current measured sizing

| Device | Role | W | L |
|---|---|---:|---:|
| M1, M2 | NMOS differential pair | 6.0 µm | 1.0 µm |
| M3, M4 | PMOS mirror load | 3.0 µm | 1.0 µm |
| M5 | NMOS tail device | 2.0 µm | 1.0 µm |
| M6 | NMOS second stage | 11.1 µm | 1.0 µm |
| M7 | PMOS second-stage load | 92.5 µm | 1.0 µm |

VBN=0.85 V, VBP=1.075 V, Cc=7.60 pF, Rz=2.7 kΩ, and CL=10 pF. The fixed bias voltages are testbench values, not a bias-reference design.

LTspice measured gain 3041.30 V/V, UGF 5.00251 MHz, PM 95.425°, quiescent dissipation 0.554 mW, and follower slew 11.178/17.348 V/µs. Slew uses a 75 µA ideal behavioral current booster in the transient deck; this must be replaced with a MOS implementation for a complete transistor-level design. See the engineering report and specification table for test methods and limitations.
