"""Photosensitivity check. ffmpeg -i VIDEO -vf scale=36:64,format=gray -f rawvideo F.raw; flash_check.py F.raw   (keep the worst window under 25%)"""
import numpy as np, sys
a=np.fromfile(sys.argv[1],np.uint8).reshape(-1,64*36)/255.; lin=a**2.2
def events(m,th):
    hi=lo=m[0]; d=0; ev=[]
    for i,v in enumerate(m):
        hi=max(hi,v); lo=min(lo,v)
        if d>=0 and hi-v>=th: ev.append(i); d=-1; lo=v; hi=v
        elif d<=0 and v-lo>=th: ev.append(i); d=1; hi=v; lo=v
    return np.array(ev)
worst=lambda e: max([((e>=x)&(e<x+24)).sum() for x in e] or [0])
m=lin.mean(1); e=events(m,.1); print('whole picture (linear light):',[round(x/24,2) for x in e],'max changes/s',worst(e))
e=events(a.mean(1),.05); print('gamma .05 (sensitive):',[round(x/24,2) for x in e],'max/s',worst(e))
# local: share of picture with >3 flashes (>=7 changes) of .1 linear within any second
n=np.array([worst(events(lin[:,k],.1)) for k in range(lin.shape[1])]); print('area with >6 changes in 1 s: %.1f%%'%(100*(n>6).mean()),'limit 25%')
t=np.array([0,1,0,1,0,1,0,1]*6)*.5; print('self-test on a strobe:',worst(events(t,.1)))
z=np.abs(np.diff(a,axis=0)).mean(1)==0; w=np.where(z)[0]/24; print('identical neighbours between',w.min().round(1),'and',w.max().round(1),'s; before 55 s:',(w<55).sum())
# at each half second: share of the picture with >6 changes in the following second
E=[events(lin[:,k],.1) for k in range(lin.shape[1])]; r=[]
for s in range(0,len(a),6):
    x=np.mean([((q>=s)&(q<s+24)).sum()>6 for q in E]); r.append((s/24,x))
print('worst one-second window: %.1f%% of picture'%(100*max(x for _,x in r)),'| windows over 10%:',' '.join('%.2f:%.0f%%'%(s,100*x) for s,x in r if x>.10))
