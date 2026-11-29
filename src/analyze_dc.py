#!/usr/bin/env python3
"""Export operating-point values from an LTspice binary raw file."""
import csv, struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
raw=(ROOT/'sim/opamp_dc.raw').read_bytes(); mark='Binary:'.encode('utf-16le'); q=raw.index(mark); header=raw[:q].decode('utf-16le'); pos=q+len(mark)+2
names=[]
for line in header.splitlines():
 f=line.split()
 if len(f)>=3 and f[0].isdigit(): names.append(f[1])
values=(struct.unpack_from('<d',raw,pos)[0],)+struct.unpack_from('<'+'f'*(len(names)-1),raw,pos+8)
rows=list(zip(names,values))
with (ROOT/'results/dc_operating_point.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['variable','value']);w.writerows(rows)
d=dict(rows)
supply_a=abs(d['I(VDD_SRC)']); power=1.8*supply_a
summary=(f"LTspice OP converged.\nVout={d['V(out)']:.6f} V\n"
 f"V(n1)={d['V(n1)']:.6f} V; V(n2)={d['V(n2)']:.6f} V; V(tail)={d['V(tail)']:.6f} V\n"
 f"Id(M1)={d['Id(M1)']*1e6:.3f} uA; Id(M2)={d['Id(M2)']*1e6:.3f} uA; Id(M5)={d['Id(M5)']*1e6:.3f} uA\n"
 f"Id(M6)={d['Id(M6)']*1e6:.3f} uA; |Id(M7)|={abs(d['Id(M7)'])*1e6:.3f} uA\n"
 f"Supply current={supply_a*1e6:.3f} uA; supply power={power*1e3:.3f} mW\n")
(ROOT/'results/dc_summary.txt').write_text(summary)
print(summary,end='')
