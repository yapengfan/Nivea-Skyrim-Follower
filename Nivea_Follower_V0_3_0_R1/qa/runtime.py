"""Small fail-closed interpreter for the subset of SE PEX emitted by this release.
Native APIs below are fixtures. Does not emulate Skyrim timing, rendering or dialogue UI.
"""
import sys
from pathlib import Path
import operator,math
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'r1/src'))
from dialog import *
D2ROOT=Path(__file__).resolve().parents[1]
DATA=D2ROOT/'build/Data'
REPORT=D2ROOT/'qa'
sys.path.insert(0,str(PREVIOUS/'papyrus'))
from inspect_pex import PexReader

opmap=dict(imul=operator.mul,idiv=lambda a,b:int(a/b),imod=lambda a,b:a-int(a/b)*b,fdiv=operator.truediv,eq=operator.eq,lt=operator.lt,lte=operator.le,gt=operator.gt,gte=operator.ge,
           iadd=operator.add,fadd=operator.add,isub=operator.sub,fsub=operator.sub,
           fmul=operator.mul,strcat=lambda a,b:str(a)+str(b))
def load(tag):return PexReader((DATA/'Scripts'/(tag+'.pex')).read_bytes())
C=load('NivD1Controller')
A=load('NivD1Player')
class Engine:
    def __init__(self):
        self.s={name:(value if value is not None else {'Int':0,'Bool':False,'Float':0.0}.get(t))
                for name,t,_,value in C.vars}
        self.s.update({name:(v if v is not None else False) for name,t,_,v in A.vars})
        self.handlers={}
        self.calls=[]
        self.used=set()
        self.facts={'getmodbyname':2,'getanimationvariablefloat':0.0,'getlightlevel':0.0,'getsurfacematerialtype':'','getlandmaterialtype':'','getdistance':180,'getcurrentrealtime':50.0,'getcurrentgametime':10.5,
            'is3dloaded':True,'isplayerteammate':True,'getfactionrank':0,'getstage':20,
            'getparentcell':100,'getcurrentlocation':101,'getactorvalue':0,'getquestitems':[],
            'haslos':True,'getcombatstate':0,'getsleepstate':0,'getcurrentweather':501,'isininterior':True,
            'getclassification':0,'getcurrentweathertransition':1.0,'ismovementcontrolsenabled':True,
            'isactivatecontrolsenabled':True,'getitemcount':1,'isrunning':True,'getactorbase':111,
            (0x1a67e,'getparentcell'):0x165a3}
        self.globals={}
        self.menus=set()
        self.keywords={0x1cb87,0x937a2}
        self.run('OnInit')
    def external(self,obj,fn,args):
        f=fn.lower()
        if f in self.handlers:return self.handlers[f](obj,*args)
        if (obj,f) in self.facts:return self.facts[obj,f]
        if f=='getplayer':return 0x14
        if f=='getformfromfile':return 'controller' if args[0]==0xc00 and args[1]=='NiveaFollower.esp' else args[0]
        if f=='getowningquest':return 'controller'
        if f=='getform':return args[0]
        if f in ('getformex','getformfromfile'):return args[0]
        if f=='randomint':return args[0]
        if f=='randomfloat':return args[0]
        if f=='sqrt':return math.sqrt(args[0])
        if f=='floor':return math.floor(args[0])
        if f=='pow':return args[0]**args[1]
        if f in ('getpositionx','getpositiony','getpositionz','getanglex','getangley','getanglez','getspeed','queryStat'.lower(),'getgoldamount','getsitstate','getlevel','getav','getbaseactorvalue','getactorvaluemax','getlocklevel','gettype','getheadingangle','getcurrentstageid','getcrimegold','getwarmthrating','getnumitems'):return self.facts.get(f,0)
        if f in ('getcurrentcrosshairref','getmenucontainer','getfurniturereference','findclosestreferenceoftypefromref','findclosestreferenceofanytypeinlistfromref','getobjectunderfeet','getlinkedref','getclosestactorfromref','getbaseobject','getparentlocation','getfactionowner','getcrimefaction','getcombatTarget'.lower(),'getwornform','getequippedweapon','getequippedshield','getequippedspell','getactorcause','getformbyid','getassociatedquest','getrace','getplayerlastRiddenHorse'.lower()):return self.facts.get(f)
        if f in ('getname','getdisplayname','getstate','getstring','getactivegamebryoanimation'):return self.facts.get(f,'')
        if f.startswith('findall') or f.startswith('getall'):return self.facts.get(f,[])
        if f in ('unregisterforupdate','removeallinventoryeventfilters'):return None
        if f in ('getparentcell','getworldspace') and (obj,f) in self.facts:return self.facts[obj,f]
        if f=='getformid':return obj
        if f=='haskeyword':return args[0] in self.keywords
        if f=='ismenuopen':return args[0] in self.menus
        if f=='setvalue':self.globals[obj]=args[0];return None
        if f=='getvalue':return self.globals.get(obj,0)
        if f=='abs':return abs(args[0])
        if f.startswith(('registerfor','unregisterfor')) or f in ('trace','addinventoryeventfilter','waitmenumode'):return None
        if (obj,f) in self.facts:return self.facts[obj,f]
        if f in self.facts:return self.facts[f]
        if f in ('getcurrentscene','getdialoguetarget','getactorowner','getfactionowner','getworldspace','getspell'):return None
        if f in ('getactiveassociatedquests','getcontainerforms','getcombatallies','getcombattargets','getactorsbysprocessinglevel'):return []
        if f in ('getalias','getaliasbyid','getkiller','getdoordestination','getvendorfaction','getvendorfactioncontainer','getactorreference','getreference','getequippedshout','getcurrentpackage','getassociatedform','getfaction','getparentlocation','getlocation','getlinkedref','getcommandingactor','getequippedammo','getnthform','getcontainer','getvoiceType'.lower()):return None
        if f in ('getweight','getopenstate','getequippeditemtype','getcurrentdestructionstage','getdestructionstage','getavpercentageother','getoffersservices','getcrimegoldviolent','getcrimegoldnonviolent','getfactionreaction','getlevel','getstamina','getgoldamount','getsize','getformtype','getcaststate','getcurrentaiprocedure','getnumitems','getdistancefromlocation','getsoullevel','getrelationshiprank'):return 0
        if f=='getactorvaluepercentage':return 1.0
        if f=='find':return args[0].find(args[1],args[2])
        if f.startswith(('is','has','was','worn','getstagedone','getquestcompleted','getdead')):return False
        raise ValueError((obj,fn,args))
    def run(self,name,*args,pex=None):
        if pex is None:pex=C
        if ('',name) not in pex.funcs:
            name=next(k[1] for k in pex.funcs if k[1].lower()==name.lower())
        if name=='Offer':self.calls.append(args[0])
        self.used.add(name)
        fn=pex.funcs['',name]
        types=dict(fn['args']+fn['locals'])
        local={'self':'controller' if pex is C else 'fragment'}
        local.update(dict(zip([n for n,t in fn['args']],args,strict=True)))
        def val(x):
            if not isinstance(x,str):return x
            if x.startswith('"'):return x[1:-1]
            if x in local:return local[x]
            if x in self.s:return self.s[x]
            if x in types:return None
            raise KeyError(x)
        def put(k,x):
            if k in self.s and k not in types:self.s[k]=x
            else:local[k]=x
        ip=0
        for _ in range(60000):
            if ip==len(fn['code']) and fn['ret'].lower()=='none':return None
            if not 0<=ip<len(fn['code']):raise IndexError((name,ip))
            op,*a=fn['code'][ip]
            if op=='return':return val(a[0])
            if op=='jmp':ip+=a[0];continue
            if op in ('jmpt','jmpf'):
                ip+=a[1] if bool(val(a[0]))==(op=='jmpt') else 1
                continue
            if op=='assign':put(a[0],val(a[1]))
            elif op=='cast':
                kind=types[a[0]].lower()
                put(a[0],{'int':int,'float':float,'bool':bool,'string':str}.get(kind,lambda x:x)(val(a[1])))
            elif op in ('ineg','fneg'):put(a[0],-val(a[1]))
            elif op=='not':put(a[0],not val(a[1]))
            elif op in opmap:put(a[0],opmap[op](val(a[1]),val(a[2])))
            elif op=='array_create':
                kind=types.get(a[0],'').lower()
                put(a[0],[{'int[]':0,'float[]':0.0,'bool[]':False,'string[]':''}.get(kind,None)]*a[1])
            elif op=='array_length':put(a[0],len(val(a[1]) or []))
            elif op=='setelement':val(a[0])[val(a[1])]=val(a[2])
            elif op=='getelement':put(a[0],val(a[1])[val(a[2])])
            elif op in ('find','rfind'):
                seq=val(a[0]) or []; x=val(a[2])
                put(a[1],seq.index(x,val(a[3])) if x in seq[val(a[3]):] else -1)
            elif op in ('callstatic','callmethod'):
                obj,method=(a[0],a[1]) if op=='callstatic' else (val(a[1]),a[0])
                passed=[val(x) for x in a[4:]]
                if obj=='controller' and ('',method) in C.funcs:out=self.run(method,*passed)
                elif (obj=='alias' or obj=='fragment' and pex is A) and ('',method) in A.funcs:out=self.run(method,*passed,pex=A)
                else:out=self.external(obj,method,passed)
                put(a[2],out)
            else:raise ValueError(op)
            ip+=1
        raise RuntimeError('PEX instruction budget')
    def play(self,n,skip=False):
        p=load(frag(n))
        self.run('Fragment_0',0x805,pex=p)
        length=next(row[7] for row in p.funcs['','Fragment_1']['code'] if row[0]=='callmethod' and row[1]=='EndLine')
        self.facts['getcurrentrealtime']+=0.05 if skip else length
        self.run('Fragment_1',0x805,pex=p)
    def read_book(self,item=0xf456d):
        self.menus.add('Book Menu')
        self.run('OnMenuOpen','Book Menu')
        self.run('OnBookRead',item)
        self.menus.clear()
        self.run('OnMenuClose','Book Menu')
        self.run('Refresh')
    def pie(self):
        self.run('OnObjectEquipped',0x64b43,None,pex=A)
        self.run('OnItemRemoved',0x64b43,1,None,None,pex=A)
        self.run('Refresh')

