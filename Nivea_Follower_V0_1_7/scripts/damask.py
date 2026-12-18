"""Map thread height, albedo and specular response into the V4.15 atlas."""
from dressmesh import *
from scipy.ndimage import gaussian_filter,distance_transform_edt,binary_dilation
from PIL import Image,ImageDraw
from needle import sample
sw=np.load('needle.npy')
role=np.load('arm_roles.npy')[np.asarray(D[0][2])]
sleeve=(role=='Sleeve').sum(1)>=2
arm=(role=='Arm').sum(1)>=2
def sm(a,b,x):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
def line(x,w):return np.exp(-np.minimum(6,abs(x)/w)**2)
def wave(x):return np.cos(2*np.pi*x)
def band(s,d):
 h,e=sample(sw,s,d)
 outline=line(d-.38,.235)+.78*line(d-.93,.145)
 cord=line(d-.33,.093)+.74*line(d-.53,.055)+.93*line(d-.90,.071)
 stitch=(.5+.5*wave(s*3.6))*line(d-.716,.051)
 return (h+cord+stitch*.68).clip(0,1.2),(e+outline*.87+stitch*.54).clip(0,1.15)
def brocade(a,b):
 # Alternating sprigs and four-petal fleurettes.
 u=a/6.8;v=b/9.0
 U=np.abs((u+.5)%1-.5);V=np.abs((v+.5)%1-.5)
 vine=line(np.abs(U-.21+.165*wave(v)),.015)*.7
 knot=line(U+.78*V-.185,.018)
 flower=np.maximum(line(U,.033)*line(V-.083,.066),line(V,.026)*line(U-.089,.089))
 leaf=line((U-.234)-.82*(V-.26),.038)*line(V-.26,.072)
 dots=line(U-.167,.026)*line(V-.411,.024)
 return np.clip(flower+.61*knot+vine+leaf+dots,0,1.)
def dress(p,i,rgb):
 x,y,z,tag,face,s,d,L,coverage=p[:,2:].T
 a=abs(x)
 if i==0:
  ruff=sleeve[face.astype(int)]
  skin=arm[face.astype(int)]
  dr=(tag==1)|ruff
  skirt=(tag==0)&(z<81)
  front=sm(-.8,2.1,y)
  limit=np.interp(z,[68,76,82,88,94,97,99,103,105,110],[12,11.4,9.8,8.6,10.6,9.95,7.2,3.6,3.5,3.3]).astype('f')
  corset=sm(69,74,z)*sm(108,106.6,z)*sm(limit+.11,limit-1.2,a)
  corset*=np.maximum(front,.57*sm(100,96,z))
  corset*=np.maximum(sm(-15,-3,rgb[:,2]-rgb[:,0]),.88*sm(limit-.62,limit-1.92,a))
  corset=np.where(dr,0.,corset)
  on=np.maximum(np.where(dr,sm(90.7,82,z)*sm(-9,0,rgb[:,2]-rgb[:,0]),np.where(skirt,sm(.27,.87,coverage),0.)),corset)
  on=np.maximum(on,np.where(dr,sm(81,77,z),0))
  on=np.where(ruff,1.,np.where(skin,0.,on))
  scale=np.where(dr,.69,.99)*(1-.24*sm(49,67,z))
  uc=s/np.where(dr,.69,.99)
  ss=np.where(dr,a*.86-y*.6,np.where(z>72,a+.76*(7-y),np.arctan2(a,y+sm(67,0,z)*10)*(11+.24*np.maximum(70-z,0))))
  lt=np.where(dr,.86,1.)
 else:
  corset=np.zeros_like(s);on=np.ones_like(a)
  scale=.465 if i in (2,4) else .69
  uc=s/scale if i==3 else s*117/L
  ss=.75*a-.58*y
  lt=.91
 dist=d/scale
 h,e=band(uc,dist)
 h*=lt;e*=lt
 if i==0:
  princess=np.interp(z,[70,76,80,85,90,95,97,100,102,104],[7.6,6.4,5.72,5.57,6.24,6.79,6.74,4.94,2.7,.6])
  seam=np.minimum(princess-a,(104.09-z-.766*a)*.84)
  bt,haze=band((z+.25*a)*1.92,(seam+.23)*1.98)
  region=sm(71.9,76.3,z)*sm(104,101.85,z)*sm(0,2.1,a)*sm(-1.3,2.8,y)*sm(-.19,.15,seam+.23)
  edge=line(seam+.27,.073)*sm(72,76,z)*sm(103.9,102.35,z)
  region*=sm(1.2,5.2,y)
  edge*=sm(-1.3,2.5,y)
  h=np.maximum(h,.87*region*bt+.64*edge);e=np.maximum(e,.81*region*haze+.66*edge)
  h=np.maximum(h,.65*line(z-106.38,.085));e=np.maximum(e,.7*line(z-106.4,.155))
 twill=.48*wave(3.55*ss+z*.8)+.52*wave(3.09*z-ss*.86)
 jac=brocade(ss+.21*np.sin(z*.166),z+.37*np.cos(.28*ss))*(1-sm(0,.35,h))
 lace=sm(6.,1.5,dist)
 fac=sm(0.,.43,corset)
 base=rgb@np.array([.24,.66,.10],dtype='f')
 if i==0:
  base=np.where(ruff,186+.17*(base-187),base)
  base=np.where(skirt,.57*base+.43*(189+12*sm(-9,10,y)),base)
 else:base=189.+.53*(base-188)
 pearl=np.maximum(196.+.69*(base-190.)+5*fac,159+fac*4)
 satin=np.stack((pearl+1.0,pearl-1.8,pearl+8.1),axis=1)
 satin+=np.outer(sm(211,163,base)+lace*.65,[-3.,-3.8,5.9])
 satin+=np.outer(jac,[14.2,12.3,16.2])
 satin-=np.outer(jac*(1-2*jac),[8.3,9.4,4.2])
 satin+=np.outer(twill,[1.45,1.45,1.55])
 satin-=np.outer(e,[48.,52.,28.])
 satin+=np.outer(h,[84.,87.,70.])
 satin+=np.outer(lace,[-4.5,-5.6,1.4])
 mix=np.clip(on,0,1)
 color=rgb+(satin-rgb)*mix[:,None]
 height=(.046*twill+.188*jac+.82*h-.185*e)*mix
 shine=48+(21+23*jac+96*h+8*twill-12*e)*mix
 if i==0:
  # Keep the garment thread off the arm even where the original colour bake crossed its border.
  amount=skin*sm(75.75,78,z)*sm(90,85,z)*sm(16,21,a)
  tint=176+.46*(base-171)+7*sm(-3,2,y)
  armcolor=np.stack([tint+5,tint-6,tint-2],axis=1)
  color+=(armcolor-color)*amount[:,None]
  mix=np.maximum(mix,amount)
 return color.clip(0,255),height,shine,mix
