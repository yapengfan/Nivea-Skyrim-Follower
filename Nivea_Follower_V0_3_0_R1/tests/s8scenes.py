"""Execute the actual scene functions in the compiled controller.
Only the home/ring authority and the engine's environmental observations are fixtures.
These tests never imply that the meshes, furniture AI or invitation menus worked in Skyrim.
"""
import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'qa'))
from runtime import Engine

PLAYER, NIV = 0x14, 0x805


class Site(Engine):
    home = ring = False

    def run(self, name, *args, **kw):
        if name == 'N8Home':
            return self.home
        if name == 'N8Ring':
            return self.ring
        return super().run(name, *args, **kw)

    def __init__(self):
        super().__init__()
        self.s.update(clock=300, b6Level=3, r8Authority=1)
        self.facts.update(isrunning=False, isplayerteammate=False, getactualwaterlevel=-250.0)
        self.facts[NIV, 'isplayerteammate'] = True
        self.refs = {62: [NIV]}
        self.closest = {}
        self.handlers['findallreferencesofformtype'] = lambda _, center, kind, radius: self.refs.get(kind, [])
        self.handlers['findclosestreferenceoftypefromref'] = lambda _, base, center, radius: self.closest.get(base)

    def place(self, base, ref=None):
        ref = ref or (base + 0x1000000)
        self.closest[base] = ref
        self.facts[ref, 'getbaseobject'] = base
        return ref

    def marry(self):
        self.s.update(r8Wedding=11, r8Authority=3)
        self.home = True
        self.keywords.discard(self.s['innTag'])

    def at(self, hour, day=10):
        self.facts['getcurrentgametime'] = day + hour / 24

    def tick(self, seconds=2):
        self.facts['getcurrentrealtime'] += seconds
        self.s['clock'] += seconds
        self.run('R8SceneTick')

    def menu(self, name, start):
        if start:
            self.menus.add(name)
        else:
            self.menus.discard(name)
        if name == 'Dialogue Menu':
            self.facts['getdialoguetarget'] = NIV if start else None
            self.facts[NIV, 'getdialoguetarget'] = PLAYER if start else None
        self.run('R8SceneMenu', name, start)

    def sleep(self, aborted=False, wake=7):
        self.at(22)
        self.run('R8SceneSleepStart', self.facts['getcurrentgametime'])
        self.at(wake, 11)
        self.run('R8SceneSleepStop', aborted)

    def outside(self, world=0x3C):
        self.facts.update(isininterior=False, getworldspace=world, getparentcell=0x9733)

    def shore(self):
        self.outside()
        self.facts.update(getpositionx=14061, getpositiony=-47273, getpositionz=-230)
        self.place(0xA2967)

    def table(self):
        self.refs[34] = [self.place(0x2F239)]
        cup = self.place(0x319E3)
        self.refs[32] = [cup]
        self.facts[cup, 'getpositionz'] = 62
        self.facts['getsitstate'] = 3

    def read(self, book=0xF456D):
        self.menu('Book Menu', True)
        self.run('R8SceneRead', book)
        self.menu('Book Menu', False)

    def commit(self, edge):
        self.run('R8SceneCommit', edge)

    def check(self, *edges):
        for edge in edges:
            value = self.run('R8Scene', abs(edge))
            if bool(value) != (edge > 0):
                raise AssertionError(f'R{abs(edge):03d} expected {edge > 0}, got {value!r}')


