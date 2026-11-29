#!/usr/bin/env python3
"""Summarize the loaded open-loop output range sweep."""
import csv
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
raw = (ROOT / "sim/opamp_output_swing.raw").read_bytes()
mark = "Binary:".encode("utf-16le")
q = raw.index(mark)
header = raw[:q].decode("utf-16le")
pos = q + len(mark) + 2
names = {int(x[0]): x[1] for line in header.splitlines()
         if len(x := line.split()) >= 3 and x[0].isdigit()}
count = int(next(x.split(":", 1)[1] for x in header.splitlines()
                 if x.startswith("No. Points:")))
stride = 8 + 4 * (len(names) - 1)
rows = []
for i in range(count):
    data = struct.unpack_from("<d" + "f" * (len(names) - 1), raw,
                              pos + i * stride)
    rows.append(dict(zip(names.values(), data)))

with (ROOT / "results/output_swing.csv").open("w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["differential_input_v", "vinp_v", "vinn_v", "vout_v"])
    w.writerows((r["VDIFF"], r["V(inp)"], r["V(inn)"], r["V(out)"])
                for r in rows)

def crossing(target):
    for a, b in zip(rows, rows[1:]):
        if (a["V(out)"] - target) * (b["V(out)"] - target) <= 0:
            t = (target - a["V(out)"]) / (b["V(out)"] - a["V(out)"])
            return {k: a[k] + t * (b[k] - a[k])
                    for k in ("VDIFF", "V(inp)", "V(inn)", "V(out)")}
    return None

lo, hi = crossing(0.4), crossing(1.4)
summary = [
    "Open-loop differential sweep, VCM=1.25 V, CL=10 pF.",
    f"Both input pins stayed between {min(min(r['V(inp)'], r['V(inn)']) for r in rows):.3f} V and {max(max(r['V(inp)'], r['V(inn)']) for r in rows):.3f} V.",
    f"Output range in sweep: {min(r['V(out)'] for r in rows):.6f} to {max(r['V(out)'] for r in rows):.6f} V.",
]
for target, result in ((0.4, lo), (1.4, hi)):
    if result:
        summary.append(f"Vout={target:.1f} V crossing: VDIFF={result['VDIFF']:.6f} V, VINP={result['V(inp)']:.6f} V, VINN={result['V(inn)']:.6f} V.")
    else:
        summary.append(f"Vout={target:.1f} V crossing: not reached.")
(ROOT / "results/output_swing_summary.txt").write_text("\n".join(summary) + "\n")
print("\n".join(summary))
