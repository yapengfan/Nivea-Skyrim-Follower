"""Compile the V6.8 wing pigment, height, polish and transmission field for SE.
Only the two membrane shapes have donor charts. Keep the pearl root meshes.
"""
import hashlib
import json
import struct
from pathlib import Path
from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter
from port68 import by, d68, match, refs, root, det, fix_uv
from textiles import source, write, relief, target, sample

def charts():
    charts, report={},{}
    for n in ('Wing_L','Wing_R'):
        h=by[n]
        t=np.array(h.tris)
        m=match(n)
        pts,ix,tri,_,_,maps,_=d68[n]
        raw=maps['V4.4 | Dragon surface']
        # The V6.8 shape keys and triangulation differ from the SSE rest mesh.
        # The charts, however, use a single unambiguous pair per source vertex.
        assert (m>=0).all() and np.array_equal(np.unique(m),np.arange(len(pts)))
        assert np.array_equal(np.sort(m[t],axis=1),np.sort(refs(n)[1],axis=1))
        per_point=np.zeros((len(pts),2))
        per_point[ix]=raw
        assert np.array_equal(per_point[ix],raw)
        u=per_point[m[t]]
        assert u.min()>0 and u.max()<1
        sse=fix_uv(u)
        # The two sides intentionally share a projected chart. The port splits
        # tangent frames at sign changes so that opposing sides cannot cancel.
        assert (det(sse)*det(u)<0).all()
        stamp=np.asarray(h.uvs)[t]
        d0=abs(det(stamp))
        d1=abs(det(sse))
        old_area=.5*d0.sum()*4096**2
        new_area=.5*d1.sum()*2048**2
        charts[n]=sse*[1.,-1.]+[0.,1.]
        report[n]=dict(faces=len(t),sse_shape=h.name,matched_points=len(pts),old_uv_collapsed=int((d0==0).sum()),
                       new_uv_collapsed=int((d1==0).sum()),per_face_texel_area_ratio=round(new_area/old_area,3),
                       min_abs_determinant=float(d1.min()),half_sign_changes=int((det(sse)*det(u)>=0).sum()))
    return charts,report

def pigments():
    file=source/'Wing.png'
    assert hashlib.sha256(file.read_bytes()).hexdigest()=='5b39c9c53407f2ac6c7c2197c5635426a019016b3794b5c6cd34dd847a359447'
    img=Image.open(file)
    assert img.mode=='RGBA' and img.size==(2304,2112)
    # Each scalar channel is independent. Never allow the alpha data to premultiply RGB.
    donor=[np.asarray(channel.resize((2048,2048),Image.Resampling.LANCZOS),dtype='f')/255 for channel in img.split()]
    p,h,s,a=donor
    # Enhance the donor vein and filament frequencies inside the membranes.
    # Reduce sharpening at spar boundaries to avoid a bright halo.
    film=1-np.clip(gaussian_filter(s,3.2)*1.2,0,1)
    tint=p+np.clip(p-gaussian_filter(p,4.8),-.048,.048)*(.24+.69*film)
    # V6.8 material 419 Moonlit palette in linear RGB.
    keys=(.02,.34,.63,.78,.96)
    pal=np.array([[.132201,.077310,.330006],[.424221,.293453,.692475],[.692782,.580270,.900368],
                  [.853309,.768433,.980218],[.997541,.952728,1.]])
    rgb=np.stack([np.interp(tint,keys,c).astype('f') for c in pal.T],axis=-1)
    base=255*(1.055*np.power(rgb,1/2.4)-.055)
    # The source's translucency controls soft light, not a cutout. Keep the
    # membrane opaque in SE, matching the source's lit silver and lilac values.
    value=base*np.array([.957,.956,.959],dtype='f')+(.63*a*16+5*s)[:,:,None]
    shape=gaussian_filter(h,.66)
    fine=shape-gaussian_filter(shape,2.75)
    height=shape+np.clip(fine,-.037,.037)*(.32+1.72*film)
    specular=np.clip(46+67*s+16*(.32-a)+116*fine,35,144)
    normal=relief(height,specular,3.65)
    write('wing68',value)
    write('wing68_n',normal)
    return s

def main():
    uv,info=charts()
    s=pigments()
    for stem in ['wing68','wing68_n']:
        f=target/(stem+'.dds')
        blob=f.read_bytes()
        assert blob[:4]==b'DDS ' and struct.unpack_from('<II',blob,12)==(2048,2048)
        assert struct.unpack_from('<I',blob,28)[0]==12 and struct.unpack_from('<I',blob,128)[0]==98
        assert len(blob)==148+sum(((max(1,2048>>n)+3)//4)**2*16 for n in range(12))
        pixels=np.array(Image.open(f).convert('RGBA'))
        q=np.concatenate([v.mean(1) for v in uv.values()])
        spar=sample(s[:,:,None],q)[:,0]
        p=sample(pixels,q)
        ridge=p[spar>.91].mean(0)
        membrane=p[spar<.10].mean(0)
        if stem=='wing68':
            assert ridge[0]-membrane[0]>40 and ridge[1]-membrane[1]>52 and p[:,3].min()>=247
        else:
            assert ridge[3]-membrane[3]>50 and p[:,2].min()>180
        info[stem]=dict(sha256=hashlib.sha256(blob).hexdigest(),bytes=len(blob),mip_levels=12,
                        mean_spar=tuple(np.round(ridge,2)),mean_membrane=tuple(np.round(membrane,2)))
    np.savez(root/'work/wing68.npz',**uv)
    (root/'work/wing68.json').write_text(json.dumps(info,indent=2))
    print(info)

if __name__=='__main__':
    main()
