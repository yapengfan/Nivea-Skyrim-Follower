"""One editorial source, fixed allocation, and an explicit fail-closed integration list."""
from pathlib import Path
import csv
import hashlib
import json
import sys
from collections import Counter
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT/'inputs'
PREVIOUS = ROOT/'vendor'
sys.path.insert(0, str(PREVIOUS))
TABLE = ROOT / 'data/Nivea_Daily_01.tsv'
BUILD = ROOT / 'build'
REPORT = ROOT / 'qa'
FULL = 'NiveaFollower_SE_0.2.6_R1_D1_NFF_EN_ZH_TEST_Full.zip'
def sha(b):
    return hashlib.sha256(b).hexdigest()
def require(value, reason):
    if not value:
        raise ValueError(reason)
def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))
def write(path, rows):
    with path.open('w', encoding='utf-8', newline='') as stream:
        out = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter='\t', lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
def baseline():
    path=BASE/'NiveaFollower_SE_0.2.5_D1_NFF_EN_ZH_TEST_Full.zip'
    require(sha(path.read_bytes())=='c1e7701cf6c15e08eea81dc00f88314790dfe4a4e227387e57e94dfa04c9a482','Wrong V0.2.5 baseline')
    with ZipFile(path) as z:
        return {k:z.read(k) for k in z.namelist()}

rows = read(TABLE)
allocation = ROOT/'data/slots.tsv'
if not allocation.exists() and __name__ == '__main__':
    require(sha(TABLE.read_bytes())=='5a12ba9b8df419dfd72c3f589a8fc167d49876449a089361f1029bf784a9f68b','First allocation requires original TSV')
    write(allocation, [dict(Slot=i, LineID=r['LineID']) for i,r in enumerate(rows,1)])
slot = {r['LineID']:int(r['Slot']) for r in read(allocation)}
D = {slot[r['LineID']]:r for r in rows}
HELLO = (11,1,3,4)
TALK = (10,8,2)
OPEN = {n:tuple(i for i,x in D.items() if x['RequiresHeard']==r['LineID']) for n,r in D.items() if r['Node']=='开口'}
REPLY = {r:o for o,pair in OPEN.items() for r in pair}
AFTER = {n:slot[r['RequiresHeard']] for n,r in D.items() if r['Node'].startswith('下次')}
FRIEND = {n for n,r in D.items() if r['MinBond']=='挚友'}
IDLE = tuple(sorted(set(D)-set(REPLY)-set(HELLO+TALK)))
LIVE = set(HELLO+TALK+IDLE) | set(REPLY)
OLD = set((1,2,3,4,8,*range(13,28),52,53,54,130,132,134,137,141,145,146,159,160,164,165))

def verify_source():
    require((len(LIVE),len(REPLY),len(OPEN),len(AFTER),len(IDLE),len(OLD))==(174,52,26,12,115,34),'D1 counts')
    require(len(rows)==len(D)==len(slot)==174 and set(D)==set(range(1,175)), 'Slot table mismatch')
    require(len(set(slot)&{r['LineID'] for r in read(PREVIOUS/'lines.tsv')})==0, 'Legacy ID collision')
    require(len(read(PREVIOUS/'lines.tsv'))==37, 'Legacy catalogue changed')
    require(Counter(r['Node'] for r in rows)==dict(单句=57,开口=26,接话A=26,接话B=26,下次A=6,下次B=6,初到=9,地标=9,再来=9),'Node count')
    require(Counter(r['MinBond'] for r in rows)==dict(旅伴=160,挚友=14),'Bond count')
    for n,r in D.items():
        require(r['VoiceEN'].strip() and r['ResponseZH'].strip() and r['TriggerZH'].strip(), r['LineID'])
        require(bool(r['PlayerEN'])==bool(r['PlayerZH'])==r['Node'].startswith('接话'), 'Mismatched player text')
        require(n in LIVE and r['MinBond'] in ('旅伴','挚友'),'Missing bond')
        if r['RequiresHeard']:
            parent=slot[r['RequiresHeard']]
            require(D[parent]['GroupID']==r['GroupID'] and parent!=n,'Bad prerequisite')
            if n in REPLY or n in AFTER:
                require(parent==REPLY.get(n,AFTER.get(n)), 'Active line lacks a matching runtime gate')
        if n in REPLY or n in AFTER:
            require(bool(r['RequiresHeard']), 'Missing prior line')
    for r in rows:
        if r['Node']=='开口':
            require(sorted(x['Node'] for x in rows if x['RequiresHeard']==r['LineID'])==['接话A','接话B'],'Branch pair')
    source = ROOT/'local/input/Nivea_Daily_01.zip'
    if source.exists():
        with ZipFile(source) as z:
            require(z.read(TABLE.name)==TABLE.read_bytes() and json.loads(z.read('Nivea_Daily_01.json'))==rows, 'Archive variant drift')
    print(f'D1: 174 voice lines, 52 unvoiced choices, 37 legacy IDs separate. Build: {len(LIVE)} active, {len(rows)-len(LIVE)} reserved.')
if __name__=='__main__':
    verify_source()
