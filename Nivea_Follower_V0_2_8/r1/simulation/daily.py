"""Offline D1 reference machine. A successful selection is NOT a completed line."""
from dataclasses import dataclass
import json
import math

from events import CITIES, FOLLOWUPS, LINES, OPENERS, PREFIX, REPLIES, RULES, SOURCE_SHA256

BLOCKS = frozenset("combat sneak alert pursuit dialogue forced_scene performance menu "
                   "reading too_far urgent quest_dialogue hostile danger".split())
BASE = frozenset("safe near present verified_scene".split())
TARGET = frozenset("private target_alive target_friendly target_current scene_over".split())
OLD_ENV = {f"NV_ENV_{i:03}" for i in range(1, 5)}
OLD_HELLO = {"NV_GREETING_003"}  # Only the existing recruited greeting is in scope.
BACK = PREFIX + "DAILY_BACK_01"
AUTO_GAP = 90
PLANS = {LINES[k]["RequiresHeard"]: k for k in FOLLOWUPS}
LATER_DAYS = {PREFIX + "CHAT_" + x for x in
              ("PAGE_A2", "RAIN_B2", "FORK_B2", "BREAD_A2", "BREAD_B2", "QUIET_A2")}
PRIORITY = {"后续短评": 0, "私下短评": 1, "随口搭话": 2, "地点短评": 3,
            "主动闲聊": 4, "路上短评": 5}


@dataclass(frozen=True)
class Scene:
    """Positive evidence at a specific moment, refreshed by the caller."""
    stay: str
    facts: frozenset[str] = frozenset()

    def proves(self, terms):
        return bool(self.stay) and terms <= self.facts and not BLOCKS.intersection(self.facts)


@dataclass(frozen=True)
class Clip:
    serial: int
    line: str


def who_ok(line, scene):
    if not line.startswith(PREFIX + "WHO_"):
        return True
    required = TARGET | {"target:" + line.split("_")[3]}
    if "_MEE_" not in line:
        required |= {"out_of_earshot"}
    if "_SER_" in line:
        required |= {"dawnguard", "hood_verified"}
    return scene.proves(required) and not scene.facts.intersection({"dead", "target_hostile", "wrong_target"})


