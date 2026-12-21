"""Flag frames whose outer 3 px are much darker than just inside them (an unpainted strip at a frame edge).
Usage: python scripts/edge_scan.py VIDEO. Prints the frame count, then any flagged runs; no runs means a clean film."""
import subprocess, numpy as np, sys
W,H=270,480
p=subprocess.Popen(['ffmpeg','-v','error','-i',sys.argv[1],'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE)
i=0; flags=[]
while True:
    b=p.stdout.read(W*H)
    if len(b)<W*H: break
    f=np.frombuffer(b,np.uint8).reshape(H,W).astype(float)
    for name,edge,inner in (('top',f[0:3],f[12:20]),('bot',f[-3:],f[-20:-12]),('left',f[:,0:3],f[:,10:16]),('right',f[:,-3:],f[:,-16:-10])):
        e,n=edge.mean(),inner.mean()
        if e<18 and n-e>25: flags.append((i,name,round(e),round(n)))
    i+=1
print('frames',i)
from itertools import groupby
for k,grp in groupby(flags,key=lambda x:x[1]):
    pass
# compress consecutive runs
runs=[]
for fr,name,e,n in flags:
    if runs and runs[-1][1]==name and fr-runs[-1][2]<=2: runs[-1][2]=fr
    else: runs.append([fr,name,fr,e,n])
for a,name,b,e,n in runs: print(f'{name} {a/24:.2f}-{b/24:.2f}s edge {e} inner {n}')
