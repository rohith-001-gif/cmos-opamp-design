# Manual Design Walkthrough and LTspice Demonstration

This is a study and presentation guide for understanding the assignment and this project. Use it to explain the real design steps and measured results in your own words. It does not make the current circuit a fully transistor-level pass: the transient slew booster is an ideal LTspice behavioral source and still needs a MOS implementation.

## 1. Start from the instructor's specification

The instructor's document gives these representative device parameters and targets:

- K'N = 200 µA/V², K'P = 60 µA/V²
- VTN = |VTP| = 0.45 ± 0.1 V
- λN = 0.04 V⁻¹, λP = 0.05 V⁻¹
- VDD = 1.8 V, CL = 10 pF, and L = 1 µm for all MOSFETs
| Requirement | Target |
|---|---:|
| Open-loop voltage gain | >3000 V/V |
| Supply voltage | 1.8 V |
| Gain bandwidth | 5 MHz |
| Slew rate | >10 V/µs |
| Phase margin | 60° target (normally treated as a minimum) |
| Output range | 0.4–1.4 V |
| Input common-mode range | 1.1–1.4 V |
| Power dissipation | ≤1 mW |

The pasted AI prompt is not the source of the circuit requirements. Keep the instructor's document as the authority if any wording differs.

## 2. Sketch the two-stage circuit before choosing widths

The circuit has seven MOSFETs in its amplifier core:

| Device | Connection and role |
|---|---|
| M1 | NMOS input device; drain at n1, gate at non-inverting test input (or output feedback in follower tests), source at tail |
| M2 | NMOS input device; drain at n2, gate at the other input, source at tail |
| M3 | Diode-connected PMOS mirror reference; drain and gate at n1, source/body at VDD |
| M4 | PMOS mirror output; drain at n2, gate at n1, source/body at VDD |
| M5 | NMOS tail current source; drain at tail, gate at VBN, source/body at ground |
| M6 | NMOS common-source second stage; drain at out, gate at n2, source/body at ground |
| M7 | PMOS second-stage current-source load; drain at out, gate at VBP, source/body at VDD |

The Miller branch is n2 → CCOMP → ncomp → RCOMP → out; the 10 pF load capacitor goes from out to ground. Bias voltages VBN and VBP are fixed testbench sources in this project, not a designed on-chip bias reference.

## 3. Do the first-pass hand calculations

These are the instructor's quick estimates. They give a sensible starting point; they do not predict the final BSIM3 simulation exactly.

### 3.1 Compensation capacitor and input transconductance

The suggested minimum compensation capacitor is:

Cc ≥ 0.2CL = 0.2 × 10 pF = 2 pF.

For a dominant-pole estimate, unity-gain frequency is approximately:

GB ≈ gm1/(2πCc)

gm1 ≈ 2π × 5 MHz × 2 pF = 62.8 µS.

This is a starting estimate at Cc = 2 pF. The measured candidate uses Cc = 7.60 pF, so the corresponding equivalent transconductance estimate is 2π × 5.00251 MHz × 7.60 pF ≈ 239 µS. This equivalent value is not a direct LTspice extraction of M1's gm; the real loop has two stages, a nulling resistor, and model-dependent poles and zeros.

### 3.2 Tail current and input-device overdrive

For the handout's 2 pF starting capacitor:

I5 ≥ SR × Cc = (10 V/µs)(2 pF) = 20 µA.

At balance, each input device carries about I1 = I2 = 10 µA. Then:

VOV1 ≈ 2I1/gm1 = 20 µA/62.8 µS ≈ 0.318 V.

The finished candidate uses Cc = 7.60 pF. A simple I5 = SR × Cc estimate would then require about 76 µA through the first-stage compensation path for 10 V/µs. Its measured tail current is 42.542 µA, which helps explain why an unassisted version did not meet the measured rising slew target. The current transient deck adds up to 75 µA through ideal behavioral sources when the input error is large; this is why that deck meets the slew target. That source must be replaced by a transistor circuit before claiming an all-MOS implementation.

### 3.3 Second-stage current and overdrive

The handout suggests gm6 ≈ 10gm1 ≈ 630 µS, or about 800 µS as a comfortable design point. With I6 ≈ 120 µA:

VOV6 ≈ 2I6/gm6 = 240 µA/800 µS ≈ 0.30 V.

The output-stage load current estimate is:

I7 ≥ SR(CL + Cc) = (10 V/µs)(10 + 2) pF = 120 µA

for the 2 pF first-pass capacitor. The final simulated candidate carries 265.172 µA in M6 and M7. Its first-order output-stage slew estimate using CL + Cc = 17.60 pF is about 265.172 µA/17.60 pF = 15.1 V/µs. The actual measured follower slopes are 11.178 and 17.348 V/µs; the difference is expected because the estimate ignores nonlinear device behavior, feedback, and the compensation network.

