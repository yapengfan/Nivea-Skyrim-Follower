"""Explicit evidence for D1. These labels are assertions by a test fixture.

An adapter must establish the full TriggerZH, not just detect a nearby object.
No location, weather, player action or relationship is detected by this module.
"""
from pathlib import Path
import csv
import hashlib

SOURCE = Path(__file__).resolve().parents[1] / "data" / "Nivea_Daily_01.tsv"
SOURCE_SHA256 = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
with SOURCE.open(encoding="utf-8-sig", newline="") as f:
    ROWS = list(csv.DictReader(f, delimiter="\t"))
LINES = {row["LineID"]: row for row in ROWS}
PREFIX = "NV_D1_"

# Distinct facts avoid turning a generic book, visit, rain or NPC proximity
# signal into proof of a specific incident. All listed facts are conjunctive.
RULES = {}


def register(key, proof):
    RULES[PREFIX + key] = frozenset(proof.split())


for key, proof in {
    "PAGE": ("book_closed_normal lodging", "book_closed_normal", "pie_eaten lodging"),
    "RAIN": ("entered_after_rain still_raining", "entered_after_rain", "morning left_lodging"),
    "BED": ("late awake safe_bedroom", "morning slept_indoors", "morning slept_indoors"),
    "FORK": ("fork_stop both_paths visible_bend untimed untracked",
             "wild_travel fork_left", "fork_or_sign"),
    "BREAD": ("lodging seated_meal bread_visible", "lodging bread_visible", "lodging bread_visible"),
    "QUIET": ("night quiet_home_or_fire seated_together", "dusk_or_night seated_together",
              "after_long_trip lodging seated_together"),
}.items():
    for node, terms in zip(("O", "A2", "B2"), proof, strict=True):
        register(f"CHAT_{key}_{node}", terms)

for key, proof in {
    "LYD": "whiterun lydia_conversation confirmed_housecarl",
    "SER": "dawnguard sunny_day serana_hood_raised hood_verified",
    "BAL": "dragonsreach reigning_balgruuf_seen left_hall no_crisis",
    "FAR": "dragonsreach farengar_conversation left_study",
    "IRI": "dragonsreach irileth_at_jarl no_story_scene",
    "NAZ": "nazeem_market_boast_heard left_market",
    "ARC": "arcadia_trade_complete both_left_shop",
    "AEL": "aela_archery_training_completed",
    "ULF": "windhelm ulfric_homeland_heard",
    "TUL": "solitude tullius_map_seen left_council no_war_scene",
    "BRY": "riften_market brynjolf_sales_pitch_complete",
    "JZA": "college jzargo_challenge_heard not_experiment",
    "URA": "urag_seen_library left_reading_room",
    "MIR": "mirabelle_tour_witnessed_in_full",
    "YSO": "whiterun ysolda_business_plan_heard",
    "ELI": "blue_palace reigning_elisif_interrupted left_palace no_ceremony",
    "MAI": "wilds maiq_conversation_complete no_encounter_conflict",
    "MJO": "mjoll_sword_returned",
    "MEE": "meeko_cabin_seen left_quietly",
    "PAR": "paarthurnax_peaceful_conversation descended_together",
}.items():
    register(f"WHO_{key}_O", proof)

CITIES = {
    "WHI": ("daylight dragonsreach_exit_overlook", "canal_downhill", "canal_downhill"),
    "SOL": ("riverbank visible_arch", "daylight bards_college", "clothing_store clerk_visible no_trade"),
    "WIN": ("snow outer_bridge", "daylight gray_quarter no_conflict", "entered_candlehearth_from_snow fire"),
    "RIF": ("daylight market vendors_present no_show", "lower_boardwalk", "lower_boardwalk"),
    "MAR": ("waterfall_audible entrance_scene_over", "stone_bed_visible", "silver_blood_inn no_trade"),
    "WNT": ("ruined_steps_visible", "college_bridge no_guard_dialogue", "night winterhold_inn"),
    "DAW": ("daylight harbor moored_ship", "mine mining_audible", "clear_night harbor stars_reflected"),
    "MOR": ("swamp_bridge", "swamp_fungus_picked", "swamp_or_bridge"),
    "FAL": ("pine_approach rain_just_ended", "cemetery no_ceremony", "daylight sawmill_running"),
}
for city, rules in CITIES.items():
    for n, facts in enumerate(rules, 1):
        register(f"CITY_{city}_{n:02}", f"at:{city} {facts}")

