#!/usr/bin/env python3
"""Read an LTspice AC .raw file and write gain/phase data and summary."""
import cmath
import csv
import math
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "sim" / "opamp_ac.raw"
RESULTS = ROOT / "results"
blob = RAW.read_bytes()
marker = "Binary:".encode("utf-16le")
pos0 = blob.index(marker)
header = blob[:pos0].decode("utf-16le")
data0 = pos0 + len(marker) + 2
variables = {}
for line in header.splitlines():
    fields = line.split()
    if len(fields) >= 3 and fields[0].isdigit():
        variables[fields[1]] = int(fields[0])
points = int(next(line.split(":", 1)[1] for line in header.splitlines() if line.startswith("No. Points:")))
record_size = 16 * len(variables)

def get_complex(offset, index):
    real, imag = struct.unpack_from("<dd", blob, offset + 16 * index)
    return complex(real, imag)

freqs, gains, phases = [], [], []
for i in range(points):
    off = data0 + i * record_size
    freqs.append(get_complex(off, variables["frequency"]).real)
    gains.append(get_complex(off, variables["V(out)"]))

# Unwrap phase so the phase margin uses a continuous response from low frequency.
last = None
for value in gains:
    phase = math.degrees(cmath.phase(value))
    if last is not None:
        while phase - last > 180:
            phase -= 360
        while phase - last < -180:
            phase += 360
    phases.append(phase)
    last = phase

mag = [abs(v) for v in gains]
gain_db = [20 * math.log10(max(v, 1e-300)) for v in mag]

def crossing(target):
    for i in range(1, points):
        a, b = mag[i - 1], mag[i]
        if (a - target) * (b - target) <= 0 and a != b:
            t = (math.log(target) - math.log(a)) / (math.log(b) - math.log(a))
            f = freqs[i - 1] * (freqs[i] / freqs[i - 1]) ** t
            phase = phases[i - 1] + t * (phases[i] - phases[i - 1])
            return f, phase
    return None

unity = crossing(1.0)
low_gain = mag[0]
summary = [
    f"LTspice AC points: {points}",
    f"Open-loop gain at {freqs[0]:g} Hz: {low_gain:.6g} V/V ({20*math.log10(low_gain):.3f} dB)",
]
if unity:
    ugf, phase_at_ugf = unity
    pm = 180.0 + phase_at_ugf
    summary += [f"Unity-gain frequency: {ugf:.6g} Hz", f"Phase at unity gain: {phase_at_ugf:.3f} deg", f"Phase margin: {pm:.3f} deg"]
else:
    summary.append("Unity-gain crossing: not found in sweep")
(RESULTS / "ac_summary.txt").write_text("\n".join(summary) + "\n")
with (RESULTS / "ac_response.csv").open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["frequency_hz", "gain_v_per_v", "gain_db", "phase_deg"])
    w.writerows(zip(freqs, mag, gain_db, phases))

# Dependency-free vector plot for the report.
W, H = 1000, 700
left, right = 100, 940
panels = [(70, 305, "Open-loop gain (dB)", -80, 80), (400, 635, "Phase (degrees)", -240, 30)]
xmin, xmax = math.log10(freqs[0]), math.log10(freqs[-1])
def sx(f): return left + (right-left) * (math.log10(f)-xmin)/(xmax-xmin)
parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">', '<rect width="100%" height="100%" fill="white"/>', '<style>text{font-family:Arial,sans-serif;fill:#202124}.axis{stroke:#555;stroke-width:1}.grid{stroke:#d9dce0;stroke-width:1}.line{fill:none;stroke:#1769aa;stroke-width:2}</style>', '<text x="500" y="35" text-anchor="middle" font-size="22">Two-stage CMOS op amp — open-loop AC response</text>']
for top,bottom,label,ymin,ymax in panels:
    parts.append(f'<text x="35" y="{top+12}" font-size="15">{label}</text>')
    for tick in range(math.ceil(ymin/20)*20, ymax+1, 20):
        y=bottom-(tick-ymin)/(ymax-ymin)*(bottom-top)
        parts.append(f'<line class="grid" x1="{left}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}"/><text x="{left-10}" y="{y+5:.1f}" text-anchor="end" font-size="12">{tick}</text>')
    for decade in range(math.ceil(xmin), math.floor(xmax)+1):
        f=10**decade; x=sx(f)
        parts.append(f'<line class="grid" x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{bottom}"/><text x="{x:.1f}" y="{bottom+20}" text-anchor="middle" font-size="12">10^{decade}</text>')
    parts.append(f'<line class="axis" x1="{left}" y1="{top}" x2="{left}" y2="{bottom}"/><line class="axis" x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}"/>')
    vals = gain_db if "gain" in label.lower() else phases
    pts=[]
    for f,v in zip(freqs,vals):
        y=bottom-(v-ymin)/(ymax-ymin)*(bottom-top)
        pts.append(f'{sx(f):.2f},{y:.2f}')
    parts.append(f'<polyline class="line" points="{" ".join(pts)}"/>')
parts += ['<text x="520" y="682" text-anchor="middle" font-size="14">Frequency (Hz, logarithmic)</text>', '</svg>']
(RESULTS / "ac_gain_phase.svg").write_text("\n".join(parts))
print("\n".join(summary))