### 3.4 Gain feasibility

Using the instructor's approximation:

Av ≈ 4 / [(λN + λP)² VOV1 VOV6].

For VOV1 = 0.318 V and VOV6 = 0.30 V:

Av ≈ 4 / [(0.04 + 0.05)²(0.318)(0.30)] ≈ 5.2 × 10³ V/V.

To exceed 3000 V/V, the same approximation requires:

VOV1 VOV6 < 4/[3000(0.09)²] ≈ 0.165 V².

The LTspice value for the final candidate is 3041.3 V/V, only modestly above the limit. Treat the formula as a feasibility check; use the measured AC gain for the final comparison.

### 3.5 ICMR and output-range checks

The low-end ICMR estimate is:

Vin,min ≈ VOV5 + VOV1 + VTN,max ≤ 1.1 V.

With VOV1 = 0.32 V and VTN,max = 0.55 V, this gives VOV5 ≤ 0.23 V.

The high-end estimate from the handout is:

Vin,max ≈ VDD − VOV3 − |VTP,max| + VTN,min
= 1.60 − VOV3.

Requiring at least 1.4 V gives VOV3 ≤ 0.20 V. For output headroom, the handout estimates VOV6 ≤ 0.4 V at the high output endpoint and VOV7 ≤ 0.4 V at the low endpoint. These are checks to make during sizing; the completed output swing was checked separately by a DC differential sweep.

### 3.6 Power budget

The absolute current budget at 1.8 V is:

IDD,max = 1 mW/1.8 V = 555.6 µA.

The simulated quiescent supply current is 307.713 µA, so:

PQ = 1.8 × 307.713 µA = 0.554 mW.

The measured peak supply power during the behavioral-boost transient is 0.748 mW. This peak also stays under 1 mW in the present simulation.

## 4. Convert first-pass currents into starting widths

For a long-channel NMOS in saturation, a first estimate is:

ID ≈ ½K'N(W/L)VOV²

