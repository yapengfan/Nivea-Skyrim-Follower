"""Execute WorldTick, WorldOK and 25 full OnUpdate-to-INFO paths in compiled PEX."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'qa'))
from runtime import A, Engine, frag, load


class WorldTests(unittest.TestCase):
    def scene(self, hour=10.0, moving=False, **facts):
        e = Engine()
        e.keywords.clear()
        e.facts.update(isininterior=False, getworldspace=0x3C, getparentcell=0x9042,
                       getcurrentgametime=10.0 + hour / 24, isrunning=moving,
                       getcurrentweather=0x81A, getclassification=0, getdistance=125.0)
        e.facts.update(facts)
        e.objects = {}
        e.handlers['findclosestreferenceoftypefromref'] = (
            lambda obj, base, center, radius: e.objects.get(base))
        e.handlers['getbaseobject'] = lambda obj: next(
            (key for key, ref in e.objects.items() if ref == obj), None)
        e.handlers['getactiveassociatedquests'] = lambda obj, ref, empty: []
        return e

    def tick(self, e, count=1):
        for _ in range(count):
            e.s['clock'] += 5
            e.facts['getcurrentrealtime'] += 5.0
            e.run('WorldTick')

    def hit(self, e, n):
        self.assertIn(n, e.calls, (n, e.calls))
        self.assertTrue(e.run('WorldOK', n), n)

    def miss(self, e, n, count=1):
        before = len(e.calls)
        self.tick(e, count)
        self.assertNotIn(n, e.calls[before:], n)
        self.assertFalse(e.run('WorldOK', n), n)

    def enter(self, e, cell, *keywords):
        e.facts.update(isininterior=True, getparentcell=cell)
        e.keywords = set(keywords)

    def test_first_flake_and_mask_142(self):
        e = self.scene()
        self.tick(e)
        e.facts.update(getcurrentweather=0x4D7FB, getclassification=3)
        self.tick(e)
        self.hit(e, 142)
        e.handlers['getwornform'] = lambda obj, slot: 0x10 if slot == 1 else None
        self.miss(e, 142)
        del e.handlers['getwornform']
        e.facts['getheadingangle'] = 115
        self.miss(e, 142)
        e.facts['getheadingangle'] = 0
        e.run('WorldInit')
        self.miss(e, 142)  # loading into snow does not witness its onset

    def test_powder_and_blizzard_143_144(self):
        e = self.scene(moving=True, getcurrentweather=0x4D7FB, getclassification=3,
                       getsurfacematerialtype='Snow')
        self.miss(e, 143, 2)
        self.tick(e)
        self.hit(e, 143)
        for material in ('MaterialSnow', 'MaterialStairsSnow', 'StairsSnow'):
            e.facts['getsurfacematerialtype'] = material
            self.assertTrue(e.run('WorldOK', 143))
        e.facts.update(getsurfacematerialtype='', getlandmaterialtype='Snow')
        self.assertTrue(e.run('WorldOK', 143))
        e.facts['getsurfacematerialtype'] = 'Stone'
        self.miss(e, 143)
        e.facts['getcurrentweather'] = 0xC8221
        self.tick(e)
        self.hit(e, 144)
        self.miss(e, 142)
        e.facts['getdistance'] = 410
        self.miss(e, 144)

    def test_soaked_and_clearing_145_146(self):
        e = self.scene(moving=True, getcurrentweather=0xC821F, getclassification=2)
        self.miss(e, 145, 2)
        self.tick(e)
        self.hit(e, 145)
        e.facts['isrunning'] = False
        self.miss(e, 145)
        e.facts.update(getclassification=0, getcurrentweather=0x81A)
        self.tick(e)
        self.hit(e, 146)
        e.run('WorldClear')
        self.miss(e, 146)
        e.facts.update(getcurrentweather=0xC821F, getclassification=2)
        self.tick(e, 3)
        self.enter(e, 0x1605E, 0x1CB87)
        self.tick(e)
        e.facts.update(isininterior=False, getclassification=0, getcurrentweather=0x81A)
        self.miss(e, 146)

    def test_plains_directions_and_noon_147_150(self):
        for n, hour, angle, sky, kind in ((147, 10, 0, 0xC821E, 1),
                                          (148, 6, 90, 0x81A, 0),
                                          (149, 18, 135, 0x81A, 0),
                                          (150, 12, 0, 0x81A, 0)):
            with self.subTest(n=n):
                e = self.scene(hour, getanglez=angle, getcurrentweather=sky, getclassification=kind)
                self.tick(e, 2)
                self.hit(e, n)
                e.keywords.add(0x13168)
                self.miss(e, n)
                e.keywords.clear()
                if n in (148, 149):
                    e.facts['getanglez'] = 290
                elif n == 147:
                    e.facts['getcurrentweather'] = 0x12F89
                else:
                    e.facts['isrunning'] = True
                self.miss(e, n)

    def test_private_night_151(self):
        e = self.scene(23, moving=True)
        e.facts['findallreferencesofformtype'] = [0x14, 0x805]
        self.tick(e)
        self.hit(e, 151)
        e.facts['findallreferencesofformtype'].append(0x1A67E)
        self.miss(e, 151)
        e.facts['findallreferencesofformtype'] = []
        self.miss(e, 151)

    def test_dawn_152_and_breaks(self):
        for stop in (None, 'WorldBreak', 'WorldInit', 'WorldClear', 'WorldLoading',
                     'gap', 'stationary', 'early', 'late', 'jump'):
            with self.subTest(stop=stop):
                e = self.scene(1, moving=True)
                for step in range(26):
                    e.facts['getcurrentgametime'] = 10 + (1 + step / 6) / 24
                    if stop == 'early':
                        e.facts['getpositionx'] = min(step, 5) * 160
                    elif stop == 'late':
                        e.facts['getpositionx'] = max(0, step - 7) * 160
                    elif stop == 'jump':
                        e.facts['getpositionx'] = step * 10000
                    elif stop != 'stationary':
                        e.facts['getpositionx'] = step * 160
                    if step == 13:
                        if stop == 'gap':
                            e.s['clock'] += 45
                        elif stop and stop.startswith('World'):
                            e.run(stop)
                    self.tick(e)
                if stop is None:
                    self.hit(e, 152)
                else:
                    self.assertNotIn(152, e.calls)
        e = self.scene(1, moving=True)
        self.tick(e)
        e.facts['getcurrentgametime'] = 10.23
        self.miss(e, 152)

    def test_warm_rock_153(self):
        e = self.scene(getsurfacematerialtype='Dirt')
        e.objects[0x3F863] = 0xDE625
        self.tick(e, 3)
        self.hit(e, 153)
        e.facts['getsurfacematerialtype'] = 'Snow'
        self.miss(e, 153, 3)
        e.objects.clear()
        e.facts['getsurfacematerialtype'] = 'Dirt'
        self.miss(e, 153, 3)

    def test_fire_and_wine_157_158(self):
        e = self.scene(18)
        self.tick(e)
        self.enter(e, 0x1605E, 0x1CB87)
        e.objects.update({0x35F4A: 0x602CB, 0x3133C: 0xC9023})
        self.tick(e)
        self.hit(e, 157)
        self.hit(e, 158)
        e.handlers['haslos'] = lambda obj, target: target != 0xC9023
        self.miss(e, 158)
        e.objects.pop(0x35F4A)
        e.objects[0x35F45] = 123
        self.miss(e, 157)
        del e.handlers['haslos']
        e.run('WorldInit')
        self.miss(e, 158)

    def test_home_door_and_nonempty_shelf_161_162(self):
        e = self.scene()
        self.tick(e)
        self.enter(e, 0x165A8, 0xFC1A3)
        e.facts.update(getactorowner=111, getnumitems=1, getnthform=0xF456D, gettype=27)
        e.objects.update({0x24E26: 0x166A9, 0xDC9E7: 0x102A59})
        self.tick(e)
        self.hit(e, 161)
        self.hit(e, 162)
        e.facts['getnumitems'] = 0
        self.miss(e, 162)
        e.facts['getactorowner'] = 112
        self.miss(e, 161)
        e.facts['getactorowner'] = 111
        e.run('WorldInit')
        self.miss(e, 161)

    def test_epitaph_gear_drips_166_168(self):
        for n, cell, tag, base, ref in ((166, 0xA5A71, 0x130F2, 0xE7A33, 0xE7A34),
                                        (167, 0x7614C, 0x130F0, 0x98663, 0x10C700),
                                        (168, 0x3E908, 0x130EF, 0x2C68B, 0x2F0BE)):
            with self.subTest(n=n):
                e = self.scene(getstate='On')
                self.enter(e, cell, tag)
                e.objects[base] = ref
                self.tick(e)
                self.hit(e, n)
                if n == 167:
                    e.facts['getstate'] = 'off'
                    self.miss(e, n)
                    e.facts['getstate'] = 'On'
                e.keywords.clear()
                self.miss(e, n)
                e.keywords.add(tag)
                e.facts[ref, 'isdisabled'] = True
                self.miss(e, n)

    def test_bridge_169(self):
        e = self.scene(moving=True, getobjectunderfeet=0x22469)
        e.objects[0x22468] = 0x22469
        self.tick(e)
        self.hit(e, 169)
        e.facts['getobjectunderfeet'] = None
        self.miss(e, 169)
        e.facts['getobjectunderfeet'] = e.objects[0x22468] = 0x61443
        self.miss(e, 169)

    def test_camp_and_sign_170_174(self):
        e = self.scene()
        e.objects.update({0x35F47: 0xD9775, 0x3AF9D: 0x54C2C})
        self.tick(e)
        self.hit(e, 170)
        self.hit(e, 174)
        e.keywords.add(0x130DF)
        self.miss(e, 170, 3)
        self.miss(e, 174)
        e.keywords.clear()
        e.objects[0x3AF9D] = 0xD99B9
        self.miss(e, 174)
        e.objects.clear()
        self.miss(e, 170, 3)

    def test_sun_after_tomb_171(self):
        e = self.scene()
        self.enter(e, 0xA5A71, 0x130E2, 0x130F2)
        self.tick(e)
        e.facts.update(isininterior=False, getparentcell=0x9042)
        e.keywords.clear()
        self.tick(e)
        self.hit(e, 171)
        e.facts['getclassification'] = 2
        self.miss(e, 171)
        e.facts['getclassification'] = 0
        self.tick(e, 6)
        self.miss(e, 171)

    def test_pool_and_steam_172(self):
        e = self.scene(getpositionx=136773, getpositiony=-27031)
        e.objects.update({0x7D44F: 0x93B65, 0xE4E22: 0x864CE})
        self.tick(e, 2)
        self.hit(e, 172)
        e.objects.pop(0xE4E22)
        self.miss(e, 172, 3)
        e.objects[0xE4E22] = 0x864CE
        e.facts['getpositionx'] = 0
        self.miss(e, 172, 3)

    def test_matching_blessing_then_departure_173(self):
        e = self.scene()
        e.objects[0x100780] = 0x1067F9
        self.tick(e)
        e.run('WorldBlessing', 0xFB990)  # Mara effect at a Talos altar
        e.facts[0x14, 'getdistance'] = 520
        self.miss(e, 173)
        e.facts[0x14, 'getdistance'] = 125
        e.handlers['getactiveassociatedquests'] = lambda *args: [501]
        e.run('WorldBlessing', 0xFB992)
        e.facts[0x14, 'getdistance'] = 520
        self.miss(e, 173)
        e.handlers['getactiveassociatedquests'] = lambda *args: []
        e.facts[0x14, 'getdistance'] = 125
        e.run('WorldBlessing', 0xFB992)
        self.miss(e, 173)
        e.facts[0x14, 'getdistance'] = 520
        self.tick(e)
        self.hit(e, 173)
        self.tick(e, 9)
        self.miss(e, 173)

    def test_no_candidates_in_combat_or_after_dismissal(self):
        e = self.scene(isincombat=True, getcurrentweather=0xC8221, getclassification=3)
        self.tick(e)
        self.assertFalse(e.calls)
        e.facts.update(isincombat=False, isplayerteammate=False)
        self.miss(e, 144)


WORLD_SLOTS = (*range(142, 154), 157, 158, 161, 162, *range(166, 175))


class WorldIntegration(unittest.TestCase):
    """Fresh state per line. No direct writes to script state or selector globals."""
    scene = WorldTests.scene
    enter = WorldTests.enter

    @staticmethod
    def poll(e, count=1):
        for _ in range(count):
            e.facts['getcurrentrealtime'] += 2
            e.run('OnUpdate')

    @staticmethod
    def door(e):
        e.menus.add('Loading Menu')
        e.run('OnMenuOpen', 'Loading Menu')
        e.menus.clear()
        e.run('OnMenuClose', 'Loading Menu')

    def witness(self, n):
        hour = {148: 6, 149: 18, 150: 12, 151: 23, 152: 1, 158: 18}.get(n, 10)
        e = self.scene(hour, moving=n in (143, 145, 151, 152, 169))
        if n in (142, 143):
            if n == 142:
                self.poll(e)
            e.facts.update(getcurrentweather=0x4D7FB, getclassification=3,
                           getsurfacematerialtype='Snow')
        elif n == 144:
            e.facts.update(getcurrentweather=0xC8221, getclassification=3)
        elif n in (145, 146):
            e.facts.update(getcurrentweather=0xC821F, getclassification=2)
            if n == 146:
                self.poll(e, 5)
                e.facts.update(getcurrentweather=0x81A, getclassification=0)
        elif n == 147:
            e.facts.update(getcurrentweather=0xC821E, getclassification=1)
        elif n in (148, 149):
            e.facts['getanglez'] = 90 if n == 148 else 135
        elif n == 151:
            e.facts['findallreferencesofformtype'] = [0x14, 0x805]
        elif n == 152:
            for i in range(26):
                e.facts.update(getcurrentgametime=10 + (1 + i / 6) / 24, getpositionx=i * 160)
                self.poll(e, 2)
        elif n == 153:
            e.objects[0x3F863] = 0xDE625
        elif n in (157, 158):
            self.poll(e)
            self.door(e)
            self.enter(e, 0x1605E, 0x1CB87)
            e.objects.update({0x35F4A: 0x602CB} if n == 157 else {0x3133C: 0xC9023})
        elif n in (161, 162):
            self.poll(e)
            self.door(e)
            self.enter(e, 0x165A8, 0xFC1A3)
            e.facts.update(getactorowner=111, getnumitems=1, getnthform=0xF456D, gettype=27)
            e.objects.update({0x24E26: 0x166A9} if n == 161 else {0xDC9E7: 0x102A59})
        elif n in (166, 167, 168):
            cell, tag, base, ref = {
                166: (0xA5A71, 0x130F2, 0xE7A33, 0xE7A34),
                167: (0x7614C, 0x130F0, 0x98663, 0x10C700),
                168: (0x3E908, 0x130EF, 0x2C68B, 0x2F0BE)
            }[n]
            self.enter(e, cell, tag)
            e.objects[base] = ref
            e.facts['getstate'] = 'On'
        elif n == 169:
            e.objects[0x22468] = e.facts['getobjectunderfeet'] = 0x22469
        elif n == 170:
            e.objects[0x35F47] = 0xD9775
        elif n == 171:
            self.enter(e, 0xA5A71, 0x130F2)
            self.poll(e)
            self.door(e)
            e.facts.update(isininterior=False, getparentcell=0x9042)
            e.keywords.clear()
        elif n == 172:
            e.facts.update(getpositionx=136773, getpositiony=-27031)
            e.objects.update({0x7D44F: 0x93B65, 0xE4E22: 0x864CE})
        elif n == 173:
            e.objects[0x100780] = 0x1067F9
            e.handlers['getdistance'] = lambda obj, target: 125
            e.run('OnMagicEffectApply', 0x14, 0xFB992, pex=A)
            e.handlers['getdistance'] = lambda obj, target: 520 if target == 0x1067F9 else 125
        elif n == 174:
            e.objects[0x3AF9D] = 0x54C2C
        for _ in range(8):
            if e.globals.get(0xC03) == n:
                break
            self.poll(e)
        self.assertIn(n, e.calls, (n, e.calls))
        self.assertEqual(e.globals.get(0xC03), n, (n, e.calls, e.s['request']))
        self.assertEqual(e.run('Heard', n), 0)
        return e

    def check_utterance(self, n):
        e = self.witness(n)
        e.play(n)
        self.assertEqual(e.run('Heard', n), e.run('Today'))
        self.assertFalse(e.run('Eligible', n))
        self.assertEqual(e.globals.get(0xC03), 0)
        self.assertEqual(e.s['request'], 0)
        self.assertGreaterEqual(e.s['nextBark'] - e.s['clock'], 90)

    def test_bridge_can_finish_on_far_bank_only(self):
        for dx in (1400, 6000):
            e = self.witness(169)
            p = load(frag(169))
            e.run('Fragment_0', 0x805, pex=p)
            e.facts.update(getpositionx=dx, getobjectunderfeet=None, isrunning=False)
            self.poll(e, 2)
            e.facts['getcurrentrealtime'] += 0.65
            e.run('Fragment_1', 0x805, pex=p)
            self.assertEqual(bool(e.run('Heard', 169)), dx == 1400)

    def test_altar_requires_players_own_effect(self):
        e = self.scene()
        e.objects[0x100780] = 0x1067F9
        e.run('OnMagicEffectApply', 0x805, 0xFB992, pex=A)
        e.handlers['getdistance'] = lambda obj, target: 520 if target == 0x1067F9 else 125
        self.poll(e, 3)
        self.assertNotIn(173, e.calls)


for _n in WORLD_SLOTS:
    setattr(WorldIntegration, f'test_scene_{_n}', lambda self, n=_n: self.check_utterance(n))


if __name__ == '__main__':
    unittest.main()
