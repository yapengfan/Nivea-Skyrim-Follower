"""Bake the 6.8 horn pigment ramp, green relief and gloss on the periodic UV charts."""
from textiles import write,relief,root,np
from scipy.ndimage import gaussian_filter
if __name__=='__main__':
 src=np.load(root/'work/keratin.npy')
 assert src.shape==(2304,1536,4)
 # Reduce the 3:2 source with antialiasing and periodic U.
 d,h,l,c=gaussian_filter(src,(.96,1.32,0),mode=['nearest','wrap','nearest']).reshape(2304,512,3,4).mean(2)[np.arange(1024)*2304//1024+1].transpose(2,0,1)
 ramp=np.array([[.18893,.12792,.34595],[.69508,.62204,.81144],[1.,.98502,.97802]])
 rgb=np.stack([np.interp(d,[.039,.548,.951],ch) for ch in ramp.T],axis=-1)
 write('ivory68',255*(1.055*rgb**(1/2.4)-.055))
 write('ivory68_n',relief(h,26+54*l+52*c,1.2))
