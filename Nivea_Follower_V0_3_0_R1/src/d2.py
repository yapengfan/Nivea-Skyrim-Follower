"""Frozen D2 data adapter for regression tests only."""
"""Daily 02. Immutable R1 input. Append dialogue under the running D1 quest."""
from pathlib import Path
import sys, json, hashlib, csv, re, struct
from collections import Counter,defaultdict
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parents[1]
R1=ROOT/'r1'
sys.path[:0]=[str(R1/'src'),str(R1/'vendor'),str(R1/'vendor/papyrus')]
import dialog as first
from routes import P,U,Z,I,record,records,group,fields,name,c,cond,identity,following,player,quest,PLUGIN
from plugin import wavpath
from catalog import read,write,require,sha
from inspect_pex import PexReader
BASE=ROOT/'baseline/inputs/NiveaFollower_SE_0.2.8_R01_D2_NFF_EN_ZH_TEST_Full.zip'
BASESHA='94d7c428a6a3a63d29b1917f404b0df4e38efb61b5fe320d9fff01176b31e8ac'
DIST=ROOT/'d2'
DATA=ROOT/'build/Data'
QA=ROOT/'qa'
HAND=ROOT/'data/handoff'
FULL='NiveaFollower_SE_0.2.8_R01_D2_NFF_EN_ZH_TEST_Full.zip'
Q=first.Q
CTRL='Scripts/NivD1Controller.pex'
ALIAS='Scripts/NivD1Player.pex'
rows=read(ROOT/'d2/integration.tsv')
conditions={r['LineID']:r for r in rows}
def at(r):
    t=conditions[r['LineID']]
    return {'D2-01':0,'D2-02':110}[t['Batch']]+int(t['IndexInBatch'])
D={at(r):r for r in rows}
idx={r['LineID']:n for n,r in D.items()}
def meta(n):return conditions[D[n]['LineID']]
STAGE={n:int(meta(n)['MinStage']) for n in D}
OPEN={n:tuple(k for k,x in D.items() if x['RequiresHeard']==r['LineID']) for n,r in D.items() if r['Node']=='开口'}
REPLY={m:n for n,p in OPEN.items() for m in p}
FOLLOW={n:idx[r['RequiresHeard']] for n,r in D.items() if r['Node'].startswith('下次')}
CROSS={n:first.slot[r['RequiresHeard']] for n,r in D.items() if r['RequiresHeard'].startswith('NV_D1_')}
TALK=[n for n,r in D.items() if r['Mode']=='主动闲聊']
IDLE=[n for n in D if n not in REPLY and n not in TALK]
RARE=[n for n in D if D[n]['Repeat']=='RARE']
times={r['LineID']:{'DecodedSeconds':r['Seconds']} for r in rows}
def tag(n):return 1000+n
def iid(n):return 0x01002000+n
def topic(n):return 0x01002200+n
def branch(n):return 0x01002100+n
def frag(n):return f'NivD2I{n:03}'
def ed(n):return f'ND2R{n:03}' if n in REPLY else 'ND2Talk' if n in TALK else 'ND2Idle'
def voice(n):return wavpath('NivD1',ed(n),iid(n))[:-4]+'.fuz'