def bake():
 n=4096
 orig=np.array(Image.open('../padded/silk.png').convert('RGB'))
 out=orig.copy()
 height=np.zeros((n,n),'f')
 spec=np.full_like(height,48)
 mask=np.zeros_like(height,bool)
 locked=Image.new('L',(n,n))
 draw=ImageDraw.Draw(locked)
 for i,(name,v,t,u,f,w) in enumerate(D):
  if f!='silk.dds' or i in [0,2,3,4]:continue
  q=np.array(u)*[n,-n]+[-.5,n-.5]
  for tri in q[np.array(t)].round().astype(int):draw.polygon(tri.ravel().tolist(),fill=1)
 locked=np.array(locked)>0
 for i in [0,2,3,4]:
  pix=np.load('relocated_%d.npy'%i,mmap_mode='r')
  shifts=np.load('shifts.npz')[str(i)]
  for j in range(0,len(pix),196608):
   p=np.array(pix[j:j+196608])
   x,y=p[:,:2].astype(int).T
   dx,dy=shifts[p[:,6].astype(int)].T
   moved=(dx!=0)|(dy!=0)
   c,z,s,a=dress(p,i,orig[(y-dy).clip(0,4095),(x-dx).clip(0,4095)].astype('f'))
   active=((a>.001)|moved)&(~locked[y,x])
   locked[y[~active],x[~active]]=True
   y=y[active];x=x[active]
   mask[y,x]=True;out[y,x]=(c[active]+.5).astype('uint8');height[y,x]=z[active];spec[y,x]=s[active]
  print(i,mask.sum(),flush=True)
 ext=binary_dilation(mask,iterations=6)&~locked&~mask
 yy,xx=np.nonzero(ext)
 src=distance_transform_edt(~mask,return_distances=False,return_indices=True)
 v,u=src[:,yy,xx]
 for arr in [height,spec,out]:arr[yy,xx]=arr[v,u]
 del src
 dy,dx=np.gradient(gaussian_filter(height,.69))
 inv=127.5/np.sqrt(1+dx*dx+dy*dy)
 normal=np.uint8(np.clip(np.stack([128-dx*inv,128-dy*inv,128+inv,spec],axis=2)+.5,0,255))
 normal[~(mask|ext)]=[128,128,255,48]
 Image.fromarray(out).save('silk.png',compress_level=2)
 Image.fromarray(normal).save('silk_n.png',compress_level=2)
 np.save('coverage',mask|ext)
if __name__=='__main__':bake()
