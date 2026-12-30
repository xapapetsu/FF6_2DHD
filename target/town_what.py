"""Which named thing is at a pixel of a picture: [PLACE=upper] town_what.py cx,cy,cz px,py [px,py ...]"""
import numpy as np, os, sys, math
P_=os.environ.get('PLACE','town'); O=os.environ['FF6_MAPS']+'/narshe'+'_'*(P_!='town')+P_*(P_!='town')+'/'; cx,cy,cz=map(float,sys.argv[1].split(',')); T,N=[],[]
for p in [p for p in ('gate','west','east','things','ground','rocks','faces') if os.path.exists(O+f'part_{p}.npz')]: q=np.load(O+f'part_{p}.npz'); n=q['names']; T.append(q['tri'].astype(np.float32)); N.append(np.char.add(np.char.add(n[q['own']],' k'),q['kind'].astype(int).astype(str)))
T=np.concatenate(T); N=np.concatenate(N); c=T.mean(1); k=(abs(c[:,0]-(cx-512))<330)&(abs(c[:,1]-(512-cy))<330); T,N=T[k],N[k]
D=120/math.tan(math.radians(12)); p=math.radians(42); piv=np.array((cx-512,512-cy,cz)); eye=piv+(0,-D*math.cos(p),D*math.sin(p)); f=(piv-eye)/D; r=np.array((1.,0,0)); u=np.cross(r,f)
A=T[:,0]; e1=T[:,1]-A; e2=T[:,2]-A
for a in sys.argv[2:]:
    x,y=map(float,a.split(',')); d=f+r*((x-960)/540*math.tan(math.radians(12)))+u*((540-y)/540*math.tan(math.radians(12))); d/=np.linalg.norm(d); h=np.cross(d,e2); det=(e1*h).sum(1); det=np.where(abs(det)<1e-9,1e-9,det); s=eye-A; U=(s*h).sum(1)/det; q=np.cross(s,e1); V=(q*d).sum(1)/det; t=(e2*q).sum(1)/det; ok=np.where((U>=0)&(V>=0)&(U+V<=1)&(t>1))[0]; ok=ok[np.argsort(t[ok])]; out=[]
    for i in ok[:9]:
        w=eye+d*t[i]
        if not out or out[-1][0]!=N[i]: out.append((str(N[i]),round(w[0]+512,1),round(512-w[1],1),round(w[2],1)))
    print(a,out[:4])