W/L ≈ 2ID/[K'N VOV²].

Use K'P for a PMOS estimate. For example, ID = 10 µA, VOV = 0.32 V, and K'N = 200 µA/V² give:

W/L ≈ 20/[200(0.32)²] ≈ 0.98.

Since L = 1 µm, this predicts a starting width near 1 µm for that particular idealized branch. It is not the final M1 width. Channel-length modulation, body effect, mirror mismatch, actual BSIM3 parameters, headroom, and the chosen bias currents all change the answer. The measured sizing was obtained by tuning the model and is listed in the engineering report and generated .cir decks.

## 5. Manual iteration method

When designing a similar amplifier, use this order so each simulation answers a specific question:

1. **Write down the constraints.** Fix supply, load, channel length, gain, GB, PM, slew, ICMR, output range, and power before sizing.
2. **Choose a compensation starting point.** Use Cc ≥ 0.2CL; calculate gm1 = 2π GB Cc.
3. **Choose tail current.** Estimate I5 = SR × Cc, then split it equally between M1 and M2 at zero differential input.
4. **Estimate overdrives and widths.** Use VOV = 2ID/gm and the square-law width estimate above. Keep every channel length at 1 µm as required.
5. **Check gain and headroom estimates.** Verify VOV1VOV6 meets the gain estimate and check the low/high ICMR and output headroom inequalities.
6. **Choose second-stage bias.** Estimate output current from SR(CL + Cc). Include all current branches in the power budget.
7. **Build and run the DC operating point first.** Check that each branch is conducting, the output is not stuck at a rail, and current mirrors are balanced. Do not tune AC response until the DC point is sensible.
8. **Run open-loop AC analysis.** Measure low-frequency gain, find the 0 dB crossing, read phase there, and compute PM = 180° + phase at UGF.
9. **Tune Cc and the nulling resistor.** A larger Cc usually reduces UGF and can improve stability, but it also makes slew harder. Re-run both AC and transient after a change.
10. **Run the large-signal step.** Measure the 20% and 80% output crossing times. Calculate SR = 0.6ΔV/Δt for each direction.
11. **Check ICMR and output swing separately.** Sweep common mode in follower configuration. Use a differential sweep centered at a valid common mode to check output endpoints; do not infer low output swing from a follower input below the ICMR limit.
12. **Check power and document the exact deck.** Use P = VDDIDD. Record bias, widths, compensation, load, test stimulus, and results for every candidate. Never change a specification table without re-running the corresponding analysis.

This project followed that iterative process. Earlier all-MOS sizing either had UGF far above 5 MHz or missed the slew target. The current numerical results use a behavioral current boost for the transient test, so transistor-level implementation remains an open design step.

## 6. LTspice: opening and running the provided decks

The project has runnable .cir netlists rather than a finished .asc schematic. The original root opamp.cir was preserved; its old .save all directive causes a parser error in the installed LTspice version. Use the corrected decks under sim/.

### 6.1 Open and run

1. Start LTspice.
2. Choose **File → Open** and select one deck from /home/roho/opamp180/sim/:
   - opamp_dc.cir for the operating point
   - opamp_ac.cir for gain and phase
   - opamp_transient.cir for the follower step
   - opamp_cm_sweep.cir for the input common-mode sweep
   - opamp_output_swing.cir for the output endpoint sweep
3. Click **Run** (the running-man icon). Wait for the waveform viewer to open.
4. To plot a node voltage, click its wire in the viewer where available, or use **Plot Settings → Add Trace** and select a node expression, such as V(out).
5. If LTspice reports a convergence or model warning, open **View → SPICE Error Log** and keep the warning with the simulation record. Do not treat a successful plot alone as proof that every specification passes.

### 6.2 Demonstrate the DC operating point

1. Run opamp_dc.cir.
2. Open **View → SPICE Error Log** to inspect operating-point values, or run python3 src/analyze_dc.py from the project root to create results/dc_summary.txt and results/dc_operating_point.csv.
3. Point out Vout = 0.850841 V, I5 = 42.542 µA, I6 = I7 = 265.172 µA, and PQ = 0.554 mW.

### 6.3 Demonstrate gain, GB, and phase margin

1. Run opamp_ac.cir.
2. In the AC viewer, add dB(V(out)) to view gain in dB and ph(V(out)) to view phase. The input sources have equal 0.5 V AC magnitudes and opposite phase, giving 1 V differential excitation; output magnitude therefore reads as differential gain in V/V.
3. Find the frequency where gain crosses 0 dB. Here it is 5.00251 MHz. Read phase at that frequency: −84.575°.
4. Calculate PM = 180° − 84.575° = 95.425°. Check low-frequency gain too: 3041.3 V/V, or 69.661 dB.
5. Run python3 src/analyze_ac.py to regenerate the interpolated crossing and results/ac_gain_phase.svg.

### 6.4 Demonstrate slew rate and output peak

1. Run opamp_transient.cir and plot V(inn) and V(out).
2. The input is a 1.1-to-1.4 V step and the amplifier is connected as a follower for this test.
3. For each output edge, find the 20% and 80% levels between its measured plateaus. Measure the time between those crossings and calculate SR = 0.6 × 0.2997 V/Δt.
4. Results are 11.178 V/µs rising and 17.348 V/µs falling. The output peak is 1.399621 V; peak VDD power is 0.748 mW.
5. This deck includes BBOOSTP and BBOOSTN, ideal behavioral current sources. Explain this explicitly: they are a feasibility model for slew assistance, not MOS devices. An all-MOS slew enhancer must be designed and this test rerun before presenting the circuit as fully transistor-level.
6. Run python3 src/analyze_transient.py to regenerate the CSV, plot, and measurement summary.

### 6.5 Demonstrate common-mode range

1. Run opamp_cm_sweep.cir.
2. Plot V(out) against the swept input or add the expression V(out)-V(inn).
3. The sweep uses 1.10–1.40 V in 10 mV steps. The output tracks 1.099890–1.399617 V with maximum absolute error 0.383 mV.
4. Run python3 src/analyze_cm.py for the saved CSV and summary.

### 6.6 Demonstrate output swing

1. Run opamp_output_swing.cir.
2. Plot V(out). Source VDIFF sweeps from −0.30 to +0.30 V while the input voltages move symmetrically around VCM = 1.25 V.
3. Both pins remain within 1.10–1.40 V. The output crosses 0.4 V at VINP = 1.250378 V, VINN = 1.249622 V, and crosses 1.4 V at VINP = 1.249660 V, VINN = 1.250340 V.
4. This is an open-loop endpoint-availability test, not a closed-loop linearity test. Run python3 src/analyze_output_swing.py for the CSV and summary.

## 7. A concise, accurate explanation to give during a review

Explain the design in this order: “I started from the assignment's compensation and current estimates, then used square-law equations to choose starting widths. I checked DC bias first, followed by open-loop gain and phase margin, then transient slew, common-mode tracking, output range, and supply power. The final model is close to the 5 MHz target and meets the numerical gain, phase-margin, range, and power checks. The slew result currently depends on an ideal behavioral current booster, so that part is not yet a completed transistor-level design.”

Use your own words and be ready to point to each deck and result file. Follow your course's rules for acknowledging simulation tools or AI assistance; this guide is intended to help you understand and explain the work, not to conceal how it was prepared.
