#!/usr/bin/env python3
"""Export transient waveforms and measure 20%-80% slew in a follower test."""
import csv, struct
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
b=(ROOT/'sim/opamp_transient.raw').read_bytes();m='Binary:'.encode('utf-16le');q=b.index(m);h=b[:q].decode('utf-16le');p=q+len(m)+2
names={int(x[0]):x[1] for line in h.splitlines() if len(x:=line.split())>=3 and x[0].isdigit()};rev={v:k for k,v in names.items()};n=int(next(x.split(':',1)[1] for x in h.splitlines() if x.startswith('No. Points:')));size=(len(b)-p)//n
rows=[]
for i in range(n):
 o=p+i*size;t=struct.unpack_from('<d',b,o)[0]; vals=struct.unpack_from('<'+'f'*(len(names)-1),b,o+8);d={name:vals[idx-1] for idx,name in names.items() if idx>0};rows.append((t,d['V(inn)'],d['V(out)'],abs(d['I(VDD_SRC)'])*1.8))
with (ROOT/'results/transient_response.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['time_s','vin_v','vout_v']);w.writerows((r[0],r[1],r[2]) for r in rows)

def avg(a,b):
 v=[r[2] for r in rows if a<r[0]<b];return sum(v)/len(v)
lo=avg(1e-6,4e-6);hi=avg(10e-6,20e-6)
def crossing_time(level,start,end,rising):
 for (ta,_,va,_),(tb,_,vb,_) in zip(rows,rows[1:]):
  if not (start<=ta<=end):continue
  hit=(va<level<=vb) if rising else (va>level>=vb)
  if hit and vb!=va:return ta+(level-va)*(tb-ta)/(vb-va)
 return float('nan')
metrics=[]
for name,t0,t1,a,bv,rising in [('positive',5e-6,10e-6,lo,hi,True),('negative',25e-6,30e-6,hi,lo,False)]:
 dv=abs(bv-a); y20=a+(0.2*dv if rising else -0.2*dv);y80=a+(0.8*dv if rising else -0.8*dv)
 t20=crossing_time(y20,t0,t1,rising);t80=crossing_time(y80,t0,t1,rising);sr=0.6*dv/(t80-t20)/1e6
 metrics.append((name,dv,t20,t80,sr))
summary=(f"Closed-loop follower transient, VIN 1.1 V to 1.4 V.\nInitial output plateau={lo:.6f} V; high output plateau={hi:.6f} V; simulated peak={max(r[2] for r in rows):.6f} V.\n"
 f"Peak instantaneous VDD power={max(r[3] for r in rows)*1e3:.3f} mW (quiescent OP power is in dc_summary.txt).\n"
 + ''.join(f"{name.title()} 20-80% slew={sr:.3f} V/us (DeltaV={dv:.4f} V, DeltaT={(t80-t20)*1e6:.4f} us).\n" for name,dv,t20,t80,sr in metrics))
(ROOT/'results/transient_summary.txt').write_text(summary);print(summary,end='')
# Simple standalone SVG waveform plot.
W,H=1000,500;L,R=85,960;T,B=45,425
xmin,xmax=0,60e-6;ymin,ymax=1.05,1.50
sx=lambda t:L+(R-L)*(t-xmin)/(xmax-xmin);sy=lambda v:B-(B-T)*(v-ymin)/(ymax-ymin)
pts=' '.join(f'{sx(t):.2f},{sy(v):.2f}' for t,_,v,_ in rows)
inpts=' '.join(f'{sx(t):.2f},{sy(v):.2f}' for t,v,_,_ in rows)
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="500" viewBox="0 0 1000 500">','<rect width="100%" height="100%" fill="white"/>','<style>text{font-family:Arial,sans-serif;fill:#202124}.grid{stroke:#d9dce0}.axis{stroke:#555}.out{fill:none;stroke:#1769aa;stroke-width:2}.in{fill:none;stroke:#e07a19;stroke-width:1.5;stroke-dasharray:5 4}</style>','<text x="500" y="26" text-anchor="middle" font-size="20">Closed-loop follower transient</text>']
for v in [1.1,1.2,1.3,1.4,1.5]:
 y=sy(v);svg += [f'<line class="grid" x1="{L}" y1="{y:.1f}" x2="{R}" y2="{y:.1f}"/>',f'<text x="{L-10}" y="{y+4:.1f}" text-anchor="end" font-size="12">{v:.1f}</text>']
for t in range(0,61,10):
 x=sx(t*1e-6);svg += [f'<line class="grid" x1="{x:.1f}" y1="{T}" x2="{x:.1f}" y2="{B}"/>',f'<text x="{x:.1f}" y="{B+20}" text-anchor="middle" font-size="12">{t}</text>']
svg += [f'<line class="axis" x1="{L}" y1="{T}" x2="{L}" y2="{B}"/>',f'<line class="axis" x1="{L}" y1="{B}" x2="{R}" y2="{B}"/>',f'<polyline class="in" points="{inpts}"/>',f'<polyline class="out" points="{pts}"/>','<text x="520" y="480" text-anchor="middle" font-size="14">Time (µs)</text>','<line class="out" x1="740" y1="40" x2="775" y2="40"/><text x="781" y="45" font-size="13">Vout</text>','<line class="in" x1="840" y1="40" x2="875" y2="40"/><text x="881" y="45" font-size="13">Vin</text>','</svg>']
(ROOT/'results/transient_response.svg').write_text('\n'.join(svg))
