"""Bake a common ornament atlas, including DirectX normals and specular in alpha."""
import numpy as np,sys
sys.path.insert(0,'../deps')
from PIL import Image
W=2048
cells={'fringe':(0,0,2,2),'band':(2,0,2,1),'braid':(2,1,2,1),'cut':(0,2,1,1),'pearl':(1,2,1,1),'silver':(2,2,1,1),'drop':(3,2,1,1),'cord':(0,3,2,1),'chain':(2,3,2,1)}
pad=.06
def bake():
 col=np.zeros((W,W,3),'uint8');norm=np.zeros((W,W,4),'uint8')
 for k,(x,y,w,h) in cells.items():
  x*=512;y*=512;w*=512;h*=512
  v,u=np.mgrid[:h,:w].astype('f')
  u=((u+.5)/w-pad)/(1-2*pad);v=((v+.5)/h-pad)/(1-2*pad)
  rgb=np.zeros((h,w,3),'f')
  a=u*0+.58;z=u*0
  def paint(f,c,s=None,b=0.):
   nonlocal a,z
   for i in range(3):rgb[:,:,i]+=f*(c[i]-rgb[:,:,i])
   if s is not None:a+=f*(s-a)
   z+=b*f
  def ramp(x,l,r):
   t=np.clip((x-l)/(r-l),0,1)
   return t*t*(3-2*t)
  def line(x,w):return np.exp(-(x/w)**2)
  def wave(x):return np.cos(x*2*np.pi)
  def dist(x):return abs((x+.5)%1-.5)
  silver=[207,203,222];hi=[255,252,255];low=[87,72,113];lilac=[171,157,201]
  def wire(d,r):
   paint(line(d,r*1.65),low,.26,-.52)
   paint(line(d,r)**1.1,silver,.73,.83)
   paint(line(d+r*.23,.36*r),hi,.82,.32)
  if k=='fringe':
   # Thread bundles, fine flyaway strands, shaded collar and wrapped silver head.
   p=u+.0018*wave(7*u+.4*v)+.001*wave(15*u-.73*v)
   f=wave(19*p+.025*wave(3*v))*.47+wave(42*p)*.32+wave(68*p)*.33+wave(113*p)*.20+wave(158*p)*.14
   paint(1,[225,216,244],.26)
   paint(.46*ramp(v,.64,1)+.48*line(v-.21,.083),[133,108,171])
   paint(.26*line(v-.44,.20),hi)
   z+=f*.53
   rgb+=f[:,:,None]*40
   paint(.48*line(v-.99,.014),[113,90,141],.21)
   cap=ramp(v,.222,.209)
   paint(cap,[174,165,199],.67)
   paint(cap*(.42+.36*wave(12*u)+.11*wave(36*u)),hi,.78)
   z*=1-.82*cap
   paint(.48*cap*line(v-.144,.03),[99,87,137],.44)
   for b in [.053,.082,.162,.2]:wire(v-b,.009)
   wire(v-.178-.013*wave(u*14),.0034)
  elif k=='band':
   d=abs(v-.50)
   paint(1,[224,219,240],.26)
   paint(.61*ramp(d,.13,.51),[144,123,177])
   # woven diamonds and silver selvedge
   grain=wave(235*u+28*v)*wave(92*v-38*u)
   rgb+=grain[:,:,None]*6;z+=.113*grain
   curve=dist(6*u)*.86
   paint(.46*line(d-abs(curve-.215),.021),[156,132,180],.38,.27)
   paint(.45*line(d-abs(curve-.215)-.023,.013),hi,.42,.18)
   paint(line(dist(12*u)*2+d,.085),hi,.68,.4)
   for e,r in [(.437,.027),(.325,.009)]:wire(d-e,r)
   paint(line(d-.367,.012)*ramp(wave(66*u),-.58,-.05),hi,.44,.44)
  elif k=='braid':
   paint(1,[212,205,224],.59)
   paint(.32+.23*wave(v),[148,136,169])
   p=u*39+v*1.4+.15*wave(v*2)
   ribs=wave(p)+.33*wave(2*p)+.4*wave(93*u-3*v)
   rgb+=ribs[:,:,None]*8;z+=ribs*.14
   paint(line(u,.07)*.47+line(u-1,.07)*.45,low,.38)
   paint(line(dist(v*2),.056),[153,138,184],.46)
   paint(line(dist(v*2-.085),.028),hi,.67,.15)
  elif k in ('cut','drop'):
   X=(u-.5)*2;Y=(v-.5)*2
   r=(abs(X)+abs(Y)) if k=='cut' else np.hypot(X,Y)
   if k=='drop':r=np.maximum(abs(X)*.57+abs(Y)*.88,np.hypot(X*.92,Y*.8))
   angle=np.arctan2(Y,X)
   sides=np.floor(angle*4/np.pi)
   phase=angle*4/np.pi-sides
   paint(1,[134,112,188],.70)
   paint(.9*ramp(Y,-.8,.8),[213,199,252])
   facet=.5+.5*wave((sides+(r>.44+dist(phase)*.55)*2)*.31)
   paint(.7*facet,[255,248,255],.77)
   paint((phase<.48)*.45,[124,105,182],.62)
   paint(.56*line(r-.56,.09),[107,87,152])
   paint(.91*line(Y+.39+.44*X,.063)*line(X+.18,.4),hi,.90)
   paint(.89*line(np.hypot(X-.16,Y-.28),.13),hi,.83)
   paint(.68*ramp(r,.79,.98),[85,62,119])
   wire(r-.93,.045)
   paint(ramp(r,.985,1.08),[211,201,226],.62)
   z+=np.maximum(0,1-r)*15+facet*.4
  elif k=='pearl':
   paint(1,[172,154,198],.51)
   paint(.96*line(v-.37,.34),[255,247,252])
   paint(.74*line(v-.86,.11),[218,209,250])
   paint(.34*line(v-.68,.052),[213,188,206])
   paint(line(dist(u-.39),.063)*line(v-.26,.127),hi,.62)
  elif k=='silver':
   paint(1,silver,.66)
   paint(.65*line(v-.23,.13)+.51*line(v-.80,.055),hi,.76)
   paint(.53*line(v-.70,.054)+.36*line(v-.025,.033),low,.49)
   paint(.37*line(v-.87,.11),lilac)
   z+=.04*wave(101*v+wave(3*u))
  elif k=='cord':
   paint(1,[172,157,196],.51)
   paint(.48*line(dist(v-.36),.17),hi,.64)
   paint(.47*line(dist(v-.86),.14),[115,97,147],.32)
   d=dist(u*46-v*3)
   paint(.46*line(d,.074),low,.38,-.52)
   paint(.52*line(d-.136,.058),hi,.64,.11)
   z+=.088*wave(u*175-v*11)
  else:
   paint(1,[207,199,225],.61)
   paint(.68*line(v-.34,.21),hi,.75)
   paint(.58*line(v-.84,.15),low,.47)
   d=dist(u*42+v*.19)
   paint(.69*line(d,.094),low,.30,-.68)
   paint(.9*line(d-.134,.082),hi,.84,.47)
   paint(.32*line(d-.275,.07),lilac,.43)
  dy,dx=np.gradient(z);n=np.stack([-dx,-dy,np.ones_like(dx)],axis=2)
  n/=np.linalg.norm(n,axis=2,keepdims=True)
  col[y:y+h,x:x+w]=np.uint8(np.clip(rgb+.5,0,255))
  norm[y:y+h,x:x+w]=np.uint8(np.clip(np.dstack([n*.5+.5,a])*255+.5,0,255))
 Image.fromarray(col).save('finery.png',compress_level=2)
 Image.fromarray(norm).save('finery_n.png',compress_level=2)
if __name__=='__main__':bake()

