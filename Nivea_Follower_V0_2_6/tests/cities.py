"""Exercise the actual controller and 27 INFO PEX files. Only natives are fixtures."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "qa"))
from runtime import Engine

TAM, WHI, SOL, WIN, RIF, MAR = 0x3C, 0x1A26F, 0x37EDF, 0x1691D, 0x16BB4, 0x16D71
ANTECEDENTS = {105: 104, 114: 113, 117: 116, 126: 124}


class Route:
    def __init__(self):
        self.e = Engine()
        self.day = 10
        self.nearby = set()
        self.e.handlers["getdistance"] = lambda obj, ref: (
            180.0 if ref in {0x14, 0x805} or ref in self.nearby else 9000.0)

    def visit(self, world, x=0, y=0, z=0, *, cell=None, hour=12, sky=0, near=(), **kw):
        """Advance one observation. No assignment to visit, proof, eligibility or offer state."""
        e = self.e
        self.nearby = set(near)
        e.facts.update(getparentcell=cell or (world + 0x800000 + self.day * 0x100000),
                       getcurrentgametime=self.day + hour / 24, getworldspace=world,
                       getpositionx=float(x), getpositiony=float(y), getpositionz=float(z),
                       isininterior=world is None, getclassification=sky)
        e.facts.update(kw)
        e.s["clock"] += 5
        e.calls.clear()
        e.run("CitiesTick")
        e.run("Refresh")

    def leave(self, days=1):
        self.visit(TAM, 0, 0, 0)
        self.day += days
        self.e.s["clock"] += 260

    def hear(self, n, skip=False):
        e = self.e
        if e.globals.get(0xC03) != n:
            raise AssertionError((n, e.calls, e.globals.get(0xC03), e.s["request"]))
        e.play(n, skip=skip)
        if bool(e.run("Heard", n)) == skip:
            raise AssertionError(("unexpected speech completion", n, skip))

    def first_stop(self, n):
        if n in ANTECEDENTS:
            self.scene(ANTECEDENTS[n])
            self.hear(ANTECEDENTS[n])
        elif n == 108:
            self.visit(SOL)
        elif n == 111:
            self.visit(WIN)
        elif n == 120:
            self.visit(TAM, 109900, 101120, -9100)
        elif n == 123:
            self.visit(TAM, 31000, 104000, -13800)
        elif n == 129:
            self.visit(TAM, -31500, -88000, -3110)

    def scene(self, n, ok=True):
        e, visit = self.e, self.visit
        if n == 103:
            if ok:
                visit(None, cell=0x165A3)
            visit(WHI, 26240, -406, -1760)
        elif n in (104, 105):
            visit(WHI, 25180, -1030, -2240 if ok else -3070)
            visit(WHI, 25150, -3100, -3000)
        elif n == 106:
            visit(TAM, -64439, 95142, -13888, getanglez=40.0 if ok else 205.0)
        elif n == 107:
            visit(SOL, -54610, 104670, -8476, near=[0x37F41], hour=12 if ok else 1)
        elif n == 108:
            visit(SOL)
            visit(None, cell=0x16A0F, near=[0x198AC] if ok else [])
        elif n == 109:
            visit(TAM, 135000, 30000, -12570, sky=3 if ok else 2)
        elif n == 110:
            e.facts[0xA195C, "isplaying"] = not ok
            visit(WIN, 139230, 39330, -13040)
        elif n == 111:
            visit(WIN, sky=3 if ok else 0)
            visit(None, -330, -3590, 320, cell=0x16789, near=[0xCB949])
        elif n == 112:
            e.facts[0x20DF4, "isplaying"] = not ok
            visit(RIF, 173400, -96900, 11104, near=[0x21EA6])
        elif n in (113, 114):
            visit(RIF, 174609, -96779, 10688 if ok else 11136)
        elif n == 115:
            e.facts[0x9C8AB, "isdead"] = ok
            visit(MAR, -177330, 2220, -3410)
        elif n == 116:
            e.handlers["haslos"] = lambda obj, ref: ref == 0x14 or ok
            visit(None, -6460, -1910, -10, cell=0x16DFE, near=[0x7939F])
        elif n == 117:
            visit(MAR)
            if not ok:
                e.menus.add("BarterMenu")
            visit(None, cell=0x16DFE)
        elif n == 118:
            visit(TAM, 111410, 103850, -9000, near=[0xDAF3F, 0xDAEC1] if ok else [0xDAEC1])
        elif n == 119:
            e.facts[0x1C1A5, "isindialoguewithplayer"] = not ok
            visit(TAM, 109865, 105680, -8520)
        elif n == 120:
            visit(TAM, 110580, 101770, -9000)
            visit(None, cell=0x13814, hour=23 if ok else 12)
        elif n == 121:
            visit(TAM, 28976, 106174, -13874, near=[0xD67EC, 0x99AE9] if ok else [0xD67EC])
        elif n == 122:
            e.handlers["isfurnitureinuse"] = lambda obj, ignore_reserved: (
                ok and obj == 0x876E0 and ignore_reserved)
            visit(None, cell=0x2C778, near=[0x876E0])
        elif n == 123:
            visit(TAM, 28976, 106174, -13874, hour=22, sky=0 if ok else 3)
        elif n in (124, 126):
            visit(TAM, -39450 if ok else -37850, 68710, -13800)
        elif n == 125:
            visit(TAM, -47399, 65791, -13990)
            e.run("OnItemHarvested", 0x7E8B7 if ok else 0x77E1C)
            e.run("Refresh")
        elif n == 127:
            visit(TAM, -35000, -89700, -3000, sky=2 if ok else 0)
            visit(TAM, -34385, -89630, -3019)
        elif n == 128:
            e.facts[0x1A336, "isplaying"] = not ok
            visit(TAM, -34912, -85600, -3430)
        elif n == 129:
            e.facts[0x5565C, "getstate"] = "busy" if ok else "ready"
            visit(TAM, -29483, -84246, -3143, near=[0x5565C])
        else:
            raise AssertionError(n)


def case(n, valid):
    def test(self):
        r = Route()
        if n % 3 == 0:
            r.first_stop(n)
            r.leave()
        r.scene(n, valid)
        if valid:
            self.assertIn(n, r.e.calls)
            r.hear(n)
        else:
            self.assertNotIn(n, r.e.calls)
            self.assertFalse(r.e.run("CitiesOK", n))
    return test


class CityTests(unittest.TestCase):
    def test_nine_no_same_day_return(self):
        for n in range(105, 130, 3):
            with self.subTest(slot=n):
                r = Route()
                r.first_stop(n)
                r.leave(days=0)
                r.scene(n)
                self.assertNotIn(n, r.e.calls)
                self.assertFalse(r.e.run("CitiesOK", n))

    def test_nine_no_overnight_in_town(self):
        for n in range(105, 130, 3):
            with self.subTest(slot=n):
                r = Route()
                r.first_stop(n)
                r.day += 1
                r.e.s["clock"] += 120
                r.scene(n)
                self.assertFalse(r.e.run("CitiesOK", n))

    def test_nine_no_first_line_on_second_trip(self):
        for n in range(103, 130, 3):
            with self.subTest(slot=n):
                r = Route()
                r.scene(n, False)
                r.leave()
                r.scene(n)
                self.assertFalse(r.e.run("CitiesOK", n))

    def test_skipped_is_not_heard(self):
        for n, previous in ANTECEDENTS.items():
            with self.subTest(slot=n):
                r = Route()
                r.scene(previous)
                r.hear(previous, skip=True)
                r.leave()
                r.scene(n)
                self.assertNotIn(n, r.e.calls)
                self.assertFalse(r.e.run("CitiesOK", n))

    def test_late_antecedent_and_reload(self):
        for n, previous in ANTECEDENTS.items():
            with self.subTest(slot=n):
                r = Route()
                r.scene(previous, False)
                r.leave()
                if previous == 124:
                    # First-visit line 124 cannot be acquired after leaving.
                    r.scene(previous)
                    self.assertNotIn(previous, r.e.calls)
                    continue
                r.scene(previous)
                r.hear(previous)
                r.e.run("Restore")
                r.day += 1
                r.e.s["clock"] += 120
                r.scene(n)
                self.assertFalse(r.e.run("CitiesOK", n))
                r.leave()
                r.e.run("CitiesClear")
                r.scene(n)
                r.hear(n)

    def test_lost_party_and_stale_evidence(self):
        r = Route()
        r.e.facts["isplayerteammate"] = False
        r.scene(109)
        r.e.facts["isplayerteammate"] = True
        r.leave()
        r.scene(109)
        r.hear(109)
        r = Route()
        r.scene(125)
        r.e.s["clock"] += 24
        self.assertFalse(r.e.run("CitiesOK", 125))
        r = Route()
        r.scene(113)
        r.e.facts["getpositionz"] = 11136.0
        r.e.play(113)
        self.assertFalse(r.e.run("Heard", 113))


for slot in range(103, 130):
    for positive in (True, False):
        setattr(CityTests, f"test_city_{slot}_{'allow' if positive else 'block'}", case(slot, positive))

if __name__ == "__main__":
    unittest.main()
