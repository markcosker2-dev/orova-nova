import sys, json, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
spec=json.load(open(sys.argv[1])); out=sys.argv[2]
k=Kokoro('/home/claude/kokoro_dl/kokoro-v1.0.onnx','/home/claude/kokoro_dl/voices-v1.0.bin')
SR=24000; GAP=0.2; t=0.05; voice=[np.zeros(int(0.05*SR))]; starts=[]; words=[]; cfgs=[]; trans=[]
T=spec['trans']
def addwords(show,hi,s,e,bi,hook=False):
    show=show.split(); hi=set(x.upper() for x in hi)
    for j,w in enumerate(show):
        wt=-0.4+0.05*j if hook else s+(e-s)*0.85*j/max(1,len(show))
        words.append({'w':w,'t':round(wt,3),'beat':bi,'hi':w.upper() in hi})
nb=len(spec['beats'])
for i,b in enumerate(spec['beats']):
    a,sr=k.create(b['say'],voice='am_michael',speed=spec.get('speed',1.0),lang='en-us')
    nz=np.where(np.abs(a)>0.01)[0]; a=a[max(0,nz[0]-400):nz[-1]+1200]; d=len(a)/SR
    start=t; t0=0.0 if i==0 else t
    if i>0: trans.append(T[i-1])
    sp=b.get('split')
    if sp:
        m=start+d*sp['at']
        starts.append(t0); cfgs.append(b['cfg']); addwords(b['show'],b['hi'],start,m,len(cfgs)-1,i==0)
        trans.append('zoom'); starts.append(m); cfgs.append(sp['cfg']); addwords(sp['show'],sp['hi'],m,start+d,len(cfgs)-1)
    else:
        starts.append(t0); cfgs.append(b['cfg']); addwords(b['show'],b['hi'],start,start+d,len(cfgs)-1,i==0)
    voice.append(a); g=GAP if i<nb-1 else 1.0
    voice.append(np.zeros(int(g*SR))); t=start+d+g
bounds=[[round(s,3),round(starts[j+1] if j+1<len(starts) else t,3)] for j,s in enumerate(starts)]
sf.write(out+'_voice.wav',np.concatenate(voice),SR)
json.dump({'duration':round(t,3),'bounds':bounds,'words':words,'motion':{'label':spec['label'],'beats':cfgs,'trans':trans}},open(out+'_plan.json','w'))
print(spec['slug'],'total',round(t,2),[round(b[1]-b[0],2) for b in bounds])
