"""Compile Skyrim SE scripts from local engine signatures only."""
from assemble30 import *
from tempfile import TemporaryDirectory
import subprocess, argparse
from inspect_pex import Scripts
def contracts(mo,folder,src,persist=True):
    cache=ROOT/'interfaces'
    if mo is None:
        manifest=json.loads((cache/'contracts.json').read_text())
        for key,h in manifest['files'].items():
            data=(cache/key).read_bytes()
            require(sha(data)==h,'API stub changed '+key)
            (folder/key).write_bytes(data)
        return manifest['api']
    types={'LocationAlias','Shout','Weapon','Actor','ObjectReference','Race','Scroll','Ammo','SoulGem','VoiceType','Form','Quest','ObjectReference','FormList','Weather','Faction','TopicInfo','Scene',
           'GlobalVariable','Cell','ReferenceAlias','Alias','Book','Keyword','Game','Utility','UI','Location',
           'WorldSpace','ActorBase','Potion','PO3_Events_Form','PO3_SKSEFunctions','Math','Debug','Armor','Container','Furniture','Spell','Weapon','FormList','StringUtil','Float','Message','MiscObject','MagicEffect','GlobalVariable','Outfit','Race','Ingredient','Static','Sound','Enchantment','Input','GameData','FormType','Message','ResourceObjectSawmillScript','defaultDweGearScript','SoundDescriptor','Spell','LeveledItem','Package','CombatStyle'}
    game=Scripts(mo)
    active=[s[1:] for s in (mo/'profiles/Nivea01Test/modlist.txt').read_text(encoding='utf-8-sig').splitlines() if s.startswith('+')]
    extras=next(mo/'mods'/s/'Scripts' for s in active if 'Papyrus Extender' in s and (mo/'mods'/s/'Scripts/PO3_Events_Form.pex').exists())
    libs={}
    api=[]
    names=set(x.lower() for x in re.findall(r'\b(\w+)\s*\(',src))
    while types:
        cls=types.pop()
        if cls.lower() in libs or cls.lower() in ('int','float','none','bool','string'):continue
        file=(extras if cls.lower().startswith('po3_') else mo/'StockGame/Data/Scripts')/(cls+'.pex')
        try: obj=PexReader(file.read_bytes()) if file.is_file() else game.load(cls)
        except Exception:
            print("missing script",cls); raise
        libs[cls.lower()]=obj
        decl=['Scriptname '+obj.script+(' extends '+obj.parent if obj.parent else '')]
        if obj.parent:types.add(obj.parent)
        for (state,fn),f in obj.funcs.items():
            if state or fn.lower() in ('getstate','gotostate') or fn.lower() not in names:continue
            args,ret=f['args'],f['ret']
            isevent=fn.lower().startswith('on')
            for typ in [t for _,t in args]+[ret]:types.add(typ.removesuffix('[]'))
            params=', '.join(t+' arg'+str(i) for i,(_,t) in enumerate(args))
            if isevent:
                signature=f'Event {fn}({params})\nEndEvent'
            else:
                signature=('' if ret.lower()=='none' else ret+' ')+f'Function {fn}({params})'+(' global' if f['flags']&1 else '')+' native'
            decl.append(signature)
            api.append(obj.script+'.'+signature.splitlines()[0])
        (folder/(obj.script+'.psc')).write_text('\n'.join(decl)+'\n', encoding='ascii')
    # po3 registers these callbacks on the subscribing Form. Mirror the actual
    # callback declarations on the temporary subscriber interface for Caprica.
    events=re.findall(r'Event (?:OnBookRead|OnItemCrafted|OnItemHarvested|OnPlayerFastTravelEnd|OnDragonSoulGained|OnPlayerShoutAttack|OnQuestStageChange)\([^\n]*\)\nEndEvent',
                      (folder/'PO3_Events_Form.psc').read_text())
    require(len(events)>=7,'po3 callback declarations')
    with (folder/'Form.psc').open('a',encoding='ascii') as dest:
        dest.write('\n'.join(events)+'\n')
    if not persist:return sorted(api)
    cache.mkdir(exist_ok=True)
    manifest={'api':sorted(api),'files':{}}
    for p in sorted(folder.glob('*.psc')):
        manifest['files'][p.name]=sha(p.read_bytes())
        (cache/p.name).write_bytes(p.read_bytes())
    (cache/'contracts.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    return sorted(api)

def normalize(b,filename):
    # Omit workstation and username fields. The object table is offset-independent.
    at=16
    for _ in range(3):at+=2+int.from_bytes(b[at:at+2],'big')
    strings=[filename.encode('ascii'),b'Nivea',b'Build']
    stamp=struct.pack('>Q',1797724800)
    prefix=b[:8]+stamp+b''.join(struct.pack('>H',len(t))+t for t in strings)
    rest=bytearray(b[at:])
    pos=0
    def count():
        nonlocal pos
        v=struct.unpack_from('>H',rest,pos)[0]
        pos+=2
        return v
    for _ in range(count()):
        size=count()
        pos+=size
    debug=rest[pos]
    pos+=1
    if debug:
        rest[pos:pos+8]=stamp
        pos+=8
        for _ in range(count()):
            pos+=7
            lines=count()
            pos+=2*lines
    flags=count()
    pos+=3*flags
    require(count()==1,filename)
    pos+=2
    # Caprica v0.3.0 writes the body length in host order, excluding its
    # own field. Match the convention of the installed SE PEX objects.
    size=len(rest)-pos
    if struct.unpack_from('<I',rest,pos)[0]==size-4:
        struct.pack_into('>I',rest,pos,size)
    require(struct.unpack_from('>I',rest,pos)[0]==size,'Unexpected PEX size')
    return prefix+rest
