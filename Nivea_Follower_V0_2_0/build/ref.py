import sys
sys.path.insert(0,'src')
from esp import *
master=Path('D:/V6.1/iniRePather-Skyrim/StockGame/Data/Skyrim.esm')
src=master.read_bytes()
def show(k,i,d):
 print(k,hex(i),name(d),' '.join(a+'='+(b.hex() if len(b)<128 else str(len(b))+'bytes') for a,b in fields(d) if a!='EDID')[:800])
ids=set()
dial=0
info=0
hello=0
for k,i,f,d,g in records(src,choose={'DIAL','DLBR','QUST','GLOB','VTYP','AVIF'}):
 n=name(d)
 if n in ('DialogueFollower','PlayerFollowerCount','WaitingForPlayer','FemaleUniqueDelphine','FemaleYoungEager'): show(k,i,d)
 if k=='DLBR' and 'dialoguefollower' in n.lower():show(k,i,d)
 if k=='DIAL':
  dial=n
  if 'dialoguefollower' in n.lower():show(k,i,d);info=1
  else: info=0
  if b'HELO' in d and not hello:show(k,i,d);hello=1
 if k=='INFO' and info:
  if 'VMAD' in dict(fields(d)):show(k,i,d);info=0
 if k=='QUST' and 'dialogue' in n.lower() and len(d)<180 and b'INDX' in d and len(ids)<2:show(k,i,d);ids.add(i)