class Tests(unittest.TestCase):
    def test_page_A_or_B(self):
        for choice,follow in [(14,15),(16,17)]:
            e=Engine();e.read_book()
            self.assertEqual(e.globals[0xc03],13)
            e.play(13);self.assertEqual(e.globals[0xc04],13)
            e.play(choice);self.assertEqual(e.globals[0xc04],0)
            e.play(30-choice)
            self.assertEqual(e.s['lastDay'][30-choice],0)
            e.s['clock']+=95;e.s['lastSpoken']=None
            e.run('Restore')
            if choice==14:
                e.facts['getcurrentgametime']+=1;e.read_book()
            else:e.pie()
            self.assertEqual(e.globals[0xc03],follow)
    def test_no_false_completion(self):
        e=Engine();e.read_book();e.play(13,True)
        self.assertEqual(e.s['lastDay'][13],0)
        e=Engine();e.read_book();e.play(13);e.play(16,True)
        self.assertEqual(e.s['lastDay'][16],0)
        e.s['clock']+=120;e.s['lastSpoken']=None;e.pie()
        self.assertEqual(e.s['request'],159)
    def test_refuse_invalid_book(self):
        for facts in [{'getitemcount':0},{'getquestitems':[0xf456d]},{'isplayerteammate':False},
                      {'isincombat':True},{'getactorvalue':1},{'haslos':False},{'issneaking':True}]:
            e=Engine();e.facts.update(facts);e.read_book()
            self.assertEqual(e.s['request'],0)
        e=Engine();e.read_book(0xdead);self.assertEqual(e.s['request'],0)
    def test_farewell(self):
        for reply in [53,54]:
            e=Engine()
            e.facts.update(getparentcell=0x165a3,getdialoguetarget=0x1a67e,isindialoguewithplayer=True,isininterior=True)
            e.run('OnMenuOpen','Dialogue Menu')
            e.facts.update(getcurrentrealtime=60.0,getdialoguetarget=None,isindialoguewithplayer=False)
            e.run('OnMenuClose','Dialogue Menu');e.run('OnUpdate')
            self.assertEqual(e.s['request'],0)
            e.facts.update(is3dloaded=False);e.run('OnUpdate')
            e.facts.update(getworldspace=0x1a26f,getparentcell=900,is3dloaded=True,isininterior=False)
            e.run('OnUpdate');self.assertEqual(e.s['request'],52)
            e.play(52);e.play(reply)
            self.assertTrue(e.s['lastDay'][reply])
    def test_blockers(self):
        for block in ['isplaying','isarrested','getcurrentscene','isalerted','issneaking','isincombat','isweaponDrawn'.lower(),'getdialoguetarget']:
            e=Engine();e.facts[block]=True;e.read_book()
            self.assertEqual(e.globals[0xc03],0)
        e=Engine();e.read_book();e.play(13);e.s['clock']+=91;e.run('Refresh')
        self.assertEqual(e.globals[0xc04],0)
    def test_morning(self):
        e=Engine();e.facts['getcurrentgametime']=15.3;e.run('OnUpdate')
        self.assertEqual(e.globals[0xc01],1)
        e.play(1);e.run('OnUpdate')
        self.assertNotEqual(e.globals[0xc01],1)
    def test_rain(self):
        e=Engine();e.facts.update(getclassification=2,isrunning=False,isininterior=False)
        for _ in range(12):e.run('OnUpdate')
        e.facts.update(getparentcell=411,isininterior=True)
        e.run('OnUpdate');self.assertEqual(e.s['request'],18)
        e.play(18);e.play(19)
        self.assertTrue(e.s['lastDay'][19])
    def test_night(self):
        for choice in (24,26):
            e=Engine();e.keywords={0xfc1a3};e.facts.update(getcurrentgametime=20.95,isininterior=True,getfactionowner=0xdb1)
            for _ in range(13):e.run('OnUpdate')
            self.assertEqual(e.s['request'],23)
            e.play(23);e.play(choice);e.s['clock']+=91
            e.run('OnSleepStart',20.97,21.3);e.facts['getcurrentgametime']=21.3;e.run('OnSleepStop',False)
            self.assertEqual(e.s['request'],choice+1)
    def test_old_cooldown(self):
        e=Engine();e.play(0);e.read_book();self.assertEqual(e.s['request'],0)
        e.s['clock']+=90;e.s['lastSpoken']=None;e.read_book()
        self.assertEqual(e.s['request'],13)
    def test_cooldown_preserves_only_timely_lines(self):
        e=Engine();e.s['nextBark']=8;e.read_book()
        self.assertEqual(e.globals[0xc03],0)
        e.s['clock']=8;e.run('Refresh');self.assertEqual(e.globals[0xc03],13)
        e=Engine();e.s['nextBark']=85;e.read_book()
        self.assertEqual(e.s['request'],0)
        e.s['lastDay'][24]=10;e.run('OnSleepStart',9.95,10.32)
        e.facts['getcurrentgametime']=10.32;e.run('OnSleepStop',False)
        self.assertEqual(e.s['request'],25)
        e.s['clock']=85;e.run('Refresh');self.assertEqual(e.globals[0xc03],25)
    def test_no_house_inn_confusion(self):
        e=Engine();e.keywords.add(0xfc1a3)
        self.assertFalse(e.run('Lodging'))
        e.facts['getfactionowner']=0xdb1
        self.assertTrue(e.run('Lodging'));self.assertFalse(e.run('AtInn'))
    def test_far_invalidated(self):
        for k in ['isdead','ishostiletoactor','isdisabled','isincombat']:
            e=Engine();e.facts.update(getworldspace=0x1a26f,isininterior=False)
            e.s.update(p6Day=11,p6Wait=52);e.run('Offer',52);e.play(52);self.assertEqual(e.s['opened'],52)
            e.run('BeginLine',53,0x805);self.assertEqual(e.s['line'],53)
            e.facts[0x1a67e,k]=True;e.facts['getcurrentrealtime']+=5
            e.run('EndLine',53,0x805,5.0)
            self.assertEqual(e.s['lastDay'][53],0)
    def test_heard_before_follow(self):
        e=Engine();e.read_book();e.play(13);e.play(16)
        e.s['clock']+=100;e.run('Restore')
        e.run('OnObjectEquipped',0x64b43,None,pex=A)
        self.assertEqual(e.s['request'],0)
        e.run('OnItemRemoved',0x64b43,1,None,1000,pex=A)
        self.assertEqual(e.s['request'],0)
        e.run('OnItemRemoved',0x64b43,1,None,None,pex=A)
        self.assertEqual(e.s['request'],17)
    def test_location_cancels_unanswered(self):
        e=Engine();e.read_book();e.play(13)
        e.facts['getparentcell']=220;e.run('OnUpdate')
        self.assertEqual(e.globals[0xc04],0)
        e.play(16);self.assertEqual(e.s['lastDay'][16],0)
    def test_more_events(self):
        e=Engine();e.run('OnItemHarvested',0x77e1c);self.assertEqual(e.s['request'],0)
        e.run('OnItemAdded',0x77e1c,1,None,None,pex=A);self.assertEqual(e.s['request'],132)
        e=Engine();e.run('OnItemCrafted',327,101,800);self.assertEqual(e.s['request'],137)
        e=Engine();e.facts['isswimming']=True;e.run('OnUpdate')
        e.facts['isswimming']=False;e.run('OnUpdate');self.assertEqual(e.s['request'],134)
        e=Engine();e.facts['issneaking']=True
        for _ in range(13):e.run('OnUpdate')
        e.facts['issneaking']=False;e.run('OnUpdate');self.assertEqual(e.s['request'],141)
        e=Engine();e.facts.update(getclassification=2,isininterior=False)
        for _ in range(11):e.run('OnUpdate')
        self.assertEqual(e.s['request'],145)
        e.run('ClearWindow');e.facts['getclassification']=0;e.run('OnUpdate');e.run('OnUpdate')
        self.assertEqual(e.s['request'],146)
    def test_manual_topics(self):
        e=Engine();e.facts.update(isininterior=False);e.run('OnUpdate')
        self.assertEqual(e.globals[0xc01],3);self.assertEqual(e.globals[0xc02],2)
        e.facts.update(isininterior=True,getcurrentgametime=10.85);e.run('OnUpdate')
        self.assertEqual(e.globals[0xc02],8)
        e.facts.update(getactorvalue=1);e.run('OnUpdate')
        e.s['clock']+=31;e.run('OnUpdate');self.assertEqual(e.globals[0xc01],4)
    def test_rare_interval(self):
        e=Engine();e.keywords={0x937a2};e.read_book();e.play(130)
        self.assertEqual(e.s['lastDay'][70],11)
        e.s['lastAuto']=134;e.facts['getcurrentgametime']+=2
        self.assertFalse(e.run('Eligible',130))
        e.facts['getcurrentgametime']+=1;self.assertTrue(e.run('Eligible',130))

if __name__=='__main__':unittest.main(verbosity=2)
