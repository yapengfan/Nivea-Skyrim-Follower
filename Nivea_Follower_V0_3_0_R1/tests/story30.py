"""Exercise the compiled quest through the shipped VMAD functions. Native facts via Walk."""
from q30trip import *
def plan(j):
    p={n:edges[(j%2) if len(edges)>1 else 0] for n,edges in OUT.items()}
    if j>=2:p[8]=13
    p[25]=35 if j==0 else 36
    p[27]=38 if j==1 else 39
    p[12]=19 if j==0 else 20
    return p
def state(e):
    return copy.deepcopy(tuple(e.s['q30'+k] for k in ('Node','Seq','Current','Taken','Once','Values','Played','Read','Memory','Captions','Cues','Post1','Post2','BookPhase')))
def stable(e):
    return copy.deepcopy(tuple(e.s[k] for k in ('b6Level','b6Travel','b6Points','r8Node','r8Wedding','r8Accepted','r8Friends','t9Played','t9Taken','t9Done','t9Cursor','t9Map','t9Wish','t9Time')))
def expected(plan,marks):
    # Traverse the original JSON directly, independent of pending opcodes, scripts and plugin builders.
    node='A10'; values={};actions=[];voice=[];messages=[];nodes=[];history=[]
    while node!='DONE':
        nodes.append(node)
        for cue in G['cues']:
            if cue['node']==node:messages.append(0x6300+UIID[cue['before']])
        for row in G['parts']:
            if row['key']!=node:continue
            if row['guard']:
                field,token=row['guard'].split('=')
                if values[field]!=token:continue
            ref=row['ref']
            if row['type']=='line':
                for m in G['memories']:
                    if m['base']==ref and marks:ref=m['variant']
                voice.append(VID[ref])
            elif row['type']=='caption':messages.append(0x6200+CI[ref])
            else:messages.append(0x6100+TI[ref])
        r=plan[ND[node]]
        action=G['routes'][r-1]
        assert action['src']==node
        actions.append(r)
        if action['write']:
            k,v=action['write'].split('=');values[k]=v
        node=action['dst']
    return nodes,actions,voice,messages+[0x630D],values

def trip(j,interrupt=False):
    routes=plan(j);marks=j==2
    nodes,actions,voices,boxes,values=expected(routes,marks)
    e=Walk()
    if marks:
        for i in (6,8,20,44):e.s['t9Played'][i]=5
    e.s['r8Friends']=True;e.s['r8Node']=8
    frozen=stable(e);audible=[];calls=[];seen=[];linked=0;reloads=0;doors=set()
    for step in range(190):
        if e.head()==52:break
        n=e.head();s=e.s
        if not seen or seen[-1]!=T[n]['key']:seen.append(T[n]['key'])
        if not e.gate():
            site=e.run('Q30Wanted')
            doors.add(site)
            if site!=3:
                e.walk('DPOST' if site!=4 else 'WH')
                assert not e.gate(),('wrong place',n,site)
            e.walk(site,backup=j>=2,restore=interrupt)
        if e.gate() in (601,602):
            e.facts['getcurrentgametime']+=2.0;e.reopen(False)
        code=e.gate()
        assert code,('missing gate',e.debug())
        if linked:assert linked==code,('link',linked,code)
        linked=0
        if interrupt:
            if code in V:
                e.startline(code)
                if code%2:
                    e.endline(code,True)
                else:
                    e.menu(False);e.endline(code)
                assert not s['q30Played'][code]
            elif code in TEXTS:
                e.prompts=[1]
                before=state(e)
                e.choose(code)
                assert state(e)==before,('closed text',code)
                e.shown.pop()
            e.reopen()
            assert e.gate()==code,('restore',code,e.debug())
            reloads+=1
        prior=state(e)
        if code in V:
            e.line(code);audible.append(code);linked=NEXT[code]
        elif code in TEXTS:e.choose(code)
        else:
            assert code==500+n,(code,n)
            r=routes[n];calls.append(r)
            e.choose(r);linked=LEAD[r]
            assert s['q30Taken'][n]==r,('commit',n,r,e.debug())
            saved=state(e);e.choose(r);assert state(e)==saved
            if r==71:
                e.books=0;e.choose(r)
        assert prior!=state(e)
        if s['q30Node']!=52:
            target=TRAVEL.get(s['q30Node'],s['q30Node']) if not s['q30Current'] else s['q30Node']
            assert e.objectives=={target},(e.objectives,target)
        assert stable(e)==frozen
    assert seen==nodes and calls==[r for r in actions if r!=AUTO]
    assert e.shown==boxes,(e.shown,boxes)
    assert voices==audible and set(coverage(e.s['q30Played']))==set(audible)
    assert {v-0x6100 for v in boxes if 0x6100<v<0x6200}==set(coverage(e.s['q30Read']))
    assert coverage(e.s['q30Once'])==list(range(1,12))
    assert coverage(e.s['q30Captions'])==list(range(1,12)) and coverage(e.s['q30Cues'])==[10,11,12]
    assert all(s['q30Values'][STATE[k]]==VALUES[k].index(v)+1 for k,v in values.items())
    assert s['q30Taken']==[0]+[routes[n] if T[n]['key'] in nodes else 0 for n in T]
    assert e.grants==1 and e.finished and e.stage==210 and not e.objectives
    e.reopen();e.choose(71);assert e.books==0 and e.grants==1 and not e.gate()
    assert e.globals[0x6802]==1 and not e.s['q30Busy']
    return dict(nodes=seen,routes=actions,voices=audible,messages=boxes,stages=e.logs,reloads=reloads,goals_after=len(e.objectives),grants=e.grants,marks=marks,backup=j>=2,travel_gates=sorted(doors))