for key, proof in {
    "DAILY_HELLO": "first_morning_talk",
    "DAILY_ASK": "chat_selected",
    "DAILY_HERE": "approached outdoors idle",
    "DAILY_BACK": "returned_after_wait no_command",
    "DAILY_SLOW": "walked_together stopped caught_up",
    "DAILY_SHOP": "both_left_shop no_transaction",
    "DAILY_TEA": "entered_lodging_from_cold stopped",
    "DAILY_DAY": "evening inn chat_selected",
    "DAILY_BUSY": "owned_home prolonged_workbench",
    "DAILY_AGAIN": "chat_selected just_finished_chat",
    "DAILY_MISS": "first_talk_after_rehire days_apart",
    "DAILY_GOOD": "evening approaching_owned_home",
    "ACTION_BOOK": "book_closed_normal",
    "ACTION_LOAD": "new_overweight still_overweight trade_allowed spare_capacity",
    "ACTION_HERB": "blue_flower_picked inventory_gain",
    "ACTION_PICK": "legal_lock_opened no_alarm",
    "ACTION_SWIM": "both_swimmers_ashore",
    "ACTION_WALK": "wilds sustained_walk_after_running",
    "ACTION_SMITH": "grindstone_finished",
    "ACTION_BREW": "alchemy_finished potion_success not_poison",
    "ACTION_RUNE": "enchantment_named_complete",
    "ACTION_COIN": "beggar_paid walked_away",
    "ACTION_CHOP": "wood_chopped_repeatedly axe_put_away",
    "ACTION_SNEAK": "sustained_sneak_ended area_clear",
    "SKY_SNOW": "light_snow_started faces_visible stopped face_to_face",
    "SKY_POWDER": "daylight walked_light_snow snowy_road",
    "SKY_WHITE": "outdoors blizzard no_threat",
    "SKY_RAIN": "outdoors sustained_rain walking",
    "SKY_DRY": "outdoors soaked_now_clear",
    "SKY_MIST": "outdoors dense_fog open_space stopped",
    "SKY_AM": "morning wilds clear east_visible",
    "SKY_PM": "outdoors clear_dusk stopped mountains_visible",
    "SKY_NOON": "wilds clear near_noon resting",
    "SKY_NIGHT": "clear_night wilderness_travel alone_together",
    "SKY_DAWN": "continuous_night_to_dawn no_time_skip",
    "SKY_SUN": "daylight clear wilds rock_face snow_free",
    "INN_ROOM": "inn room_rented conversation_finished",
    "INN_BARD": "inn song_finished",
    "INN_SEAT": "inn seated empty_seat",
    "INN_FIRE": "indoors lit_fireplace idle",
    "INN_WINE": "inn evening entered wine_visible",
    "INN_PIE": "pie_eaten lodging",
    "INN_HOME": "entered_owned_home visited_together_before",
    "INN_LOW": "verified_low_door both_passed",
    "INN_SHELF": "owned_home stocked_shelf stopped",
    "INN_SOUP": "indoors soup_cooked cooking_finished",
    "INN_WAKE": "morning slept_indoors slept_six_hours",
    "INN_LATE": "owned_home past_midnight book_closed_normal",
    "ROAD_NORD": "nordic_tomb legible_name",
    "ROAD_GEAR": "dwarven_ruin spinning_gear",
    "ROAD_CAVE": "cave water_drips_audible",
    "ROAD_RIVER": "daylight stepped_on_bridge flowing_water",
    "ROAD_CAMP": "wilds friendly_campfire stopped",
    "ROAD_TOMB": "tomb_exit daylight outdoors bright",
    "ROAD_SPRING": "wilds verified_hot_spring visible_steam",
    "ROAD_SHRINE": "outdoors shrine_touched walked_away no_ritual",
    "ROAD_SIGN": "fork_stop sign outside_town",
}.items():
    register(key + "_01", proof)

OPENERS = {k for k, r in LINES.items() if r["Node"] == "开口"}
REPLIES = {k for k, r in LINES.items() if r["Mode"] == "玩家接话"}
FOLLOWUPS = {k for k, r in LINES.items() if r["Mode"] == "后续短评"}
if len(ROWS) != 174 or set(LINES) != RULES.keys() | REPLIES or len(OPENERS) != 26:
    raise ValueError("D1 source coverage changed. Review each rule before enabling new content.")
for line in REPLIES | FOLLOWUPS:
    previous = LINES[line]["RequiresHeard"]
    if previous not in LINES or LINES[previous]["GroupID"] != LINES[line]["GroupID"]:
        raise ValueError("Invalid dependency: " + line)