class SceneChecks(unittest.TestCase):
    def test_safety_and_partner_target(self):
        e = Site()
        self.assertTrue(e.run('R8Private'))
        e.menu('Dialogue Menu', True)
        self.assertTrue(e.run('R8Private'))
        e.facts[NIV, 'getdialoguetarget'] = 0x198AF
        self.assertFalse(e.run('R8Private'))
        e.menu('Dialogue Menu', False)
        for field in ('isincombat', 'isalerted', 'isweaponDrawn', 'issneaking', 'getcurrentscene',
                      'isonmount', 'istrespassing', 'isbleedingout', 'isinmenumode', 'isplaying'):
            e.facts[field.lower()] = True
            self.assertFalse(e.run('R8Private'), field)
            e.facts.pop(field.lower())
        for menu in ('BarterMenu', 'Book Menu', 'ContainerMenu', 'Sleep/Wait Menu', 'Loading Menu',
                     'Training Menu', 'Lockpicking Menu'):
            e.menus.add(menu)
            self.assertFalse(e.run('R8Private'), menu)
            e.menus.clear()

    def test_no_inferred_privacy(self):
        e = Site()
        e.refs = {62: []}
        self.assertFalse(e.run('R8Private'))
        e.refs[43] = [PLAYER, NIV, 45]
        e.tick()
        self.assertFalse(e.run('R8Private'))
        e.facts[45, 'getdistance'] = 600
        e.facts[45, 'isplayerteammate'] = True
        e.tick()
        self.assertFalse(e.run('R8Private'))
        e.facts[45, 'isplayerteammate'] = False
        e.tick()
        self.assertTrue(e.run('R8Private'))
        e.facts[NIV, 'getparentcell'] = 111
        self.assertFalse(e.run('R8Private'))

    def test_dismissed_only_at_shared_home(self):
        e = Site()
        e.facts[NIV, 'isplayerteammate'] = False
        self.assertFalse(e.run('R8Private'))
        e.marry()
        self.assertTrue(e.run('R8Private'))
        e.home = False
        self.assertFalse(e.run('R8Private'))

    def test_night_evidence_and_rental_expiry(self):
        e = Site()
        e.check(-1, -3, -5, 8, -13, 14, -16, 17)
        e.at(21)
        e.check(1, 3, 5, -13, 14)
        e.s.update(d6PaidCell=100, d6InnUntil=12)
        e.check(13, -14, 16, -17)
        e.at(3, 11)
        e.check(13)
        e.at(21, 11)
        e.check(-13)
        e.outside()
        e.check(-8)
        e.place(0x35F49)
        e.check(8)

    def test_seated_distance_and_standing_for_dialogue(self):
        e = Site()
        e.check(-10, 11)
        e.facts.update(getsitstate=3, getdistance=100)
        e.check(-10, 11)
        e.facts['getdistance'] = 180
        e.tick()
        e.check(10, -11)
        e.menu('Dialogue Menu', True)
        e.facts[NIV, 'getsitstate'] = 0
        e.check(10)
        e.tick(36)
        e.check(-10, 11)

    def test_new_talk_only_after_completed_answer(self):
        e = Site()
        for decision, later in ((12, 18), (20, 23)):
            e.check(-later)
            e.menu('Dialogue Menu', True)
            e.commit(decision)
            e.check(-later)
            e.menu('Dialogue Menu', False)
            e.check(later)
            e.run('R8SceneInit')
            e.check(later)

    def test_morning_and_late_reunion_are_disjoint(self):
        e = Site()
        e.commit(11)
        e.check(-19, -22)
        e.sleep()
        e.check(19, -22)
        e.tick(180)
        e.check(-19, 22)
        e.run('R8SceneInit')
        e.check(-19, 22)
        for abort, wake in ((True, 7), (False, 10.5), (False, 4)):
            e = Site()
            e.commit(15)
            e.sleep(abort, wake)
            e.check(-19, 22 if wake >= 5 else -22)

    def test_reunion_and_cooldowns(self):
        e = Site()
        e.commit(10)
        e.check(-81)
        e.at(9, 11)
        e.facts['isincombat'] = True
        e.tick()
        e.facts['isincombat'] = False
        e.check(-22)
        e.tick(30)
        e.check(22, -81)
        e.tick(120)
        e.check(81)
        e.commit(81)
        e.check(-81)

    def test_no_proposal_or_epilogue_on_same_day(self):
        e = Site()
        e.check(-45, -46, -52, -72, -73, -74)
        e.commit(43)
        e.at(9, 11)
        e.check(45, 46, 52)
        e.commit(49)
        e.check(-45, -46, -52)
        e.commit(70)
        e.check(-72, -73, -74)
        e.at(9, 12)
        e.check(72, 73, 74)

    def test_bank_needs_actual_low_water_and_sight_lines(self):
        e = Site()
        e.shore()
        e.check(33, 34, 35, -91)
        for name, invalid in dict(isininterior=True, isswimming=True, getpositionx=3041,
                getpositionz=0, getactualwaterlevel=-80, haslos=False, getworldspace=0x1691D).items():
            old = e.facts.get(name)
            e.facts[name] = invalid
            e.check(-33)
            e.facts[name] = old
        e.facts['getobjectunderfeet'] = e.place(0x22468, 0x22469)
        e.check(-33)
        e.facts['getobjectunderfeet'] = None
        e.facts.update(getpositionx=15007, getpositiony=-44029)
        e.check(-33)
        e.place(0x58EFB)
        e.check(33)
        e.at(22)
        e.check(-33)

    def test_after_date_and_return_require_departure(self):
        e = Site()
        e.shore()
        e.menu('Dialogue Menu', True)
        e.commit(34)
        e.menu('Dialogue Menu', False)
        e.tick()
        e.check(-42, -91)
        e.facts['getpositionx'] += 905
        e.tick()
        e.check(42)
        e.facts['getpositionx'] -= 905
        e.check(-42, -91)
        e.at(9, 11)
        e.run('R8SceneInit')
        e.check(91)
        e.commit(27)
        e.check(-42, -91)

    def test_market_requires_real_vendor_stall_and_fruit(self):
        for world, vendor, stall in ((0x37EDF, 0x198AF, 0x64B87), (0x1691D, 0x1B12E, 0xF3C72)):
            e = Site()
            e.outside(world)
            e.refs[62].append(vendor)
            e.place(stall)
            e.check(-36)
            e.place(0x64B2E)
            e.check(-36)
            e.handlers['getoffersservices'] = lambda _, who: who == vendor
            self.assertTrue(e.run('R8Private'))
            e.check(36, 37, 38, -76, -81)
            e.commit(37)
            e.menu('Dialogue Menu', False)
            e.facts['getpositionx'] = 1100
            e.tick()
            e.facts['getpositionx'] = 0
            e.check(92)
            e.menu('BarterMenu', True)
            e.check(-36, -92)
            e.menu('BarterMenu', False)
            e.check(36, -92)
            e.facts[vendor, 'isdead'] = True
            e.check(-36)

    def test_inn_date_and_two_cups_on_same_table(self):
        e = Site()
        e.table()
        e.check(39, 40, 41)
        e.menu('Dialogue Menu', True)
        e.commit(41)
        e.menu('Dialogue Menu', False)
        e.facts['getparentcell'] = 102
        e.tick()
        e.check(42)
        e.facts['getparentcell'] = 100
        e.at(9, 11)
        e.check(-93)
        mug = e.place(0xB9BDC)
        e.refs[32].append(mug)
        e.check(-93)
        e.facts[mug, 'getpositionz'] = 62
        e.check(93)
        e.facts['getsitstate'] = 0
        e.check(-39, -93)


    def test_visit_for_wedding_does_not_allow_unrelated_side(self):
        e = Site()
        e.facts[NIV, 'isplayerteammate'] = False
        e.s.update(r8Node=28, r8Authority=2, r8Accepted=True, r8Booking=1)
        self.assertTrue(e.run('R8Private'))
        self.assertTrue(e.run('R8Allowed', 75))
        self.assertFalse(e.run('R8Allowed', 76))
        e.s.update(r8Wedding=11, r8Authority=3, r8Node=29)
        self.assertTrue(e.run('R8Private'))
        self.assertFalse(e.run('R8Allowed', 76))
        e.facts['getdistance'] = 510
        self.assertFalse(e.run('R8Private'))

    def test_side_replies_expire_across_room_and_load(self):
        e = Site()
        e.check(76, -77, -78)
        e.commit(76)
        e.check(77, 78)
        e.facts['getparentcell'] = 108
        e.check(-77, -78)
        e.run('R8SceneInit')
        e.facts['getparentcell'] = 100
        e.check(-77, -78)
        e.commit(76)
        e.tick(90)
        e.check(-77, -78)

    def test_facing_exterior_door_near_sunset(self):
        e = Site()
        e.at(18)
        e.refs[29] = [498]
        e.facts[498, 'getdoordestination'] = 499
        e.tick()
        e.check(-82)
        e.facts[499, 'isininterior'] = False
        e.handlers['getdoordestination'] = lambda _, door: 499
        e.facts['getheadingangle'] = 100
        e.tick()
        e.check(-82)
        e.facts['getheadingangle'] = 20
        e.tick()
        e.check(82, -83, -84)
        e.commit(82)
        e.refs[29] = []
        e.tick(22)
        e.check(82, 83, 84)
        e.tick(68)
        e.check(-82, -83, -84)

    def test_stop_at_signpost_and_leave(self):
        e = Site()
        e.outside()
        e.place(0x3AF9D, 0x54C2C)
        e.facts['getanimationvariablefloat'] = 20
        e.facts[NIV, 'getanimationvariablefloat'] = 0
        e.tick()
        del e.facts[NIV, 'getanimationvariablefloat']
        e.facts['getanimationvariablefloat'] = 0
        e.tick()
        e.check(-85)
        e.facts['getanimationvariablefloat'] = 20
        e.tick()
        e.check(-85)
        e.facts['getanimationvariablefloat'] = 0
        e.tick()
        e.check(85)
        e.commit(85)
        e.tick(18)
        e.check(85, 86, 87)
        e.closest.clear()
        e.check(-85, -86, -87)

    def test_ordinary_book_close_backs_off_for_prior_read_aloud(self):
        e = Site()
        e.read(0xDEAD)
        e.check(-88, -111)
        e.read()
        e.check(88, 111)
        e.s['request'] = 1176
        e.check(-88, -111)
        e.s['request'] = 0
        e.run('D2Stamp', 176, 11)
        e.check(-88, -111)
        e.read()
        e.commit(88)
        e.tick(80)
        e.check(88, 89, 90, -111)
        e.s['request'] = 13
        e.check(-88, -89, -90)
        e.s['request'] = 0
        e.read(0xDEAD)
        e.check(-88, -89, -90, -111)
        e.read()
        e.check(88)
        e.run('R8SceneAway')
        e.check(-88, -89, -90)

    def test_snow_before_fire_not_same_outing_as_first_line(self):
        for prior in (True, False):
            e = Site()
            e.outside()
            e.facts['getclassification'] = 3
            if prior:
                e.run('D2Stamp', 193, 10)
            e.tick()
            e.facts.update(getparentcell=100, isininterior=True)
            e.tick()
            if not prior:
                e.run('D2Stamp', 193, 11)
            e.place(0x35F49)
            e.check(-94)
            e.facts['getsitstate'] = 3
            e.check(94 if prior else -94)
            e.tick(76)
            e.check(-94)

    def test_six_seconds_side_by_side_then_stop(self):
        for angle, stamp, match in ((90, 10, True), (15, 10, False), (90, 11, False)):
            e = Site()
            e.outside()
            e.run('D2Stamp', 174, stamp)
            e.facts.update(getanimationvariablefloat=20, getheadingangle=angle)
            for _ in range(3):
                e.tick()
            e.check(-95)
            e.facts['getanimationvariablefloat'] = 0
            e.tick()
            e.check(95 if match else -95)
            e.refs[62].append(700)
            e.check(-95)

    def test_inn_meeting_and_letter(self):
        e = Site()
        e.check(-96, 102)
        e.refs[40] = [e.place(0x10E42F)]
        e.check(96)
        e.commit(96)
        e.check(97, 98)
        e.facts['isfurnitureinuse'] = True
        e.check(-96, -97, -98)
        e.commit(102)
        e.check(103, 104)
        e.s['request'] = 1184
        e.check(-102, -103, -104)

    def test_crafting_late_afternoon_at_home(self):
        e = Site()
        e.marry()
        e.at(17)
        e.run('R8SceneCraft', e.place(0xDEAD), 4)
        e.check(-99)
        e.run('R8SceneCraft', e.place(0xBAD0D), 4)
        e.check(99)
        e.commit(99)
        e.tick(51)
        e.check(99, 100, 101)
        e.menu('Crafting Menu', True)
        e.check(-99, -100, -101)
        e.menu('Crafting Menu', False)
        e.check(-99, -100, -101)
        e.run('R8SceneCraft', e.place(0xBAD0D), 4)
        e.at(21)
        e.check(-99)

    def test_shelf_requires_changed_contents_and_book(self):
        e = Site()
        e.marry()
        e.facts['getmenucontainer'] = e.place(0xDC9E7)
        e.menu('ContainerMenu', True)
        e.menu('ContainerMenu', False)
        e.check(-105)
        e.menu('ContainerMenu', True)
        e.facts.update(getnumitems=1, getnthform=0xF456D)
        e.menu('ContainerMenu', False)
        e.check(-105)
        e.facts['gettype'] = 27
        e.check(105)
        e.commit(105)
        e.check(106, 107)
        e.menu('ContainerMenu', True)
        e.menu('ContainerMenu', False)
        e.check(-105, -106, -107)
        e.home = False
        e.check(-105, -106, -107)

    def test_sleep_requires_confirmed_shared_bed(self):
        for base, same, ok in ((0x3B6E8, True, True), (0xDEAD, True, False), (0x3B6E8, False, False)):
            e = Site()
            e.marry()
            bed = e.place(base)
            e.facts[NIV, 'getsleepstate'] = 3
            e.facts[NIV, 'getfurniturereference'] = bed
            e.facts['isfurnitureinuse'] = True
            e.facts[PLAYER, 'getfurniturereference'] = bed if same else 50
            e.sleep()
            e.facts[NIV, 'getsleepstate'] = 0
            e.check(108 if ok else -108)
            e.tick(181)
            e.check(-108)

    def test_promises_pot_and_ring(self):
        e = Site()
        e.marry()
        e.table()
        e.check(-109, -110, -112)
        e.commit(71)
        e.check(-109)
        e.at(12, 11)
        e.check(-109)
        soup = e.place(0xF431E)
        e.facts[soup, 'getpositionz'] = 57
        e.refs[46] = [soup]
        e.check(109)
        e.s['request'] = 1186
        e.check(-109)
        e.ring = True
        e.check(112)
        e.commit(70)
        e.check(110)
        e.facts['isalerted'] = True
        e.tick()
        e.check(-110)

    def test_walk_later_day_both_moving_on_road(self):
        e = Site()
        e.marry()
        e.commit(59)
        e.home = False
        e.outside()
        e.facts['getobjectunderfeet'] = e.place(0x1C42F)
        e.facts['getanimationvariablefloat'] = 20
        e.check(-113)
        e.at(12, 11)
        e.check(113)
        e.facts['isrunning'] = True
        e.check(-113)
        e.facts.update(isrunning=False, getobjectunderfeet=None)
        e.check(-113)


if __name__ == '__main__':
    unittest.main()
