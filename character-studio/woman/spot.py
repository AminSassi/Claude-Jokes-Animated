import sys,numpy as np; from rayhit import *
G=A.Glb('woman_test.glb'); C=A.Glb('test_closet_woman.glb'); ms=[m for m in meshes(C,G) if m[0].startswith('Top_Tee')]; n,V,J,w,F,jj,ib=ms[0]; seen={}
for mv,t,cx,cy in (('Jog',.5,131,147),('Run',.27,126,127)):
    P=posed(G,ms,mv,t)[0][1]; a,b,c=P[F[:,0]],P[F[:,1]],P[F[:,2]]; u,v=b-a,c-a
    for y in np.arange(cy-6,cy+6.1,.5):
        for x in np.arange(cx-8,cx+8.1,.5):
            o,d=cam([.35,1.35,1.5],[0,1.1,.12],28,1,x/256*2-1,1-y/256*2); h=np.cross(d,v); q=(u*h).sum(1); q=np.where(abs(q)<1e-14,1e-14,q); s=o-a; X=(s*h).sum(1)/q; k=np.cross(s,u); Y=(k*d).sum(1)/q; T=(v*k).sum(1)/q; ok=np.nonzero((X>=0)&(Y>=0)&(X+Y<=1)&(T>0))[0]
            if len(ok): i=ok[T[ok].argmin()]; 
            if len(ok) and np.cross(u[i],v[i])@d>0: seen.setdefault((mv,int(i)),0)
for (mv,i) in list(seen)[:14]: e=V[F[i]]; print(mv,'tri',i,'rest',e.mean(0).round(4),'edges',(np.linalg.norm(e-np.roll(e,1,0),axis=1)*1000).round(1),[{G.N[jj[q]]['name']:round(float(z),3) for q,z in zip(J[r],w[r]) if z>.005} for r in F[i]])