class Daily:
    def __init__(self, *, friend_support=False):
        self.friend_support = friend_support
        self.state = dict(version=1, source=SOURCE_SHA256, seconds=0.0, day=0, event=0, serial=0,
                          heard={}, choices={}, due={}, pending=None, last_auto=None, last_open=None,
                          last_auto_time=None, last_stay=None, cities={}, city=None, retry=None)
        self.playing = None

    def save(self):
        # Never replay unfinished audio or a delayed observation after loading.
        return json.dumps(self.state | {"retry": None}, sort_keys=True)

    @classmethod
    def load(cls, data, *, friend_support=False):
        result = cls(friend_support=friend_support)
        s = json.loads(data)
        if s.keys() != result.state.keys() or s["version"] != 1 or s["source"] != SOURCE_SHA256:
            raise ValueError("Incompatible D1 state")
        for key, line in s["choices"].items():
            if line not in REPLIES or key != LINES[line]["GroupID"] or key + "_O" not in s["heard"]:
                raise ValueError("Invalid D1 branch")
        for line in s["due"]:
            if line not in FOLLOWUPS or not result._linked(s, line):
                raise ValueError("Invalid D1 callback")
        if s["pending"]:
            opener = s["pending"]["line"]
            if opener not in OPENERS or opener not in s["heard"] or LINES[opener]["GroupID"] in s["choices"]:
                raise ValueError("Invalid D1 topic")
        s["retry"] = None
        result.state = s
        return result

    def advance(self, seconds=0, *, day=None, paused=False, morning_over=False):
        """Only accepted gameplay deltas affect cooldowns. Day is the game calendar."""
        s = self.state
        if not math.isfinite(seconds) or seconds < 0:
            raise ValueError("Invalid gameplay delta")
        if day is not None:
            if not isinstance(day, int) or day < s["day"]:
                raise ValueError("Reload a snapshot to move the calendar backwards")
            s["day"] = day
        if not paused:
            s["seconds"] += seconds
        p = s["pending"]
        if p and ((p["private"] and p["day"] != s["day"]) or
                  (not p["private"] and s["seconds"] - p["at"] >= AUTO_GAP)):
            s["pending"] = None
        for line, due in list(s["due"].items()):
            days = s["day"] - due["day"]
            if ("_BED_" in line and (days > 1 or (days == 1 and morning_over))) or (
                    line.endswith("FORK_A2") and s["seconds"] - due["at"] >= 600):
                del s["due"][line]

    def dismiss(self):
        self.playing = None
        self.state.update(pending=None, retry=None)
        # Dismissal alone is not evidence of leaving a city.
        if self.state["city"]:
            self.state["cities"][self.state["city"]]["left"] = None
            self.state["city"] = None

    def arrive(self, city, *, together=False):
        s = self.state
        if city not in CITIES or not together or s["city"] is not None:
            return False
        old = s["cities"].get(city, {})
        previous = old.get("left")
        s["cities"][city] = dict(number=old.get("number", 0) + 1, left=None,
                                 revisit=previous is not None and s["day"] > previous)
        s["city"] = city
        return True

    def leave(self, city):
        if self.state["city"] != city:
            return False
        self.state["cities"][city]["left"] = self.state["day"]
        self.state["city"] = None
        return True

    def _here(self, line, scene):
        if not scene.proves(BASE) or scene.facts.intersection({"dismissed", "unknown"}):
            return False
        waiting = line == BACK
        if ("waiting" in scene.facts) != waiting or ("following" in scene.facts) == waiting:
            return False
        if line in LINES and LINES[line]["MinBond"] == "挚友":
            if not self.friend_support or "friend_confirmed" not in scene.facts:
                return False
        return who_ok(line, scene)

    @staticmethod
    def _linked(s, line):
        row = LINES[line]
        prev = row["RequiresHeard"]
        return s["choices"].get(row["GroupID"]) == prev and prev in s["heard"]

    def _eligible(self, line, scene, manual):
        s = self.state
        if not self._here(line, scene):
            return False
        if line in OLD_ENV | OLD_HELLO:
            # The legacy controller must explicitly nominate a still-valid candidate.
            return manual == (line in OLD_HELLO) and "legacy:" + line in scene.facts
        row = LINES[line]
        if (row["Repeat"] == "OPEN") != manual or not scene.proves(RULES[line]):
            return False
        previous = s["heard"].get(line)
        if previous and (row["Repeat"] == "ONCE" or
                         (row["Repeat"] == "RARE" and s["day"] - previous["day"] < 3)):
            return False
        if line in OPENERS and s["pending"]:
            return False
        if line in FOLLOWUPS:
            due = s["due"].get(line)
            if not due or not self._linked(s, line):
                return False
            days = s["day"] - due["day"]
            if line in LATER_DAYS and days < 1:
                return False
            if "_BED_" in line and days != 1:
                return False
            if line.endswith("FORK_A2") and s["seconds"] - due["at"] < 120:
                return False
        if row["Mode"] == "地点短评":
            city = row["GroupID"].split("_")[-1]
            if s["city"] != city:
                return False
            visit = s["cities"][city]
            if row["Node"] == "初到" and visit["number"] != 1:
                return False
            if row["Node"] == "再来":
                if not visit["revisit"]:
                    return False
                need = row["RequiresHeard"]
                if need:
                    prior = s["heard"].get(need, {}).get("visit")
                    if not isinstance(prior, int) or not 0 < prior < visit["number"]:
                        return False
        return True

    def _begin(self, line, scene, manual):
        s = self.state
        s["serial"] += 1
        clip = Clip(s["serial"], line)
        self.playing = (clip, scene.stay)
        if not manual:
            # Starting a line consumes a slot even if interrupted; hearing is separate.
            s.update(last_auto_time=s["seconds"], last_stay=scene.stay)
        return clip

    def _expire_topic(self, scene):
        p = self.state["pending"]
        if p and (("dismissed" in scene.facts) or (not p["private"] and p["stay"] != scene.stay)
                  or (p["private"] and scene.facts.intersection({"dead", "target_hostile", "wrong_target"}))):
            self.state["pending"] = None

    def observe(self, event, scene, *, manual=False):
        """One monotonic ID per witnessed event, including all competing legacy lines."""
        s = self.state
        self._expire_topic(scene)
        if not isinstance(event, int) or event <= 0 or event < s["event"]:
            return None
        held = s["retry"] if event == s["event"] else None
        if event == s["event"] and not held:
            return None
        s.update(event=event, retry=None)
        if held and (manual or held["stay"] != scene.stay or s["seconds"] - held["at"] >= 90
                     or held["day"] != s["day"]):
            return None
        if self.playing or "command" in scene.facts or (manual and "player_initiated" not in scene.facts):
            return None
        if not manual and ("witnessed_while_following" not in scene.facts or s["last_stay"] == scene.stay):
            return None
        # A transient block can retain one candidate. Recheck its original proof
        # on retry; never transfer the retry to another incident or lower fallback.
        probe = Scene(scene.stay, scene.facts - BLOCKS)
        candidates = [held["line"]] if held else [*RULES, *sorted(OLD_ENV | OLD_HELLO)]
        last = s["last_open" if manual else "last_auto"]
        choices = [k for k in candidates if k != last and self._eligible(k, probe, manual)]
        if not choices:
            return None
        def priority(line):
            if line not in LINES:
                return 7, False, 0
            row = LINES[line]
            return PRIORITY[row["Mode"]], row["Repeat"] != "ONCE", -len(RULES[line])
        line = min(choices, key=priority)
        cooling = s["last_auto_time"] is not None and s["seconds"] - s["last_auto_time"] < AUTO_GAP
        if BLOCKS.intersection(scene.facts) or (not manual and cooling):
            if not manual and not {"hostile", "danger"}.intersection(scene.facts):
                s["retry"] = held or dict(line=line, at=s["seconds"], day=s["day"], stay=scene.stay)
            return None
        return self._begin(line, scene, manual)

    def options(self, scene):
        self._expire_topic(scene)
        pending = self.state["pending"]
        if not pending or self.playing or "player_initiated" not in scene.facts or "command" in scene.facts:
            return ()
        opener = pending["line"]
        group = LINES[opener]["GroupID"]
        if "still_valid:" + group not in scene.facts or not self._here(opener, scene):
            return ()
        return tuple(key for key in (group + "_A", group + "_B") if key in REPLIES
                     and LINES[key]["RequiresHeard"] == opener and self._here(key, scene))

    def answer(self, option, scene):
        if option not in self.options(scene):
            return None
        group = LINES[option]["GroupID"]
        self.state["pending"] = None
        self.state["choices"][group] = option
        return self._begin(option, scene, True)

    def finish(self, clip, scene, *, completed):
        """Require a positive playback acknowledgment. Never advance on a stale callback."""
        if not self.playing or clip != self.playing[0]:
            return False
        _, stay = self.playing
        self.playing = None
        line, s = clip.line, self.state
        if completed is not True or scene.stay != stay or not self._here(line, scene):
            return False
        if line in REPLIES and "still_valid:" + LINES[line]["GroupID"] not in scene.facts:
            return False
        visit = s["cities"][s["city"]]["number"] if s["city"] else None
        if line in LINES and LINES[line]["Mode"] == "地点短评":
            if s["city"] != LINES[line]["GroupID"].split("_")[-1]:
                return False
        timing = dict(day=s["day"], at=s["seconds"])
        s["heard"][line] = dict(**timing, visit=visit)
        if line not in REPLIES:
            manual = line in OLD_HELLO or LINES.get(line, {}).get("Repeat") == "OPEN"
            s["last_open" if manual else "last_auto"] = line
        if line in OPENERS:
            s["pending"] = dict(**timing, line=line, stay=stay, private=LINES[line]["Mode"] == "私下短评")
        if line in PLANS:
            s["due"][PLANS[line]] = timing
        s["due"].pop(line, None)
        return True
