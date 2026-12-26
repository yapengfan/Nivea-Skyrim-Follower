"""Quest and journal integration using real compiled classes, fake native observations only."""
from journey import Trip,vm,N as NIV,HERO
from places30 import at_site
from quest30 import *
from unittest.mock import patch
import copy,unittest
S=vm.load(SPEECH); A=vm.load(CHOICE)
TIMES=timings()
LOG=0x6000;BOOK=0x6001
class Walk(Trip):
    def __init__(self,friend=2):
        self.shown=[];self.prompts=[];self.grants=0;self.books=0
        self.logs=[];self.objectives=set();self.stage=0;self.finished=False
        self.click=None;self.reject=False
        super().__init__()
        self.s.update(b6Level=friend,b6Points=26,b6Travel=18300)
        self.walk('WH')
    def external(self,obj,fn,args):
        f=fn.lower()
        if obj==LOG:
            if f=='start':self.running.add(LOG);return True
            if f=='getstage':return self.stage
            if f=='iscompleted':return self.finished
            if f=='setstage':
                assert obj in self.running and not self.finished and self.stage<args[0]
                self.stage=args[0];self.logs.append(self.stage)
                if self.stage==210:self.finished=True
                return True
            if f=='isobjectivedisplayed':return args[0] in self.objectives
            if f=='setobjectivedisplayed':
                idx,enabled,_=args
                assert idx in T or idx in TRAVEL.values()
                if enabled:self.objectives.add(idx)
                else:self.objectives.discard(idx)
                assert len(self.objectives)<=1
                return None
        if f=='show':
            assert 0x6101<=obj<=0x6412 and len(args)==9
            self.shown.append(obj)
            if self.click:return self.click(self,obj)
            if self.prompts:return self.prompts.pop(0)
            assert obj<0x6400,'unexpected archive'
            return 0
        if f=='getitemcount' and args[0]==BOOK:return self.books
        if f=='additem':
            assert obj==HERO and args[:2]==[BOOK,1],(obj,args)
            if not self.reject:self.grants+=1;self.books+=1
            return None
        return super().external(obj,fn,args)
    def walk(self,site,backup=False,restore=False):
        if 'Dialogue Menu' in self.menus:self.menu(False)
        at_site(self,site,backup)
        if restore:self.run('Restore')
        self.s['clock']+=6;self.facts['getcurrentrealtime']+=6
        self.run('R8Tick');self.run('T9Tick')
        self.menu(True)
    def reopen(self,restore=True):
        self.menu(False)
        if restore:self.run('Restore')
        self.menu(True)
    def gate(self):return int(self.globals.get(0x6801,0))
    def choose(self,a,who=NIV):self.run(actfn(a),who,pex=A)
    def startline(self,i,who=NIV):self.run(speakfn(i,0),who,pex=S)
    def endline(self,i,partial=False):
        self.facts['getcurrentrealtime']+=.35 if partial else float(TIMES[i]['DecodedSeconds'])
        self.run(speakfn(i,1),NIV,pex=S)
    def line(self,i):
        assert self.gate()==i,('expected voice',i,self.debug())
        self.startline(i)
        assert self.s['q30Playing']==i and self.s['line']==4000+i,('start',i,self.debug())
        self.endline(i)
        assert self.s['q30Played'][i],('end',i,self.debug())
    def debug(self):
        return {**{k:self.s[k] for k in ('q30Node','q30Current','q30Seq','q30Busy','q30Session','q30Epoch','line','r8Node','r8Side','b6Level','t9Focus')},'gate':self.gate(),'want':self.run('Q30Wanted'),'code':self.run('Q30Code'),'free':self.run('Q30Free'),'stage':self.stage}
    def arrive(self):
        if self.gate() in (601,602):
            self.facts['getcurrentgametime']+=2.0;self.reopen(False)
        if not self.gate() and self.s['q30Node']!=52:
            self.walk(self.run('Q30Wanted'))
            if self.gate() in (601,602):
                self.facts['getcurrentgametime']+=2.0;self.reopen(False)
    def head(self):return self.s['q30Node'] or 1
    def advance(self,options=None):
        self.arrive()
        code=self.gate()
        if code in V:self.line(code)
        elif code in TEXTS:self.choose(code)
        elif 501<=code<=551:
            node=code-500
            route=(options or {}).get(node,OUT[node][0])
            assert route in OUT[node],(node,route)
            self.choose(route)
            assert self.s['q30Taken'][node]==route,('route',route,self.debug())
        else:raise AssertionError(self.debug())
    def until(self,code,options=None):
        for _ in range(180):
            self.arrive()
            if self.gate()==code:return
            self.advance(options)
        raise AssertionError((code,self.debug()))
def coverage(x):
    return [i for i,v in enumerate(x) if v]
