"""Run the real controller and both INFO fragments. Only native facts and time are supplied."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "qa"))
from runtime import Engine, load, frag

PLAYER, NIV, TAM, WHITERUN, RIFTEN = 0x14, 0x805, 0x3C, 0x1A26F, 0x16BB4
PEOPLE = dict(zip(range(43, 101, 3), (
    0xA2C94, 0x2B74, 0x1A677, 0x1A67E, 0x1A67F, 0x1A6A4, 0x1A66D, 0x1A697,
    0x1B131, 0x198BA, 0x20545, 0x1C1A3, 0x1C1B4, 0x1C1B9, 0x1A69A, 0x198C1,
    0xBA0CB, 0x19DF7, 0xD95EA, 0x3C57D), strict=True))
INTERIORS = {49:0x165A3, 52:0x165A3, 55:0x165A3, 61:0x165B6, 67:0x1677C,
             70:0x213A0, 76:0xCAB91, 79:0x13810, 88:0x16A04}
SCENES = {58:(0xE0DAA, 1), 73:(0x20DF4, 5), 82:(0x2002F, 13), 88:(0xA9576, 1)}
TALK = {43, 52, 61, 64, 67, 76, 82, 85, 91, 94, 100}
MENU = "Dialogue Menu"

class Encounter:
    """One party in one location. Keep the subject in the original cell when the party leaves."""
    def __init__(self, n):
        self.e = e = Engine()
        self.n = n
        self.a = a = PEOPLE[n]
        self.near = {a, PLAYER, NIV}
        self.factions = {(NIV, 0x5C84E), (PEOPLE[43], 0xA2C8D),
                         (PEOPLE[49], 0x3662A), (PEOPLE[67], 0x3662A),
                         (PEOPLE[88], 0xC13D0)}
        self.actions = set()
        self.locations = {76:0x76F3A, 82:0x76F3A, 97:0xF6F13, 100:0x192BB}
        self.visible = True
        self.gold, self.skill, self.sword, self.returned = 200, 26, 1, 0
        world = (None if n in INTERIORS else WHITERUN if n in (43,58,64,85)
                 else RIFTEN if n in (73,94) else TAM)
        x,y,z = {97:(-71930,76074,-12595), 100:(55045,-49963,37454),
                 73:(173500,-97000,11000)}.get(n,(24762,-7501,0))
        e.keywords.clear()
        e.facts.update(getparentcell=INTERIORS.get(n, 0x100820), getworldspace=world,
                       isininterior=world is None, getpositionx=x, getpositiony=y, getpositionz=z,
                       isrunning=False, getcurrentgametime=10.5)
        e.facts.update({(a, "getparentcell"): e.facts["getparentcell"], (a,"getworldspace"):world,
                        (a,"isininterior"): world is None, (0x958B3,"getstage"): 10,
                        (0x1F251,"getstage"): 30, (0x5044,"getstage"): 0,
                        (PEOPLE[91],"getactorbase"): 0x954BF,
                        (0xDC17A,"isdead"): True})
        if n == 55:
            self.near.add(PEOPLE[49])
            e.facts[PEOPLE[49],"getparentcell"] = 0x165A3
        if n == 70:
            self.near.add(0x99D19)
        if n == 97:
            self.near.add(0xDC17A)
        e.handlers.update({
            "getdistance":self.distance,
            "getfactionrank":lambda obj, f: 0 if (obj, f) in self.factions else -1,
            "haslos":lambda obj, ref: self.visible or ref in (NIV, PLAYER),
            "isinlocation":lambda obj, place: self.locations.get(n) == place,
            "isactioncomplete":lambda obj, act: (obj, act) in self.actions,
            "getitemcount":self.items,
            "getbaseactorvalue":lambda obj, stat: self.skill if stat == "Marksman" else 0})
    def items(self, obj, form):
        if form == 0xF:
            return self.gold
        if form == 0x53379:
            return self.sword if obj == PLAYER else self.returned
        return 0

    def distance(self, obj, ref):
        if ref not in self.near or obj not in self.near:
            return 2000.0
        if self.n == 55 and ref == PEOPLE[49]:
            return 350.0
        return 180.0

    def tick(self, count=1):
        e = self.e
        for _ in range(count):
            e.s["clock"] += 2
            e.facts["getcurrentrealtime"] += 2
            e.run("PeopleTick")
            e.run("Refresh")

    def open(self, menu=MENU, target=None):
        e = self.e
        e.menus.add(menu)
        if menu == MENU:
            e.facts["getdialoguetarget"] = self.a if target is None else target
        e.run("OnMenuOpen", menu)

    def close(self, menu=MENU):
        e = self.e
        e.menus.discard(menu)
        if menu == MENU:
            e.facts["getdialoguetarget"] = None
        e.run("OnMenuClose", menu)

    def witness(self, ok=True, *, alt=None, delayed=False):
        e, n, a = self.e, self.n, self.a
        if n in TALK:
            self.open()
            e.facts["getcurrentrealtime"] += 9.0 if ok or n in (61,64,82,94) else 2.0
            if n in (61,64):
                menu = "BarterMenu" if n == 61 else "Training Menu"
                self.open(menu)
                if ok:
                    self.gold -= 25
                    if n == 64:
                        self.skill += 1
                self.close(menu)
            if n == 94:
                self.sword = 0
                self.returned = 1 if ok else 0
                e.facts[0x5331C, "iscompleted"] = True
            if n == 82 and not delayed:
                e.facts[0x1F251, "getstage"] = 40
                e.facts[0x2002F,"isplaying"] = True
            self.close()
        if n in SCENES:
            scene, action = alt or SCENES[n]
            if n == 82:
                e.facts[0x1F251,"getstage"] = 40
            e.facts[scene,"isplaying"] = True
            e.facts[a,"getcurrentscene"] = scene
            self.tick(2)
            if n == 82:
                e.facts["getparentcell"] = 0xCAB91
                e.facts[a,"getparentcell"] = 0xCAB91
                e.facts["isininterior"] = True
            if ok:
                self.actions.add((scene, action))
            self.tick(5 if n == 82 else 2)
            e.facts[scene,"isplaying"] = False
            e.facts[a,"getcurrentscene"] = None
            if n == 82:
                e.facts[0x1F251,"getstage"] = 50
            self.tick()
        elif n == 46:
            e.facts[a,"isequipped"] = not ok
            self.tick()
            e.facts[a,"isequipped"] = True
            self.tick()
        elif n not in TALK:
            if not ok:
                if n == 49:
                    self.factions.add((a, 0x36629))
                elif n == 55:
                    self.near.remove(PEOPLE[49])
                elif n == 70:
                    self.near.remove(0x99D19)
                elif n == 79:
                    self.visible = False
                elif n == 97:
                    e.facts[0xDC17A, "isdead"] = False
            self.tick(3)
        else:
            self.tick()
        return self

    def depart(self):
        self.near = {NIV, PLAYER}
        self.e.facts.update(getworldspace=TAM, getparentcell=0x108881, isininterior=False,
                            getpositionx=0, getpositiony=0, getpositionz=33500)
        self.tick()
        return self.e

    def answer(self, r):
        e = self.e
        self.open(target=NIV)
        if e.globals.get(0xC04) != self.n:
            raise AssertionError(("reply window", self.n, e.globals))
        p = load(frag(r))
        e.run("Fragment_0", NIV, pex=p)
        # A real quest update can run while the answer is playing.
        self.tick()
        length = next(c[7] for c in p.funcs["","Fragment_1"]["code"]
                      if c[0]=="callmethod" and c[1]=="EndLine")
        e.facts["getcurrentrealtime"] = e.s["startTime"] + length
        e.run("Fragment_1", NIV, pex=p)
        self.close()

class PeopleTests(unittest.TestCase):
    def test_missing_dawnguard_does_not_match(self):
        x = Encounter(46)
        x.e.handlers["getmodbyname"] = lambda obj, mod: 255
        x.e.run("PeopleInit")
        self.assertIsNone(x.e.s["p6Who"][46])
        self.assertEqual(x.witness().depart().globals[0xC03], 0)

    def test_condition_invalidated_while_pending(self):
        for n, form, function, value in (
            (46,0x5044,"getstage",10), (46,0x2B74,"isequipped",False),
            (49,0x2610C,"isrunning",True), (55,0x954E1,"isrunning",True),
            (67,0x4F8BF,"isrunning",True), (70,0x954E1,"isrunning",True),
            (73,0x20E11,"isplaying",True), (76,0x958B3,"getstage",20),
            (82,0x1F251,"getstage",30), (88,0x4F8BF,"isrunning",True),
            (94,0x5331C,"iscompleted",False)):
            with self.subTest(n=n, form=form):
                x = Encounter(n).witness()
                e = x.depart()
                self.assertEqual(e.globals[0xC03], n)
                e.facts[form, function] = value
                x.tick()
                self.assertEqual(e.globals[0xC03], 0)

    def test_faction_changes_after_opening(self):
        for n, faction in ((43,0xA2C8D), (49,0x3662A), (67,0x3662A), (88,0xC13D0)):
            with self.subTest(n=n):
                x = Encounter(n).witness()
                e = x.depart()
                e.play(n)
                self.assertEqual(e.globals[0xC04], n)
                x.factions.remove((x.a, faction))
                x.tick()
                e.play(n+1)
                self.assertFalse(e.run("Heard", n+1))

    def test_late_tour_start(self):
        x = Encounter(82).witness(delayed=True)
        self.assertEqual(x.depart().globals[0xC03], 82)

    def test_alternate_scenes(self):
        for n, alt in ((58,(0xD2ABF,1)), (88,(0xA9573,3)), (88,(0x96555,18))):
            with self.subTest(n=n, scene=alt[0]):
                x = Encounter(n).witness(alt=alt)
                self.assertEqual(x.depart().globals[0xC03], n)

    def test_observed_greeting_without_menu(self):
        for n in (58,91):
            with self.subTest(n=n):
                x = Encounter(n)
                x.e.facts[x.a,"getdialoguetarget"] = PLAYER
                x.tick(2)
                x.e.facts[x.a,"getdialoguetarget"] = None
                self.assertEqual(x.depart().globals[0xC03], n)

    def test_no_stale_topic_after_load_or_day_change(self):
        for method in ("Restore", "PeopleClear", "midnight"):
            with self.subTest(method=method):
                x = Encounter(52).witness()
                if method == "midnight":
                    x.e.facts["getcurrentgametime"] += 1
                else:
                    x.e.run(method)
                self.assertEqual(x.depart().globals[0xC03], 0)

        # Unanswered impressions are not a free pass on the following day.
        x = Encounter(52).witness()
        e = x.depart()
        e.play(52)
        e.s["clock"] += 166
        e.facts["getcurrentgametime"] += 1
        x.tick()
        self.assertEqual(e.globals[0xC03], 0)
        self.assertEqual(e.globals[0xC04], 0)
        x.near.add(x.a)
        e.facts.update(getparentcell=0x165A3, getworldspace=None, isininterior=True)
        x.witness().depart()
        self.assertEqual(e.globals[0xC03], 52)
        e.play(52)
        x.answer(53)
        self.assertTrue(e.run("Heard", 53))

    def test_skip_is_not_an_answer(self):
        x = Encounter(52).witness()
        e = x.depart()
        e.play(52)
        e.play(53, skip=True)
        self.assertFalse(e.run("Heard", 53))
        self.assertFalse(e.run("Heard", 54))
        self.assertEqual(e.globals[0xC04], 0)
        self.assertEqual(e.s["b6BondChoices"], 0)

def positive(n, offset):
    def test(self):
        x = Encounter(n).witness()
        e = x.e
        self.assertEqual(e.s["p6Wait"], n)
        self.assertNotIn(n, e.calls)
        self.assertEqual(e.globals[0xC03], 0)
        x.depart()
        self.assertIn(n, e.calls)
        self.assertEqual(e.globals[0xC03], n)
        e.play(n)
        self.assertGreater(e.run("Heard", n), 0)
        self.assertEqual(e.globals[0xC04], n)
        x.answer(n+offset)
        self.assertGreater(e.run("Heard", n+offset), 0)
        self.assertEqual(e.globals[0xC04], 0)
        e.play(n+3-offset)
        self.assertEqual(e.run("Heard", n+3-offset), 0)
        self.assertEqual(e.s["b6BondChoices"], 1)
        e.run("Restore")
        e.facts["getcurrentgametime"] += 1
        self.assertTrue(e.run("Heard", n+offset))
        self.assertFalse(e.run("Eligible", n))
        self.assertFalse(e.run("Eligible", n+3-offset))
    return test

def negative(n):
    def test(self):
        x = Encounter(n).witness(False)
        e = x.depart()
        self.assertNotIn(n, e.calls)
        self.assertEqual(e.globals[0xC03], 0)
        self.assertFalse(e.run("Heard", n))
        x = Encounter(n)
        x.visible = False
        x.witness().depart()
        self.assertNotIn(n, x.e.calls)
        for flag in ("isdead", "isdisabled", "ishostiletoactor", "isincombat"):
            with self.subTest(flag=flag):
                x = Encounter(n).witness()
                e = x.depart()
                self.assertEqual(e.globals[0xC03], n)
                e.facts[x.a,flag] = True
                x.tick()
                self.assertEqual(e.globals[0xC03], 0)
                e.play(n)
                self.assertFalse(e.run("Heard", n))
    return test

for n in PEOPLE:
    for side in (1,2):
        setattr(PeopleTests, f"test_person_{n:03}_side_{side}", positive(n, side))
    setattr(PeopleTests, f"test_person_{n:03}_reject", negative(n))

def profile_check(mo):
    """Read only the local providers of original people, factions, scenes and tour records."""
    from esp import records, fields, I, U
    import mmap

    def need(value, why):
        if not value:
            raise ValueError(why)

    profile = mo / "profiles/Nivea01Test"
    def lines(path):
        return [s.strip() for s in path.read_text(encoding="utf-8-sig").splitlines()
                if s.strip() and not s.startswith("#")]

    providers = [mo/"overwrite", *(mo/"mods"/s[1:] for s in lines(profile/"modlist.txt")
                                    if s.startswith("+")), mo/"StockGame/Data"]
    available = {}
    for directory in providers:
        if directory.is_dir():
            for file in directory.iterdir():
                if file.suffix.lower() in {".esp",".esm",".esl"}:
                    available.setdefault(file.name.casefold(), file)
    active = {"skyrim.esm","update.esm","dawnguard.esm","hearthfires.esm","dragonborn.esm"}
    active.update(s[1:].casefold() for s in lines(profile/"plugins.txt") if s.startswith("*"))
    ccc = mo/"StockGame/Skyrim.ccc"
    if ccc.is_file():
        active.update(s.casefold() for s in lines(ccc) if s.casefold() in available)
    order = [s.casefold() for s in lines(profile/"loadorder.txt") if s.casefold() in active]
    need(set(order) == active, "Profile order incomplete")
    need(set(order) <= set(available), "Missing active plugin")

    actors = dict(zip(PEOPLE, (
        0xA2C8E,0x2B6C,0x13BBD,0x13BBB,0x13BB8,0x13BBF,0x13BA4,0x1A696,
        0x1414D,0x1327E,0x1B07D,0x1C195,0x1C193,0x1C1A0,0x13BAB,0x1326A,
        0x954BF,0x1336B,0xD95E9,0x3C57C), strict=True))
    # Keys pair action number and exact actor alias. No localized string matching.
    scenes = {0xE0DAA:(1,1), 0xD2ABF:(1,2), 0xA9576:(1,9), 0xA9573:(3,9),
              0x96555:(18,2), 0x20DF4:(5,15), 0x2002F:(13,0)}
    wanted = {"skyrim.esm":set(scenes) | {0x1F251}, "dawnguard.esm":{0x5044,0xE6A0}}
    def source(n):
        return "dawnguard.esm" if n == 46 else "skyrim.esm"
    for n, ref in PEOPLE.items():
        wanted[source(n)].update([ref, actors[n]])
    captured = {}
    for plugin in order:
        with available[plugin].open("rb") as stream, mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as b:
            header = next(records(b))[3]
            masters = [v.rstrip(b"\0").decode("utf-8",errors="replace").casefold()
                       for k,v in fields(header) if k=="MAST"] + [plugin]
            ids = {(masters.index(m)<<24) | num:(m,num) for m in wanted if m in masters for num in wanted[m]}
            for kind, fid, flags, body, parents in records(b, choose={"NPC_","WRLD","CELL","SCEN","QUST","ARMO"}):
                if fid in ids:
                    captured[ids[fid]] = (kind,flags,body,masters,plugin)
    def fetch(master, number, typ):
        kind,flags,body,masters,plugin = captured[master,number]
        need(kind == typ and not (flags & 0x20), f"Wrong or deleted {typ} {number:06X} in {plugin}")
        return list(fields(body)), masters, plugin
    e = Engine()
    for n,ref in PEOPLE.items():
        need(e.s["p6Who"][n] == ref, f"PEX reference {n}")
        parts,masters,_ = fetch(source(n), ref, "ACHR")
        need(I(dict(parts)["NAME"]) == (masters.index(source(n))<<24)|actors[n], f"Actor base {n}")
        parts,masters,plugin = fetch(source(n), actors[n], "NPC_")
        if n in (43,49,67,88):
            faction = {43:0xA2C8D,49:0x3662A,67:0x3662A,88:0xC13D0}[n]
            need(any(k == "SNAM" and I(v) == (masters.index("skyrim.esm")<<24)|faction and v[4]<128
                     for k,v in parts), f"Missing role for {n} in {plugin}")
    for scene,(action,speaker) in scenes.items():
        parts,_,plugin = fetch("skyrim.esm", scene, "SCEN")
        actions = {}
        current = None
        for k,v in parts:
            if k == "ANAM":
                if v:
                    current = {"type":int.from_bytes(v,"little")}
                elif current is not None:
                    if "INAM" in current:
                        actions[current["INAM"]] = current
                    current = None
            elif current is not None and k in ("ALID","INAM","DATA") and len(v) == 4:
                current[k] = I(v)
        a = actions[action]
        need(a["type"] == 0 and a["ALID"] == speaker and a["DATA"], f"Scene {scene:X} in {plugin}")
    parts,masters,plugin = fetch("skyrim.esm", 0x1F251, "QUST")
    vmad = dict(parts)["VMAD"]
    need({40,50} <= {int.from_bytes(v[:2],"little") for k,v in parts if k == "INDX"}
         and b"MG01TourScene" in vmad and U((masters.index("skyrim.esm")<<24)|0x2002F) in vmad,
         "College tour binding")
    fetch("dawnguard.esm",0x5044,"QUST")
    fetch("dawnguard.esm",0xE6A0,"ARMO")
    print(f"PASS {len(order)} plugin files, 20 ACHR/base pairs, 4 role factions, 7 scene speakers, MG01 and Dawnguard records.")
    print("MG01 provider", plugin)
    print("Static loose-plugin order only. No script replacements, runtime faction changes or game loading tested.")

if __name__ == "__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--profile":
        profile_check(Path(sys.argv[2]))
    else:
        unittest.main()
