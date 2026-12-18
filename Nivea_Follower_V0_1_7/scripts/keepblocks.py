import numpy as np
from pathlib import Path
file=Path('Data/textures/Nivea01/silk.dds')
original=(Path('../fit16')/file).read_bytes()
result=bytearray(file.read_bytes())
assert len(result)==len(original) and original[128:132]==result[128:132]
mask=np.load('coverage.npy');offset=148
for l in range(13):
 n=max(4,4096>>l)
 if n>4:
  keep=~mask.reshape(n//4,4,n//4,4).any(axis=(1,3)).ravel()
  c=np.frombuffer(result,dtype='uint8',offset=offset,count=n*n).reshape(-1,16)
  o=np.frombuffer(original,dtype='uint8',offset=offset,count=n*n).reshape(-1,16)
  c[keep]=o[keep]
  if not l:print(int(keep.sum()),'untouched 4x4 color blocks')
  mask=mask.reshape(n//2,2,n//2,2).any(axis=(1,3))
 offset+=n*n
assert len(result)==offset
file.write_bytes(result)
