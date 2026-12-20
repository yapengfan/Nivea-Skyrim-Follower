"""Offline fixtures use asserted facts. No Skyrim or Papyrus process is started."""
import json
import unittest

from daily import BLOCKS, Daily, Scene
from events import CITIES, FOLLOWUPS, LINES, OPENERS, PREFIX, REPLIES, RULES


def nv(key):
    return PREFIX + key


def scene(stay, facts="", *, without=""):
    common = "safe near present verified_scene following witnessed_while_following"
    return Scene(stay, frozenset((common + " " + facts).split()) - set(without.split()))


def fixture(line, stay="one", *, reply=False, extra="", without=""):
    facts = set(RULES[line])
    if "_WHO_" in line:
        facts.update("private target_alive target_friendly target_current scene_over out_of_earshot".split())
        facts.add("target:" + line.split("_")[3])
    if LINES[line]["MinBond"] == "挚友":
        facts.add("friend_confirmed")
    if reply:
        facts.update({"player_initiated", "still_valid:" + LINES[line]["GroupID"]})
    return scene(stay, " ".join(facts) + " " + extra, without=without)


class Tests(unittest.TestCase):
    def play(self, m, event, here, expected, *, manual=False):
        clip = m.observe(event, here, manual=manual)
        self.assertIsNotNone(clip, expected)
        self.assertEqual(clip.line, expected)
        self.assertTrue(m.finish(clip, here, completed=True))
        return clip

    def branch(self, opener, choice, *, complete=True):
        m = Daily(friend_support=True)
        here = fixture(opener)
        talk = fixture(opener, reply=True)
        group = LINES[opener]["GroupID"]
        clip = m.observe(1, here)
        self.assertEqual(clip.line, opener)
        self.assertFalse(m.options(talk))
        self.assertTrue(m.finish(clip, here, completed=True))
        self.assertFalse(m.options(here))
        self.assertEqual(m.options(talk), (group + "_A", group + "_B"))
        a = m.answer(group + "_" + choice, talk)
        self.assertIsNotNone(a)
        self.assertFalse(m.options(talk))
        self.assertFalse(m.state["due"])
        self.assertEqual(m.finish(a, talk, completed=complete), complete)
        self.assertIsNone(m.answer(group + ("_B" if choice == "A" else "_A"), talk))
        self.assertFalse(m.finish(a, talk, completed=True))
        self.assertEqual(m.state["choices"][group], a.line)
        return m

    def test_full_catalog_and_mutually_exclusive_26_pairs(self):
        self.assertEqual((len(LINES), len(OPENERS), len(REPLIES), len(FOLLOWUPS)), (174, 26, 52, 12))
        for opener in sorted(OPENERS):
            for choice in "AB":
                with self.subTest(opener=opener, choice=choice):
                    m = self.branch(opener, choice)
                    answer = LINES[opener]["GroupID"] + "_" + choice
                    self.assertTrue(LINES[answer]["PlayerEN"] and LINES[answer]["PlayerZH"])
                    self.assertEqual(set(m.state["heard"]), {opener, answer})
                    self.assertEqual(set(m.state["due"]), {answer + "2"} if "_CHAT_" in answer else set())

    def test_all_six_callback_pairs_after_save_dismiss_and_rehire(self):
        for target in sorted(FOLLOWUPS):
            with self.subTest(target=target):
                group = LINES[target]["GroupID"]
                m = self.branch(group + "_O", target[-2])
                m.dismiss()
                m = Daily.load(m.save(), friend_support=True)
                m.advance(180, day=1)
                here = fixture(target, "second")
                self.play(m, 2, here, target)
                self.assertFalse(m.state["due"])
                m.advance(180, day=2)
                next_clip = m.observe(3, fixture(target, "third"))
                self.assertNotEqual(getattr(next_clip, "line", None), target)

    def test_all_57_singles_require_their_facts(self):
        singles = [k for k in LINES if LINES[k]["Node"] == "单句"]
        self.assertEqual(len(singles), 57)
        for line in singles:
            with self.subTest(line=line):
                manual = LINES[line]["Repeat"] == "OPEN"
                extra = "player_initiated" if manual else ""
                omit = ""
                if line == nv("DAILY_BACK_01"):
                    extra += " waiting"
                    omit = "following"
                m = Daily(friend_support=True)
                current = fixture(line, extra=extra, without=omit)
                self.play(m, 1, current, line, manual=manual)
                for term in RULES[line]:
                    incomplete = Scene("one", current.facts - {term})
                    c = Daily(friend_support=True).observe(1, incomplete, manual=manual)
                    self.assertNotEqual(getattr(c, "line", None), line, term)
                if manual:
                    self.assertIsNone(Daily(friend_support=True).observe(1, current))
                if LINES[line]["MinBond"] == "挚友":
                    c = Daily().observe(1, current, manual=manual)
                    self.assertNotEqual(getattr(c, "line", None), line)

    def test_every_city_first_arrival_and_landmark(self):
        for city in CITIES:
            for suffix in ("01", "02"):
                line = nv(f"CITY_{city}_{suffix}")
                with self.subTest(line=line):
                    m = Daily()
                    self.assertIsNone(m.observe(1, fixture(line)))
                    m.arrive(city, together=True)
                    self.assertIsNone(m.observe(2, fixture(line, without="at:" + city)))
                    self.play(m, 3, fixture(line), line)

    def test_priority_and_reject_unrelated_legacy_trigger(self):
        m = Daily()
        opener = nv("WHO_FAR_O")
        self.play(m, 1, fixture(opener, extra="book_closed_normal lodging"), opener)
        m = self.branch(nv("CHAT_PAGE_O"), "B")
        m.advance(100)
        self.play(m, 2, fixture(opener, "table", extra="pie_eaten lodging"), nv("CHAT_PAGE_B2"))
        self.assertIsNone(Daily().observe(1, scene("room", "legacy:NV_GREETING_001"), manual=True))
        self.assertIsNone(Daily().observe(1, scene("room", "legacy:NV_ENV_005")))

    def test_interruption_is_not_a_completed_once(self):
        m = Daily()
        line = nv("CHAT_RAIN_O")
        clip = m.observe(1, fixture(line))
        self.assertFalse(m.finish(clip, fixture(line, extra="combat"), completed=True))
        self.assertFalse(m.state["pending"])
        m.advance(90)
        self.play(m, 2, fixture(line, "other"), line)
        self.assertFalse(m.finish(clip, fixture(line), completed=True))
        self.assertTrue(m.state["pending"])

    def test_no_completion_no_memory(self):
        opener = nv("CHAT_PAGE_O")
        m = Daily()
        clip = m.observe(1, fixture(opener))
        self.assertFalse(m.finish(clip, fixture(opener), completed=False))
        self.assertFalse(m.state["heard"])
        self.assertFalse(m.options(fixture(opener, reply=True)))
        m = self.branch(opener, "B", complete=False)
        self.assertFalse(m.state["due"])
        self.assertNotIn(nv("CHAT_PAGE_B"), m.state["heard"])
        m.advance(90)
        self.play(m, 2, scene("two", "pie_eaten lodging"), nv("INN_PIE_01"))

    def test_farengar_after_leaving_only_until_day_end(self):
        line = nv("WHO_FAR_O")
        for missing in ("dragonsreach", "farengar_conversation", "left_study", "out_of_earshot",
                        "target:FAR", "target_current", "private", "target_alive", "target_friendly"):
            self.assertIsNone(Daily().observe(1, fixture(line, without=missing)))
        m = Daily()
        self.play(m, 1, fixture(line), line)
        m.advance(1200)
        talk = fixture(line, "inn", reply=True)
        self.assertEqual(len(m.options(talk)), 2)
        self.assertFalse(m.options(fixture(line, "inn", reply=True, without="target_current")))
        for bad in ("dead", "target_hostile", "wrong_target"):
            other = Daily.load(m.save())
            self.assertFalse(other.options(fixture(line, "inn", reply=True, extra=bad)))
            self.assertFalse(other.options(talk))
        m.advance(day=1)
        self.assertFalse(m.options(talk))

    def test_serana_meeko_lydia(self):
        ser, dog, lyd = map(nv, ("WHO_SER_O", "WHO_MEE_O", "WHO_LYD_O"))
        for missing in ("dawnguard", "serana_hood_raised", "hood_verified", "sunny_day"):
            self.assertIsNone(Daily().observe(1, fixture(ser, without=missing)))
        self.play(Daily(), 1, fixture(dog, without="out_of_earshot"), dog)
        self.assertIsNone(Daily().observe(1, fixture(dog, without="target_alive")))
        self.play(Daily(), 1, fixture(lyd), lyd)

    def test_player_conversations_time_out_or_end_when_leaving(self):
        line = nv("CHAT_QUIET_O")
        talk = fixture(line, reply=True)
        self.assertIsNone(Daily().observe(1, fixture(line)))
        self.assertIsNone(Daily(friend_support=True).observe(1, fixture(line, without="friend_confirmed")))
        m = Daily(friend_support=True)
        self.play(m, 1, fixture(line), line)
        self.assertFalse(Daily.load(m.save()).options(talk))
        self.assertFalse(m.options(fixture(line, reply=True, without="still_valid:NV_D1_CHAT_QUIET")))
        left = Daily.load(m.save(), friend_support=True)
        self.assertFalse(left.options(fixture(line, "road", reply=True)))
        self.assertFalse(left.options(talk))
        m.advance(900, paused=True)
        m.advance(89.99)
        self.assertEqual(len(m.options(talk)), 2)
        m.advance(0.01)
        self.assertFalse(m.options(talk))
        self.assertFalse(m.state["due"])

    def test_page_and_pie_priority(self):
        page = nv("CHAT_PAGE_O")
        m = self.branch(page, "B")
        m.advance(90)
        self.play(m, 2, scene("table", "lodging pie_eaten"), nv("CHAT_PAGE_B2"))
        self.assertIsNone(m.observe(2, scene("table2", "lodging pie_eaten")))
        m = self.branch(page, "A")
        m.advance(90)
        self.play(m, 2, scene("table", "lodging pie_eaten"), nv("INN_PIE_01"))
        m.advance(90, day=1)
        self.play(m, 3, scene("desk", "book_closed_normal owned_home past_midnight lodging"),
                  nv("CHAT_PAGE_A2"))
        self.assertNotIn(nv("CHAT_PAGE_B2"), m.state["heard"])

    def test_missed_morning_and_expired_fork(self):
        for choice in "AB":
            m = self.branch(nv("CHAT_BED_O"), choice)
            m.advance(180, day=1, morning_over=True)
            self.assertFalse(m.state["due"])
            m.advance(day=2)
            self.assertIsNone(m.observe(2, scene("inn", "morning slept_indoors")))
        m = self.branch(nv("CHAT_FORK_O"), "A")
        m.advance(119)
        self.assertIsNone(m.observe(2, scene("road", "fork_left wild_travel")))
        m.advance(481)
        self.assertFalse(m.state["due"])

    def test_all_nine_cities_and_four_heard_gates(self):
        gates = {"WHI": "02", "RIF": "02", "MAR": "02", "MOR": "01"}
        self.assertEqual(len(CITIES), 9)
        for city in CITIES:
            with self.subTest(city=city):
                group = nv("CITY_" + city + "_")
                ret = group + "03"
                need = group + gates[city] if city in gates else ""
                self.assertEqual(LINES[ret]["RequiresHeard"], need)
                m = Daily()
                self.assertFalse(m.arrive(city))
                self.assertTrue(m.arrive(city, together=True))
                self.assertFalse(m.arrive(city, together=True))
                if need:
                    self.play(m, 1, fixture(need), need)
                m.advance(90, day=1)
                self.assertIsNone(m.observe(2, fixture(ret, "still_here")))
                self.assertTrue(m.leave(city))
                self.assertTrue(m.arrive(city, together=True))
                self.assertIsNone(m.observe(3, fixture(ret, "same_day")))
                self.assertIsNone(m.observe(4, fixture(group + "01", "missed_first")))
                m.leave(city)
                m = Daily.load(m.save())
                m.advance(90, day=2)
                m.arrive(city, together=True)
                self.play(m, 5, fixture(ret, "later"), ret)

    def test_visit_alone_does_not_unlock_a_story(self):
        for city in ("WHI", "RIF", "MAR", "MOR"):
            m = Daily()
            g = nv("CITY_" + city + "_")
            m.arrive(city, together=True)
            if city == "RIF":
                self.play(m, 1, fixture(g + "01", "market"), g + "01")
                m.advance(90)
            m.leave(city)
            m.advance(day=1)
            m.arrive(city, together=True)
            c = m.observe(2, fixture(g + "03", "revisit"))
            self.assertNotEqual(getattr(c, "line", None), g + "03")
            if city == "MOR":
                self.assertIsNone(c)
                continue
            if c is None:
                self.play(m, 3, fixture(g + "02", "landmark"), g + "02")
            else:
                self.assertEqual(c.line, g + "02")
                self.assertTrue(m.finish(c, fixture(g + "03", "revisit"), completed=True))
            m.advance(90)
            self.assertIsNone(m.observe(4, fixture(g + "03", "same_trip")))
            m.leave(city)
            m.advance(day=2)
            m.arrive(city, together=True)
            self.play(m, 5, fixture(g + "03", "next_trip"), g + "03")

    def test_realtime_cooldown_recheck_and_stay(self):
        m = Daily()
        self.play(m, 1, scene("a", "grindstone_finished"), nv("ACTION_SMITH_01"))
        m.advance(500, paused=True)
        m.advance(89, day=5)
        event = scene("b", "both_swimmers_ashore")
        self.assertIsNone(m.observe(2, event))
        m.advance(1)
        self.play(m, 2, event, nv("ACTION_SWIM_01"))
        m.advance(90)
        self.assertIsNone(m.observe(3, scene("b", "grindstone_finished")))
        self.assertIsNone(m.observe(2, scene("c", "grindstone_finished")))
        self.play(m, 4, scene("c", "grindstone_finished"), nv("ACTION_SMITH_01"))

    def test_rare_three_days_and_no_consecutive_repeat(self):
        m = Daily()
        self.play(m, 1, scene("one", "grindstone_finished"), nv("ACTION_SMITH_01"))
        m.advance(90, day=1)
        self.play(m, 2, scene("two", "both_swimmers_ashore"), nv("ACTION_SWIM_01"))
        m.advance(90, day=2)
        self.assertIsNone(m.observe(3, scene("three", "grindstone_finished")))
        m.advance(day=3)
        self.play(m, 4, scene("four", "grindstone_finished"), nv("ACTION_SMITH_01"))
        m.advance(90, day=10)
        self.assertIsNone(m.observe(5, scene("five", "grindstone_finished")))

    def test_blocks_and_fresh_proof(self):
        line = nv("WHO_FAR_O")
        for block in BLOCKS:
            self.assertIsNone(Daily().observe(1, fixture(line, extra=block)))
        for missing in ("near", "safe", "verified_scene", "present", "following", "witnessed_while_following"):
            self.assertIsNone(Daily().observe(1, fixture(line, without=missing)))
        m = Daily()
        self.assertIsNone(m.observe(1, fixture(line, extra="dialogue")))
        self.play(m, 1, fixture(line), line)
        m = Daily()
        self.assertIsNone(m.observe(1, fixture(line, extra="performance")))
        self.assertIsNone(m.observe(1, fixture(line, without="target_alive")))
        self.assertIsNone(m.observe(1, fixture(line)))
        self.assertIsNone(m.observe(2, fixture(line, extra="menu")))
        m.advance(90)
        self.assertIsNone(m.observe(2, fixture(line)))

    def test_legacy_dedup_and_explicit_talk(self):
        for n, key in enumerate(("SKY_SNOW", "SKY_NIGHT", "ROAD_GEAR", "INN_ROOM"), 1):
            old = f"NV_ENV_{n:03}"
            tag = "legacy:" + old
            m = Daily()
            new = nv(key + "_01")
            self.play(m, 1, fixture(new, extra=tag), new)
            m.advance(90)
            self.assertIsNone(m.observe(1, scene("again", tag)))
            self.play(m, 2, scene("next", tag), old)
        m = Daily()
        hello = scene("home", "player_initiated first_morning_talk legacy:NV_GREETING_003")
        self.play(m, 1, hello, nv("DAILY_HELLO_01"), manual=True)
        self.assertIsNone(m.observe(1, hello, manual=True))
        self.play(m, 2, hello, "NV_GREETING_003", manual=True)
        back = scene("home", "player_initiated waiting returned_after_wait no_command", without="following")
        self.play(m, 3, back, nv("DAILY_BACK_01"), manual=True)
        self.assertIsNone(m.observe(4, scene("home", "command player_initiated legacy:NV_GREETING_003"),
                                    manual=True))

    def test_unknown_facts_and_interrupted_saves(self):
        m = Daily()
        self.assertIsNone(m.observe(1, Scene("unknown")))
        self.assertIsNone(m.observe(2, scene("unknown", "weather_sunny serana_nearby")))
        line = nv("CHAT_PAGE_O")
        clip = m.observe(3, fixture(line))
        m = Daily.load(m.save())
        self.assertFalse(m.finish(clip, fixture(line), completed=True))
        self.assertFalse(m.options(fixture(line, reply=True)))
        state = json.loads(m.save())
        state["due"][nv("CHAT_PAGE_B2")] = {"day": 1, "at": 0}
        with self.assertRaises(ValueError):
            Daily.load(json.dumps(state))


if __name__ == "__main__":
    unittest.main(verbosity=2)
