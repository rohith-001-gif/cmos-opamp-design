#!/usr/bin/env python3
"""Generate reproducible LTspice netlists for the two-stage CMOS op amp."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SIM = ROOT / "sim"

# Adjustable first-pass values. All MOS lengths are fixed to the assignment's 1 um.
P = {
    "vdd": 1.8,
    "vin_cm": 1.2,
    "vbn": 0.85,
    "vbp": 1.075,
    "w1": 6.0,
    "w3": 3.0,
    "w5": 2.0,
    "w6": 11.1,
    "w7": 92.5,
    "l": 1.0,
    "cc": 7.60,
    "rz": 2700.0,
    "ibst": 75.0,
    "vbst": 0.05,
    "mosbst": 0.0,
    "cl": 10.0,
}

parser = argparse.ArgumentParser()
parser.add_argument("--analysis", choices=("op", "ac", "tran", "cm"), default="op")
parser.add_argument("--set", action="append", default=[], metavar="NAME=VALUE",
                    help="override a P parameter; repeat as needed")
parser.add_argument("--sweep-start", type=float, default=1.1)
parser.add_argument("--sweep-stop", type=float, default=1.4)
args = parser.parse_args()
for item in args.set:
    name, value = item.split("=", 1)
    if name not in P:
        parser.error(f"unknown parameter {name!r}; choose from {', '.join(P)}")
    P[name] = float(value)
analysis = {"op": ".op", "ac": ".ac dec 100 1 1G", "tran": ".tran 0 60u 0 20n", "cm": f".dc VINN {args.sweep_start:g} {args.sweep_stop:g} 0.01"}[args.analysis]
ac_sources = " AC 0.5 180" if args.analysis == "ac" else (" PULSE(1.1 1.4 5u 1n 1n 20u 50u)" if args.analysis == "tran" else "")
ac_phase = " AC 0.5" if args.analysis == "ac" else ""
vin_n = "PULSE(1.1 1.4 5u 1n 1n 20u 50u)" if args.analysis == "tran" else "{VINCM}" + ac_phase
stem = {"op": "opamp_dc", "ac": "opamp_ac", "tran": "opamp_transient", "cm": "opamp_cm_sweep"}[args.analysis]

text = f'''* Two-stage CMOS op amp, {args.analysis.upper()} analysis
.include "../model/cmos_180_model.txt"
.param VDD={P['vdd']} VINCM={P['vin_cm']} VBN={P['vbn']} VBP={P['vbp']}
.param IBST={P['ibst']}u VBS={P['vbst']}
.param W1={P['w1']}u W3={P['w3']}u W5={P['w5']}u W6={P['w6']}u W7={P['w7']}u L={P['l']}u
.param CC={P['cc']}p CL={P['cl']}p RZ={P['rz']}
VDD_SRC vdd 0 {{VDD}}
{"" if args.analysis in ("tran", "cm") else f"VINP inp 0 {{VINCM}}{ac_sources}"}
VINN inn 0 {vin_n}
VBN_SRC bn 0 {{VBN}}
VBP_SRC bp 0 {{VBP}}
* M1/M2: NMOS differential pair; M5: NMOS tail device
M1 n1 {"out" if args.analysis in ("tran", "cm") else "inp"} tail 0 NMOS W={{W1}} L={{L}}
M2 n2 inn tail 0 NMOS W={{W1}} L={{L}}
M5 tail bn 0 0 NMOS W={{W5}} L={{L}}
* M3/M4: PMOS current-mirror active load
M3 n1 n1 vdd vdd PMOS W={{W3}} L={{L}}
M4 n2 n1 vdd vdd PMOS W={{W3}} L={{L}}
* M6: NMOS common-source second stage; M7: PMOS current-source load
M6 out n2 0 0 NMOS W={{W6}} L={{L}}
M7 out bp vdd vdd PMOS W={{W7}} L={{L}}
{f"* Optional MOS differential-pair slew assist (tail width 3.5 um)\nM8 n1 {'out' if args.analysis in ('tran','cm') else 'inp'} boosttail 0 NMOS W={P['mosbst']}u L={{L}}\nM9 n2 inn boosttail 0 NMOS W={P['mosbst']}u L={{L}}\nM10 boosttail bn 0 0 NMOS W=3.5u L={{L}}" if P['mosbst'] > 0 else ""}
{f"* Ideal transient-only slew boost feasibility probe (replace with MOS circuitry for implementation)\nBBOOSTP vdd n2 I={{IBST*0.5*(1+tanh((V(out)-V(inn)-VBS)/0.005))}}\nBBOOSTN n2 0 I={{IBST*0.5*(1+tanh((V(inn)-V(out)-VBS)/0.005))}}" if P['ibst'] > 0 and args.analysis == "tran" else ""}
* Miller capacitor and specified load
{f"CCOMP n2 ncomp {{CC}}\nRCOMP ncomp out {{RZ}}" if P['rz'] > 0 else "CCOMP n2 out {CC}"}
CLOAD out 0 {{CL}}
{analysis}
.end
'''
(SIM / f"{stem}.cir").write_text(text)
print(f"Wrote {SIM / f'{stem}.cir'}")
