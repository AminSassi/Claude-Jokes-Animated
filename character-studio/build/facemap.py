import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
out=sys.argv[-1]; B=bpy.data.objects['Body']; me=B.data; fs=np.empty(len(me.polygons),int); me.attributes['fset'].data.foreach_get('value',fs); co=vco(me)
rng=np.random.default_rng(3); pal=rng.random((110,3))*.8+.1; a=me.color_attributes.new('C','FLOAT_COLOR','CORNER'); ls=np.array([p.loop_total for p in me.polygons]); c=np.repeat(np.c_[pal[fs],np.ones(len(fs))],ls,0); a.data.foreach_set('color',c.ravel())
m=bpy.data.materials.new('m'); m.use_nodes=True; n=m.node_tree.nodes.new('ShaderNodeVertexColor'); n.layer_name='C'; m.node_tree.links.new(n.outputs[0],m.node_tree.nodes['Principled BSDF'].inputs[0]); me.materials.append(m)
for k in (2,3,7,8,22,17): 
    ids=set(); [ids.update(me.polygons[i].vertices) for i in np.nonzero(fs==k)[0]]; p=co[list(ids)]; print('INFO',k,'col',pal[k].round(2),p.min(0).round(3),p.max(0).round(3))
# profile along the centre line of the face
f=co[(np.abs(co[:,0])<.0015)&(co[:,1]<-.05)&(co[:,2]>1.47)]; f=f[np.argsort(f[:,2])]
z=np.arange(1.505,1.62,.003); print('INFO prof',[(round(float(q),3),round(float(f[(np.abs(f[:,2]-q)<.0016),1].min()),4)) for q in z if (np.abs(f[:,2]-q)<.0016).any()])
c=studio((800,800),12); shoot(c,(0,-.75,1.60),(0,-.05,1.60),out+'/f1.png',100); shoot(c,(.0,-.4,1.55),(0,-.05,1.548),out+'/f2.png',160)
