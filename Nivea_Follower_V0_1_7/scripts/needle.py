"""Thread swatches in fabric space: lily, lozenge, cording and pearl knot."""
import sys;sys.path.insert(0,'../local17')
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from math import pi
size=52
wid=13
def stroke(field,pts,w,brightness=1,leaf=0,ring=0):
 # Variable-width cubic thread laid in stitched arcs with contrasting selvedge.
 points=np.array(pts)
 t=np.linspace(0,1,210)[:,None]
 if len(pts)==2:q=points[0]+t*(points[1]-points[0])
 else:q=((1-t)**3*points[0]+3*(1-t)**2*t*points[1]+3*(1-t)*t**2*points[2]+t**3*points[3])
 a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
 r=w*(np.sin(pi*t.ravel())**.76*.94+.06) if leaf else np.repeat(w,len(q))
 margin=.095
 for (x,y),b,dis in zip(q,r,a):
  p=int(x*size);h=int(y*size);d=int((b+margin)*size)+2
  x0=max(0,p-d);x1=min(field.shape[1],p+d+1);y0=max(0,h-d);y1=min(field.shape[0],h+d+1)
  if x1<=x0 or y1<=y0:continue
  Y,X=np.ogrid[y0:y1,x0:x1]
  distance=np.sqrt((X/size-x)**2+(Y/size-y)**2)
  if ring:distance=np.abs(distance-ring)
  r0=distance-b;F=field[y0:y1,x0:x1];m=(r0<F[:,:,0])
  F[:,:,0][m]=r0[m];F[:,:,1][m]=brightness*(.55+.45*np.cos(1.55*distance[m]/b)**2)
  F[:,:,2][m]=dis
def pearl(f,x,y,r):
 stroke(f,[(x,y),(x,y)],r,1.19)
def make():
 f=np.full((size*7,wid*size,3),20.,'f')
 for side in [-1,1]:
  def lay(p,w=.078,l=1,leaf=0):
   stroke(f,[(6.5+side*x,y) for x,y in p],w,l,leaf)
  # Two rising scrolls frame a lily and return into its calyx.
  lay([(0,1.12),(2.0,.84),(3.1,3.05),(6.5,2.76)],.080)
  lay([(0,1.39),(2.1,1.18),(3.4,3.71),(6.5,3.04)],.043,.94)
  lay([(1.12,1.61),(3.38,1.55),(3.42,4.34),(2.1,3.91)],.071)
  lay([(2.1,3.91),(1.43,3.70),(2.06,3.02),(2.37,3.42)],.068)
  lay([(.07,1.59),(1.2,1.77),(1.5,3.08),(.95,3.71)],.245,1.08,1)
  lay([(.07,1.59),(.7,1.97),(.75,2.79),(.95,3.71)],.053)
  lay([(1.43,2.22),(1.69,2.65),(1.95,2.66),(2.48,2.73)],.146,.92,1)
  lay([(2.81,2.48),(3.6,2.96),(3.28,4.34),(4.71,4.81)],.056)
  lay([(3.5,3.72),(3.17,4.35),(3.51,5.19),(3.18,5.51)],.157,1.02,1)
  lay([(3.61,3.93),(4.04,4.22),(4.34,3.63),(5.11,3.60)],.175,.92,1)
  lay([(3.88,2.0),(4.33,1.35),(4.91,1.35),(5.42,1.37)],.152,.96,1)
  lay([(6.5,1.1),(5.54,1.65)],.062)
  lay([(5.54,1.65),(6.5,2.42)],.062)
  lay([(6.5,1.39),(6.13,1.67)],.045)
  lay([(6.13,1.67),(6.5,2.02)],.045)
  lay([(6.5,3.35),(5.72,4.13)],.065)
  lay([(5.72,4.13),(6.5,5.47)],.065)
  lay([(6.5,3.91),(6.25,4.24)],.043)
  lay([(6.25,4.24),(6.5,4.85)],.043)
  lay([(0,3.5),(.49,4.48)],.063)
  lay([(.49,4.48),(0,5.76)],.063)
  for x,y,r in [(3.08,1.56,.14),(2.45,1.32,.076),(3.67,1.74,.086),(1.59,4.19,.107),(1.1,4.62,.076),(5.11,5.11,.082),(5.51,5.53,.052),(2.84,5.71,.074),(.68,3.91,.074)]:
   pearl(f,6.5+x*side,y,r)
 for x in [0,13]:
  pearl(f,x,5.85,.102)
  pearl(f,x,6.23,.060)
 stroke(f,[(6.5,1.51),(6.56,2.14),(6.51,2.9),(6.5,3.42)],.275,1.09,1)
 stroke(f,[(6.5,4.12),(6.5,4.91)],.12,1.1,1)
 pearl(f,6.5,6.09,.132)
 pearl(f,6.5,6.55,.06)
 r,light,dist=f.transpose(2,0,1)
 a=np.clip(.52-r*32,0,1)
 shadow=np.exp(-np.maximum(0,r+.012)**2/.0097)
 raised=a*(.6+.42*light+.12*np.sin(2*np.pi*dist*7.5))
 edge=gaussian_filter(shadow,(1.55,1.55),mode=['nearest','wrap'])
 return np.asarray([gaussian_filter(k,(1.48,1.48),mode=['nearest','wrap']) for k in [raised,edge]])
def sample(sw,u,v):
 coords=(v*size%10000,(u%wid)*size)
 return [map_coordinates(x,coords,order=1,mode='grid-wrap',prefilter=False)*(v<6.91)*(v>.5) for x in sw]
if __name__=='__main__':
 np.save('needle',make())