class Journey30(unittest.TestCase):
    def test_complete_routes(self):
        normal=[trip(j)for j in range(4)]
        interrupted=[trip(j,True)for j in range(4)]
        for a,b in zip(normal,interrupted):
            assert {**a,'reloads':b['reloads']}==b
        def union(k):return {n for x in normal for n in x[k]}
        self.assertEqual(union('voices'),set(V));self.assertEqual(union('nodes'),set(ND))
        self.assertEqual(union('routes'),set(E))
        self.assertEqual(union('messages'),set(map(message,TEXTS))|{0x630D})
        (QA/'journeys30.json').write_text(json.dumps(dict(straight=normal,interrupted=interrupted,controller=sha((DATA/CTRL).read_bytes()),restores=sum(x['reloads'] for x in interrupted),game=False),indent=2)+'\n')
    def test_entry_and_conflicts(self):
        e=Walk(1)
        self.assertFalse(e.gate())
        for level in (2,3):
            e.s.update(b6Level=level,r8Friends=True,r8Node=8)
            e.reopen(False)
            self.assertEqual(e.gate(),1)
        for k,v in [('opened',13),('r8Node',28),('r8Node',16),('r8Node',33),('r8Active',2),('t9Focus',6),('line',102)]:
            old=e.s[k];e.s[k]=v;e.run('Q30Publish');self.assertEqual(e.gate(),0,k)
            e.s[k]=old
        for fact in ['issneaking','isonmount','isincombat','isalerted','isswimming','getcurrentscene','isweapondrawn']:
            e.facts[fact]=True;e.run('Q30Publish');self.assertFalse(e.gate(),fact);e.facts[fact]=False
        e.menus.add('BarterMenu');e.run('Q30Publish');self.assertFalse(e.gate())
        e.menus.clear();e.menu(True)
        e.startline(1,HERO);self.assertEqual(e.stage,0)
        self.assertFalse(e.logs)
    def test_pause_dismiss_return(self):
        e=Walk()
        for wanted in (19,29,35):
            for _ in range(175):
                if e.head()==wanted:break
                e.advance()
            self.assertEqual(e.head(),wanted)
            before=state(e);e.menu(False)
            e.facts[NIV,'getactorvalue']=1;e.menu(True);self.assertFalse(e.gate())
            e.menu(False);e.facts[NIV,'getactorvalue']=0;e.facts[NIV,'isplayerteammate']=False
            e.run('OnUpdate');e.menu(True);self.assertFalse(e.gate())
            e.menu(False);e.facts[NIV,'isplayerteammate']=True;e.run('OnUpdate')
            e.menu(True);self.assertTrue(e.gate())
            self.assertEqual(state(e),before)
    def test_deadline_and_one_receipt(self):
        e=Walk()
        for seq,r,stamp,site in [(1,22,'q30Post1','DPOST'),(2,65,'q30Post2','WPOST')]:
            node=ND[E[r]['src']]
            for _ in range(180):
                if e.head()==node:break
                e.advance()
            self.assertEqual(e.head(),node)
            when=e.s[stamp];self.assertGreater(when,0)
            before=state(e);e.walk(site)
            for delta in (0,1.9999):
                e.facts['getcurrentgametime']=when+delta;e.reopen()
                self.assertEqual(e.gate(),600+seq);e.choose(600+seq)
                self.assertEqual(e.shown[-1],0x6307+seq)
                e.choose(r);self.assertEqual(state(e),before)
            e.facts['getcurrentgametime']=when+2.0;e.reopen()
            self.assertEqual(e.gate(),500+node);e.choose(r)
            done=state(e);e.choose(r);e.choose(16 if seq==1 else 64);self.assertEqual(state(e),done)
            self.assertEqual(e.s[stamp],when)
        self.assertGreaterEqual(e.s['q30Post2'],e.s['q30Post1']+2)
    def test_cross_location_cannot_skip(self):
        e=Walk()
        for r in [9,23,28,31,46,56]:
            e.until(500+ND[E[r]['src']]);before=state(e)
            e.walk('WH')
            e.choose(r);self.assertEqual(state(e),before)
            e.walk(E[r]['at']);e.choose(r)
            self.assertEqual(e.s['q30Taken'][ND[E[r]['src']]],r)
            if r in (31,46):
                self.assertEqual(e.gate(),0)
                self.assertEqual(e.shown.count(0x630A),0)
    def test_no_stale_answer_or_scene_commit(self):
        e=Walk()
        e.line(1);e.line(2)
        e.choose(2,HERO);self.assertEqual(e.gate(),501)
        e.facts['isincombat']=True;e.choose(1);self.assertFalse(e.s['q30Taken'][1])
        e.facts['isincombat']=False;e.reopen();e.choose(1)
        self.assertEqual(e.gate(),3)
        e.choose(2);e.startline(4);self.assertFalse(e.s['q30Playing'])
        e.startline(3);e.facts['getparentcell']=777;e.endline(3)
        self.assertFalse(e.s['q30Played'][3])
        e.walk('WH',True,True);self.assertEqual(e.gate(),3)
        e.line(3);self.assertFalse(e.s['q30Played'][4])
    def test_native_link_dispatch(self):
        e=Walk();e.startline(1)
        e.facts['getcurrentrealtime']+=float(TIMES[1]['DecodedSeconds'])
        e.startline(2);e.run(speakfn(1,1),NIV,pex=S)
        self.assertEqual(e.s['q30Playing'],2)
        e.endline(2);self.assertEqual(e.gate(),501)
    def test_guarded_snapshot(self):
        for node,expected_ids,cases in [(6,(15,16),[([],1),([20],2)]),(24,(60,61),[([6],1),([7,8],1),([6,8],2)]),(51,(123,124),[([],1),([44],2)])]:
            for marks,want in cases:
                e=Walk()
                for i in marks:e.s['t9Played'][i]=3
                e.s.update(q30Node=node,q30Seq=2 if node==6 else 1)
                e.s['q30Values'][41]=1;e.run('Q30Normalize')
                self.assertEqual(e.s['q30Current'],expected_ids[want-1])
                e.s['t9Played']=[3 if want==1 else 0]*56
                e.run('Q30Normalize');self.assertEqual(e.s['q30Current'],expected_ids[want-1])
        e=Walk();e.s.update(q30Node=51,q30Seq=1,t9Played=[5]*56)
        e.s['q30Values'][41]=2;e.run('Q30Normalize');self.assertEqual(e.s['q30Current'],125)
    def test_sequential_captions_and_cancel(self):
        e=Walk()
        for _ in range(135):
            if e.head()==37 and e.s['q30Current'] in V:break
            e.advance()
        e.prompts=[0,1]
        e.advance()
        self.assertEqual(e.shown[-2:],[0x6205,0x6206])
        self.assertTrue(e.s['q30Captions'][5]);self.assertFalse(e.s['q30Captions'][6])
        e.reopen();self.assertEqual(e.gate(),306)
        e.prompts=[0,0,0]
        e.choose(306);self.assertEqual(e.shown[-3:],[0x6206,0x6207,0x6208])
        self.assertEqual(e.s['q30Captions'][1:9],[True]*8)
    def test_close_mid_read(self):
        e=Walk();e.until(201)
        before=state(e)
        def close(e,m):e.menu(False);return 0
        e.click=close;e.choose(201);self.assertEqual(state(e),before)
        e.click=None;e.menu(True);self.assertEqual(e.gate(),201)
        self.assertFalse(e.globals.get(0x6802,0))
        e.choose(201);self.assertEqual(e.gate(),503)
        self.assertEqual(e.globals[0x6802],1)
    def test_receipt_archive_and_proof(self):
        e=Walk();e.until(551)
        e.reject=True;e.choose(71)
        self.assertFalse(e.finished);self.assertFalse(e.s['q30Once'][11])
        e.reopen();self.assertEqual(e.gate(),551)
        e.books=1;e.reject=False;e.choose(71)
        self.assertEqual(e.grants,0);self.assertTrue(e.finished)
        e.books=0;e.reopen();e.choose(71);self.assertEqual(e.grants,0)
        before=state(e);i=len(e.shown)
        pages=coverage(e.s['q30Read'])
        self.assertFalse(any(n in pages for n in (4,12,14,16)))
        e.prompts=[0]*(len(pages)-1)+[1,2];e.choose(604)
        self.assertEqual(e.shown[i:],[0x6400+j for j in pages+[pages[-2]]])
        self.assertEqual(state(e),before)
    def test_forked_saves(self):
        a=Walk();b=Walk()
        for e,r in [(a,1),(b,2)]:
            e.line(1);e.line(2);e.choose(r);e.menu(False)
        for e,v in [(a,3),(b,4),(a,3)]:
            e.run('Restore');e.menu(True);self.assertEqual(e.gate(),v);e.menu(False)
    def test_migrate_029(self):
        e=Walk();e.menu(False)
        e.s['t9Played'][6]=4;e.s['t9Done'][5]=9;e.s['t9Cursor'][7]=-33
        e.s.update(b6Level=3,r8Node=8,r8Friends=True)
        old=stable(e)
        for k in list(e.s):
            if k.startswith('q30'):
                e.s[k]=None if isinstance(e.s[k],list) else 0
        e.run('Restore')
        self.assertEqual(stable(e),old);self.assertFalse(e.s['q30Node'])
        self.assertFalse(e.logs);self.assertFalse(e.finished)
        self.assertEqual((e.s['tuneFriendTime'],e.s['tuneTrustTime']),(10800,54000))
    def test_updates_and_latent_handoff(self):
        e=Walk();e.menu(False)
        for _ in range(4):e.run('OnUpdate')
        self.assertFalse(e.logs);self.assertEqual(e.gate(),1)
        e.menu(True);e.startline(1);e.run('OnUpdate');e.endline(1)
        self.assertEqual(e.gate(),2)
        e.line(2);e.choose(1)
        self.assertEqual(e.s['q30Linked'],3)
        e.s['q30Busy']=True;e.globals[0x6801]=0
        waits=[]
        def late(obj,t):
            waits.append(t)
            if len(waits)==2:e.s['q30Busy']=False
        e.handlers['waitmenumode']=late
        e.startline(3);self.assertEqual(len(waits),2);self.assertEqual(e.s['q30Playing'],3)
        e.endline(3);e.menu(False)
        self.assertFalse(e.s['q30Busy'])
        self.assertEqual(e.s['q30Linked'],0)
        e.s['clock']+=151
        e.run('OnUpdate');self.assertEqual(e.s['line'],-1)
        self.assertFalse(e.s['q30Busy'])
    def test_no_replay_after_book_or_caption(self):
        e=Walk()
        e.until(201);e.choose(201)
        page=e.s['q30Read'][:];before=state(e)
        e.reopen();e.choose(201);self.assertEqual(state(e),before)
        self.assertEqual(e.s['q30Read'],page)
        e.until(533);e.prompts=[1];e.choose(47)
        self.assertEqual(e.gate(),410)
        e.reopen();e.choose(410)
        self.assertTrue(e.s['q30Cues'][10]);self.assertEqual(e.gate(),78)
        e.until(538);e.prompts=[1];e.choose(55)
        self.assertEqual(e.gate(),411);self.assertTrue(e.s['q30Once'][6])
        before=state(e);e.reopen();e.choose(55);self.assertEqual(state(e),before)
        e.choose(411);self.assertTrue(e.s['q30Cues'][11])
    def test_old_content_restore_and_speech(self):
        from private9 import script
        e=Walk();at_site(e,'WPOST');e.reopen(False)
        e.run('Fragment_0',NIV,pex=script(17))
        from private9 import times as oldTimes
        e.facts['getcurrentrealtime']+=float(oldTimes[17]['DecodedSeconds'])
        e.run('Fragment_1',NIV,pex=script(17));e.menu(False);e.run('Restore')
        self.assertEqual(e.s['t9Cursor'][5],-17)
        at_site(e,'WH');e.keywords.clear();e.menu(True);self.assertEqual(e.globals.get(0x4105,0),0)
        self.assertEqual(e.globals.get(0x6801),1)
        e.run(speakfn(1,0),NIV,pex=S)
        self.assertTrue(e.s['q30Busy'])
        e.menu(False);e.run('Restore')
        self.assertEqual(e.s['t9Cursor'][5],-17)
        self.assertFalse(e.s['q30Busy'])
        self.assertEqual(e.s['q30Current'],1)
    def test_debug_overlay_separate(self):
        e=Walk(1);e.globals[0x800]=51;e.menu(False);e.run('OnUpdate')
        self.assertFalse(e.s['q30Node']);self.assertNotIn(('', 'Q30LabTick'),vm.C.funcs)
        with patch.object(vm,'C',PexReader((ROOT/'build/Lab'/CTRL).read_bytes())):
            for n in T:
                e=Walk(1);e.menu(False);e.globals[0x800]=n;e.run('Q30LabTick')
                self.assertEqual(e.s['q30Node'],n)
                self.assertTrue(e.gate(),n);self.assertFalse(e.s['q30HasPages'])
                e.globals[0x800]=99;e.run('Q30LabTick')
                self.assertFalse(e.gate())
if __name__=='__main__':unittest.main(verbosity=2)
