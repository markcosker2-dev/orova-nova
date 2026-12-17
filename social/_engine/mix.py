import sys,json,numpy as np,soundfile as sf
r=sys.argv[1]; SR=48000; rng=np.random.default_rng(7)
ev=json.load(open(f'frames/{r}/events.json')); total=ev['total']
v,vsr=sf.read(f'reels/{r}_voice.wav'); v=np.interp(np.arange(int(len(v)*SR/vsr))/SR*vsr,np.arange(len(v)),v)
N=int((total+0.3)*SR); out=np.zeros(N)
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def lp(x,k): return np.convolve(x,np.ones(k)/k,'same')
def whoosh(): n=int(0.45*SR); x=lp(rng.standard_normal(n),12); t=np.arange(n)/n; return x*np.sin(np.pi*t)**2*0.9
def hit(): n=int(0.35*SR); t=np.arange(n)/SR; f=160*np.exp(-t*18)+50; return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.002,0.09)
def tick(): n=int(0.06*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*1900*t)*env(n,0.001,0.012)*0.6
def pop(): n=int(0.12*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*(600+2400*t)*t)*env(n,0.002,0.03)
S={'open':hit,'flood':lambda:np.pad(hit()*0.6,(0,int(0.1*SR)))+whoosh(),'travel':whoosh,'badge':pop}
db=lambda d:10**(d/20)
for e in ev['ev']:
    s=S.get(e['name'],tick)(); s=s/np.max(np.abs(s)); i=int(max(0,e['t'])*SR); s=s[:max(0,N-i)]
    out[i:i+len(s)]+=s*db(-24 if e['name']!='badge' else -30)
# music: 100 bpm kick + hat + soft bass
bpm=100; beat=60/bpm; mus=np.zeros(N)
for k in range(int(total/beat)+1):
    i=int(k*beat*SR); kk=hit(); kk=kk[:max(0,N-i)]; mus[i:i+len(kk)]+=kk
    j=int((k+0.5)*beat*SR); n=int(0.05*SR)
    if j+n<N: mus[j:j+n]+=lp(rng.standard_normal(n),2)*env(n,0.001,0.01)*0.5
    bn=int(beat*SR); t=np.arange(bn)/SR; notes=[55,55,65.4,49]; b=np.sin(2*np.pi*notes[(k//2)%4]*t)*env(bn,0.01,0.25)*0.6
    b=b[:max(0,N-i)]; mus[i:i+len(b)]+=b
mus=mus/np.max(np.abs(mus))*db(-30); fade=np.ones(N); fl=int(0.8*SR); fade[-fl:]=np.linspace(1,0,fl); mus*=fade
vv=np.zeros(N); vv[:min(N,len(v))]=v[:N]; vv=vv/np.max(np.abs(vv))*db(-3)
mix=vv+out+mus; mix=np.tanh(mix*1.1)/1.1
sf.write(f'reels/{r}_mix.wav',mix,SR); print(r,'mixed',round(total,2))
