import sys,numpy as np; sys.path.insert(0,'../build')
import contact_audit as A; from scipy.spatial import cKDTree
Solid=A.Solid
def go(mod,todo,closet=None,wear=()):
    A.load(mod,closet,list(wear)); A.tucked()
    for mv,f in todo:
        an=next(a for a in A.G.j['animations'] if a['name']==mv); ov={}
        for c in an['channels']:
            sa=an['samplers'][c['sampler']]; ti=A.G.acc(sa['input'])[:,0]; v=A.G.acc(sa['output']); i=min(np.searchsorted(ti,f/30-1e-4),len(ti)-1); ov.setdefault(c['target']['node'],{})[c['target']['path']]=v[i].astype(float)
        R=A.pose(A.world(ov))
        for a,b,ia,ib in A.TUCK:
            P,B,N=R[a][0][ia],R[b][0][ib],R[b][1][ib]; N=N/np.linalg.norm(N,axis=1)[:,None]; d,i=cKDTree(B).query(P,k=4,distance_upper_bound=.03); ok=np.isfinite(d).all(1); e=np.where(ok,((P[:,None]-B[np.where(ok[:,None],i,0)])*N[np.where(ok[:,None],i,0)]).sum(2).min(1),0)*1000; j=np.argsort(-e)[:6]; r=A.REST[a][0][ia]; print(mv,f,'verts out >1mm',int((e>1).sum()),'of',len(e),'| rest pos (x,y up,z front)',[(r[k].round(3).tolist(),round(float(e[k]),1),round(float(d[k,0]*1000),1)) for k in j]); print('   rim y',A.REST[b][0][ib][:,1].max().round(3))

if __name__=='__main__':
    go('woman_test.glb',[('Sit',0),('Run',8)])
    a,b,ia,ib=A.TUCK[0]; P=A.REST[a][0]; B,N=A.REST[b]; N=N/np.linalg.norm(N,axis=1)[:,None]
    q=ib[np.abs(B[ib][:,0])<.03]; q=q[B[q][:,2]>.05]; q=q[np.argsort(-B[q][:,1])][:24]; print('waistband centre front, by height'); [print(B[k].round(3).tolist(),N[k].round(2).tolist()) for k in q]
