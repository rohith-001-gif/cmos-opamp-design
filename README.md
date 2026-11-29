# Two-Stage CMOS Op Amp (180 nm)

A two-stage CMOS operational amplifier designed against a 180 nm assignment specification, with a configurable netlist generator, LTspice simulation decks, result analysis scripts, measured data, plots, and design reports. The supplied instructor handout is not included; the target specifications are summarized in `report/analytical_design.md`.

## Contents

- `model/` — copied supplied BSIM3 Level 49 model.
- `src/generate.py` — configurable first-pass LTspice netlist generator.
- `src/analyze_*.py` — raw-file analyzers that export actual LTspice results.
- `sim/` — generated DC operating-point, AC, common-mode sweep, output-swing, and transient `.cir` decks with simulation logs. Large raw waveform dumps are excluded; exported measurements are in `results/`.
- `results/` — CSV measurements, summaries, specification table, output-swing check, and SVG plots.
- `report/` — analytical design notes, engineering report, and a manual calculation/LTspice walkthrough.

The root `opamp.cir` is the original starter netlist. The generated decks omit the unsupported `.save all` directive noted in the original simulation attempt.

## Generate and run

Run the generator from the project root:

```bash
python3 src/generate.py --analysis op
python3 src/generate.py --analysis ac
python3 src/generate.py --analysis cm
python3 src/generate.py --analysis tran
```

MOS widths, lengths, bias voltages, compensation capacitance, load capacitance, and the behavioral transient-only slew booster are configured in the `P` dictionary at the top of `src/generate.py`. All channel lengths are set to the assignment's 1 µm. Set `ibst=0` to generate an unboosted transient deck.

To batch-run a deck with LTspice available on your system, run from `sim/` (adjust the executable command for your installation):

```bash
LTspice -b opamp_dc.cir
```

Run the corresponding analyzer from the project root after LTspice finishes:

```bash
python3 src/analyze_dc.py
python3 src/analyze_ac.py
python3 src/analyze_cm.py
python3 src/analyze_transient.py
```

You can also open each `.cir` file directly in LTspice and run it. The project currently delivers SPICE netlists, not an `.asc` schematic. Layout is optional in the assignment and has not been attempted.

## Current status

The latest nominal-model simulation measures 3041 V/V gain, 5.0025 MHz unity-gain frequency, 95.4° phase margin, 11.18/17.35 V/µs slew, and 0.554 mW quiescent power. The slew result uses an ideal behavioral current booster in the transient deck; that booster is not a transistor-level implementation, so the design is not yet a complete all-MOS pass. An open-loop output-range sweep crosses 0.4 V and 1.4 V while both inputs remain in the specified common-mode range. See `results/specification_status.csv` and `report/engineering_report.md`.

The older `results/output_range_sweep.*` files are from an exploratory follower test whose low endpoint put the input below the ICMR limit. For the current output-range check, use `sim/opamp_output_swing.cir` and `results/output_swing_summary.txt`.
