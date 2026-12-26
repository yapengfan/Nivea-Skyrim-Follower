"""Seat the existing symbols against R1 support triangles, in SSE coordinates.
Run after staging the optimized geometry and before rebuilding the mesh.
"""
import numpy as np
import json
from port68 import by, select, out
body='GPT_Body_Hair_Costume'
mounts={
 'Blossom | Temple.L':['Head and hair | connected shell','Temple | knot and pendant.L','Silver filaments | Fringe','V410 | Temple.L','Silver filaments | Temple'],
 'Blossom | Waist.L':[body,'Waist | left knot and lariat','418 | Waist • chased bezels and crystal drops','Waist | draped chain','418 | Waist • interlocked oval links'],
 'Blossom | Waist.R':[body,'Waist | right knot and drops','Waist | draped chain','418 | Waist • interlocked oval links','418 | Silk trim • Waist | right knot and drops'],
 'Blossom | Armlet.L':['Sleeve | upper flounce.L',body],
 'Blossom | Armlet.R':['Sleeve | upper flounce.R',body],
 'Blossom | Hem.L':[body,'Dress | diagonal hem motifs.L'],
 'Blossom | Side hem.R':[body,'Dress | lower hem motifs.R'],
 'Shoe | toe knot.R':['Shoe | Pearl satin.R'],
 'Shoe | toe knot.L':['Shoe | Pearl satin.L'],
}
def mesh(n):
    h=by[n];v=np.asarray(h.verts)
    result=select(n,h)
    k=result[0] if result is not None else np.asarray(h.tris)
    return v[k]
def frame(n,verts):
    c=verts.mean(0)
    _,_,r=np.linalg.svd(verts-c,full_matrices=False)
    z=r[2]
    if 'Armlet' in n: goal=[-1 if n.endswith('.L') else 1,0,0]
    else:goal=[0,1,0]
    if np.dot(z,goal)<0:z=-z
    if 'toe knot' in n:
        z=np.array([0,.70,.714]);z/=np.linalg.norm(z)
    x=np.cross(z,np.eye(3)[np.argmin(abs(z))]);x/=np.linalg.norm(x)
    return c,np.stack([x,np.cross(z,x),z],axis=1)
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def against(a,b):
    # Signed clearance across the intersection of two projected triangles:
    # extrema lie on contained corners or a crossing between projected edges.
    lo=a.min((0,1))-[0,0,2.]
    hi=a.max((0,1))+[0,0,2.]
    b=b[((b.min(1)<=hi)&(b.max(1)>=lo)).all(1)]
    if len(b)==0:return None
    i,j=np.where(((a.min(1)[:,None,:2]<=b.max(1)[None,:,:2])&
                  (a.max(1)[:,None,:2]>=b.min(1)[None,:,:2])).all(2))
    if not len(i):return None
    A=a[i];B=b[j];points=[]
    for sign,F,G in ((1,A,B),(-1,B,A)):
        p=F-G[:,:1]
        u=G[:,1:2]-G[:,:1];v=G[:,2:]-G[:,:1]
        d=cross(u,v)
        r=cross(p,v)/np.where(abs(d)>1e-13,d,np.nan)
        s=cross(u,p)/np.where(abs(d)>1e-13,d,np.nan)
        points.append(np.where((r>=-1e-7)&(s>=-1e-7)&(r+s<=1.0000001),
                            (p[...,2]-r*u[...,2]-s*v[...,2])*sign,np.nan))
    for k in range(3):
        u=np.roll(A,-1,axis=1)-A
        v=B[:,[(k+1)%3]]-B[:,[k]]
        p=B[:,[k]]-A
        d=cross(u,v)
        r=cross(p,v)/np.where(abs(d)>1e-13,d,np.nan)
        s=cross(p,u)/np.where(abs(d)>1e-13,d,np.nan)
        points.append(np.where((r>=0)&(r<=1)&(s>=0)&(s<=1),
                               -p[...,2]+r*u[...,2]-s*v[...,2],np.nan))
    dp=np.concatenate(points,axis=1)
    dp=dp[np.isfinite(dp).any(1)]
    if not len(dp):return None
    return np.nanmin(dp,1),np.nanmax(dp,1)
def scan(n,ss):
    obj=mesh(n)
    c,q=frame(n,np.unique(obj.reshape(-1,3),axis=0))
    a=(obj-c)@q
    regions={}
    for name in ss:
        pair=against(a,(mesh(name)-c)@q)
        if pair is not None:regions[name]=pair
    return q[:,2],regions

def plan():
    offsets={}
    for n,ss in mounts.items():
        axis,regions=scan(n,ss)
        print(n,[(k,round(float(d.min()),4),int(np.sum((d<=0)&(e>=0)))) for k,(d,e) in regions.items() if d.min()<.6])
        # R1 already seats the shoe diamonds in the satin and the earring
        # stem crosses the lower temple emblem. Preserve these actual contacts.
        if 'toe knot' in n or 'Temple' in n:
            assert any(((d<=0)&(e>=0)).any() for d,e in regions.values())
            continue
        anchor=min(regions,key=lambda k:regions[k][0].min())
        d,e=regions[anchor]
        start=float(d.min())
        # Gentle contact of the back rail instead of coplanar faces.
        target=-.024
        depth=start-target
        if 'Hem.L' in n:assert start<-.1
        else:assert start>.025
        assert abs(depth)<.26
        touch=(d<=depth)&(e>=depth)
        assert touch.any()
        assert all(a.min()-depth>0 for k,(a,b) in regions.items() if k!=anchor)
        offsets[n]=(-depth*axis).round(8).tolist()
        print('moving',offsets[n],'target',target,anchor,'contact pairs',int(touch.sum()))
    return offsets
if __name__=='__main__':
    offsets=plan()
    assert len(offsets)==6
    (out/'work/seats68.json').write_text(json.dumps(offsets,indent=2),encoding='utf8')
