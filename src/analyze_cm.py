#!/usr/bin/env python3
"""Export and summarize the LTspice DC follower input common-mode sweep."""
import csv, struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
b=(ROOT/'sim/opamp_cm_sweep.raw').read_bytes();m='Binary:'.encode('utf-16le');q=b.index(m);h=b[:q].decode('utf-16le');p=q+len(m)+2
names={int(x[0]):x[1] for line in h.splitlines() if len(x:=line.split())>=3 and x[0].isdigit()}; rev={v:k for k,v in names.items()}; n=int(next(x.split(':',1)[1] for x in h.splitlines() if x.startswith('No. Points:'))); size=(len(b)-p)//n
rows=[]
for i in range(n):
 o=p+i*size; vin=struct.unpack_from('<d',b,o)[0]; vals=struct.unpack_from('<'+'f'*(len(names)-1),b,o+8)
 d={name:vals[idx-1] for idx,name in names.items() if idx>0}
 rows.append((vin,d['V(out)'],d['V(n1)'],d['V(n2)'],d['Id(M1)'],d['Id(M2)'],d['Id(M5)']))
with (ROOT/'results/cm_sweep.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['vin_cm_v','vout_v','v_stage1a_v','v_stage1b_v','id_m1_a','id_m2_a','id_m5_a']);w.writerows(rows)
errors=[abs(y-x) for x,y,*_ in rows]
summary=(f"Follower DC sweep: {len(rows)} points from {rows[0][0]:.2f} V to {rows[-1][0]:.2f} V.\n"
 f"Output tracks {rows[0][1]:.6f} V to {rows[-1][1]:.6f} V.\n"
 f"Maximum |Vout - Vin| = {max(errors)*1e3:.3f} mV.\n"
 f"M1 current range = {min(r[4] for r in rows)*1e6:.3f} to {max(r[4] for r in rows)*1e6:.3f} uA; M5 = {min(r[6] for r in rows)*1e6:.3f} to {max(r[6] for r in rows)*1e6:.3f} uA.\n")
(ROOT/'results/cm_sweep_summary.txt').write_text(summary); print(summary,end='')
