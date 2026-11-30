"""Build JD's pages and pictures.

Usage: python tools/make_jd_pages.py <path to WarshipX>        (needs Pillow)

Writes the pictures to jd-img/ (1600 px wide JPEGs) and the JD templates into
index.html between the JD:START and JD:END markers. To add work, add an entry to
PROJECTS and, for a new project, its route to assets/app.js.
"""
import hashlib
import html
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

SITE = Path(__file__).resolve().parent.parent
QA = "out/qa/screens/"
TP = "docs/world/trading_post/"
SH = "docs/ships/shallop/look/"
SL = "docs/ships/sloop/look/"
BR = "docs/ships/brigantine/look/"
WP = "art/weapons/"
S26 = QA + "site_1126/"
FE = QA + "fort_entrance/"
SI = QA + "starter_island/"
TV = "docs/world/starter_island/build/"
DS = "docs/environment/distillery/"
S2611 = QA + "site_2611/"
TVQ = QA + "tavern/"
PSI = QA + "polish_1128/site_island/"
PSS = QA + "polish_1128/site_sails/"
PSE = QA + "polish_1128/site_sea/"
PBS = "out/qa/ships/brigantine/sails/"
PVP = "out/qa/ships/victory/polish2/"
PVG = "docs/ships/victory/look/"
PSH = QA + "polish_1128/site_stillhouse/"
PSF = QA + "polish_1128/site_fort/"
PV3 = "out/qa/ships/victory/polish3/"
PP = QA + "polish_1128/"
PHB = "out/qa/scenery/harbour/"
PSK = "out/qa/scenery/shack/"
PIS = "out/qa/scenery/islets/"
PFB = "out/qa/scenery/fort_buildings/"
PFT = "out/qa/scenery/fort_timber/"
PCL = "out/qa/scenery/clutter/"
PCO = "out/qa/scenery/cloth/"
OH = "docs/environment/outer_harbour/"
S2711 = QA + "site_2711/"
TVR = "art/environment/starter_tavern/out/rework/"
DQ = QA + "distillery/"
GG = QA + "great_gate/"
OHQ = QA + "outer_harbour/"
FS = "docs/ships/flagship/look/"
FSU = QA + "flagship_ue/"
VSU = QA + "victory_ue/"


def weapon(folder, slug, name, text, *closeups):
    src = WP + folder + "/review/"
    pics = [(src + "hero.png", slug, name)]
    pics += [(src + f, f"{slug}-{i}", cap) for i, (f, cap) in enumerate(closeups, 1)]
    return {"name": name, "text": text, "pics": pics}


PROJECTS = [
    {
        "slug": "clan-house", "title": "Clan House", "tag": "Pirate fort", "note": "In-engine and model renders",
        "card": "The pirate fort for the clans: harbour, gun towers, hall and mountain, and an outer harbour for big ships.",
        "lead": "A palisaded pirate fort round its own harbour, with the clan hall, stone gun towers and a limestone peak behind it, and a walled outer harbour where big ships can lie.",
        "cover": "fort-air",
        "groups": [{"name": "The clan house", "sub": "In-engine", "pics": [
            (QA + "polish_1128/thick1129/oh_air.png", "fort-air", "The fort, its basin and the outer harbour's two moles"),
            (QA + "polish_1128/thick1129/oh_air_gate.png", "fort-air-gate", "The outer harbour and its gate towers from the air"),
            (QA + "polish_1128/thick1129/ft_wide_air_land.png", "fort-air-land", "From over the ruin: the hall, the basin and the two moles"),
            (QA + "polish_1128/thick1129/sh_wide_sea_120m_s.png", "fort-sea-south", "From the south, over the rubble mound"),
            (QA + "polish_1128/thick1129/sh_wide_sea_250m.png", "fort-sea-mouth", "The outer harbour's mouth from the open sea"),
            (QA + "polish_1128/thick1129/mt_sea_300m.png", "fort-sea-far", "The island among its islets"),
        ]}, {"name": "The distillery inside the clan house", "sub": "In-engine", "pics": [
            (PSF + "ft_wide_air_land.png", "still-air", "From over the land: the hall, the brick still-house beside it, the basin and the moles"),
            (PSF + "mt_yard_eye.png", "still-quay", "The hall and the still-house from the quay"),
            (PP + "site_stillhouse/dr_o_yard_10m.png", "still-yard", "The distillery in the yard, inside the palisade"),
            (PSF + "ft_palisade_s_8m.png", "still-palisade", "The distillery's roof over the weathered palisade"),
            (PSF + "ft_log_tips_s_2m.png", "still-tips", "Over the palisade's points"),
        ]}, {"name": "The palisade", "sub": "In-engine", "pics": [
            (PSF + "ft_wide_beach_gate.png", "palisade-beach", "The palisade from the beach"),
            (PSF + "ft_wide_beach_wall_w.png", "palisade-west", "The west wall under the peak"),
            (PSF + "ft_corner_slit_out_1m.png", "palisade-corner", "A corner of the wall"),
            (PSF + "ft_palisade_1m5.png", "palisade-close", "Axe-cut logs and their lashings, close up"),
            (PSF + "ft_palisade_in_1m5.png", "palisade-inside", "Inside: the rails lashed on log by log"),
            (PSF + "ft_log_foot_s_1m.png", "palisade-foot", "The logs' feet in the grass"),
        ]}, {"name": "The hall and the yard", "sub": "In-engine", "pics": [
            (PSF + "ft_wide_yard_hall.png", "hall-yard-new", "The hall and its verandahs from the yard"),
            (PSF + "ft_hall_yard_20m.png", "hall-thatch", "The hall under its old reed thatch"),
            (PSF + "ft_yard_from_gate.png", "yard-gate", "The yard from the gate: the path, the basin and the still-house"),
            (PSF + "ft_watchtower_10m.png", "watchtower", "A watchtower over the wall"),
        ]}, {"name": "The quay and the pier", "sub": "In-engine", "pics": [
            (PSF + "ft_quay_deck_n.png", "quay-deck", "Along the quay to a gate tower"),
            (PSF + "ft_pier_deck.png", "pier-deck", "Down the pier, towards the gate"),
            (PSF + "ft_pier_head_2m.png", "pier-head", "The pier's head"),
            (PSF + "ft_pier_boat_3m.png", "pier-piles", "The pier's piles from a boat, barnacled at the waterline"),
            (PSF + "ft_quay_face_2m.png", "quay-face", "The quay's face and its waterline"),
        ]}, {"name": "The outer harbour", "sub": "In-engine", "pics": [
            (PSF + "oh_air_gate.png", "harbour-air", "The outer harbour from over its mouth"),
            (QA + "polish_1128/r10/oh_armour_n.png", "harbour-armour", "The rubble mound along a mole"),
            (QA + "polish_1128/r10/oh_armour_boat_10m.png", "harbour-armour-boat", "Quarried armour stone from a boat"),
            (QA + "polish_1128/r10/oh_walk_eye.png", "harbour-mole-walk", "Walking out along the mole"),
            (QA + "polish_1128/r10/oh_bollard_iron_1m5.png", "harbour-bollard", "An old gun barrel set as a bollard"),
            (GG + "pie2_shut_air.png", "harbour-gate", "The great gate shut"),
            (GG + "pie2_open_air.png", "harbour-gate-open", "The great gate's two leaves swung open"),
            (GG + "pie2_shut_boat_sea_30m.png", "harbour-gate-sea", "The shut gate from the sea"),
        ]}, {"name": "The beach and the mountain", "sub": "In-engine", "pics": [
            (PSF + "mt_back_e.png", "mountain", "The peak, from the sea"),
            (PSF + "mt_sunlit_se.png", "mountain-beach-v2", "Palms under the peak"),
            (PSF + "sh_north_beach_eye.png", "beach-north", "Clear shallows on the north beach"),
            (PSF + "mt_foot_eye.png", "mountain-foot", "Cliff and jungle up close"),
            (PSF + "mt_meadow_eye.png", "meadow", "The meadow under the peak"),
        ]}, {"name": "The old ruin", "sub": "In-engine", "pics": [
            (PSF + "mt_gate_eye.png", "ruin", "The old ruin at the mountain's foot"),
            (PSF + "cr_wide_meadow.png", "ruin-tower", "Its round tower and broken arches"),
            (PSF + "cr_gate_eye.png", "ruin-gate", "The ruin's gate and steps"),
        ]}, {"name": "Working clutter", "sub": "Model renders: gear for the yard, the moles and the docks", "pics": [
            (PCL + "cargo_5m.jpg", "clutter-cargo", "Cargo under a tarpaulin, with its tally board"),
            (PCL + "careen_5m.jpg", "clutter-careen", "A careening corner: tar pot, fire and trestles"),
            (PCL + "cooper_5m.jpg", "clutter-cooper", "The cooper's corner"),
            (PCL + "laundry_5m.jpg", "clutter-laundry", "A laundry line"),
            (PCO + "sacks_wide_4m.jpg", "clutter-sacks", "Sacks of sugar"),
            (PCO + "awning_4m.jpg", "clutter-awning", "A sagging awning, lashed at every corner"),
        ]}],
    },
    {
        "slug": "distillery", "title": "The Distillery", "tag": "Rum still-house", "note": "In-engine and model renders",
        "card": "A rum still-house for the clan house: copper pot stills on brick furnaces, casks and a lab bench.",
        "lead": "A timber and brick still-house for the clan house: two copper pot stills on brick furnaces, columns and worm tubs, casks on their stillages and a lab bench with its glass.",
        "cover": "still-house",
        "groups": [{"name": "The still-house", "sub": "In-engine", "pics": [
            (PSH + "dr_01_wide_door.png", "still-house", "From the door: the stills, the gallery and the casks"),
            (PSH + "dr_01b_wide_picture.png", "still-close", "Pot stills and their columns"),
            (PSH + "dr_05_gallery_down.png", "gallery", "Down from the gallery"),
            (PSH + "dl_e9_back_east.png", "back-east", "The back of the room: a column, the pipes and the stores"),
            (PSH + "dr_o_yard_10m.png", "from-yard", "The still-house from the clan house's yard"),
            (QA + "polish_1128/still_back_r7/sb_corner_ne.png", "still-back-corner", "Its brick back corner, weathered"),
            (QA + "polish_1128/still_back_r7/sb_north_8m.png", "still-north", "The north wall"),
        ]}, {"name": "Copper", "sub": "Model renders", "pics": [
            (DS + "copper/cu_verdigris_0m8.jpg", "rivets", "Riveted copper on the brick furnace"),
            (DS + "dense/dn_stillC_1m5.jpg", "third-still", "The third still between its furnaces"),
            (DS + "dense/dn_chargers_1m5.jpg", "chargers", "Copper chargers on the gallery"),
            (DS + "dense/dn_tubC_1m.jpg", "worm", "The worm coiled in its tub"),
        ]}, {"name": "Barrels", "sub": "Model renders", "pics": [
            (DS + "casks/casks_wall_2m.jpg", "cask-wall", "Casks stowed two high"),
            (DS + "casks/casks_tap_1m.jpg", "tap", "A tapped cask"),
            (DS + "casks/casks_kegs_stair_1m5.jpg", "kegs", "Kegs under the stair"),
            (DS + "casks/casks_cooper_1m5.jpg", "cooper", "The cooper's corner"),
            (DS + "casks/casks_vat_gallery_1m5.jpg", "vat", "A fermenting vat on the gallery"),
            (DS + "real/dn_east_1m5.jpg", "receiver", "Casks and the spirit receiver"),
        ]}, {"name": "The lab", "sub": "Model renders", "pics": [
            (DS + "lab/lab_bench_1m.jpg", "bench", "The master's bench"),
            (DS + "lab/lab_glass_0m6.jpg", "glass", "Flask and phials"),
            (DS + "lab/lab_retort_0m8.jpg", "retort", "The retort"),
            (DS + "lab/lab_book_0m8.jpg", "book", "The book of drawings"),
            (DS + "lab/lab_shelf_1m.jpg", "shelf", "Shelves of bottles"),
            (DS + "lab/lab_proving_1m.jpg", "proving", "The proving bench"),
        ]}],
    },
    {
        "slug": "saint-seller", "title": "Saint Seller", "tag": "Trading island", "note": "In-engine",
        "card": "The island where loot gets sold: a rock spire over the jungle, a reef lagoon, a stone store full of gold and a working dock.",
        "lead": "The loot-trading island, rebuilt: a sheer rock spire over thick jungle and palms, a turquoise lagoon inside its reef, a stone store with a treasure hall, and a pirate dock with cannons.",
        "cover": "dock-view",
        "groups": [{"name": "The island", "sub": "Spire, jungle, lagoon and reef", "pics": [
            (QA + "saint_seller_reef/dk1_ss_dock_ref.png", "dock-view", "The spire over the island, from the dock"),
            (QA + "saint_seller/p9_spin_pierhead_000.png", "spire-pier", "Spire and ridge from the pier head"),
            (QA + "saint_seller/sga_high_80m_reef_ring.png", "lagoon-above", "Lagoon, reef and islets from the ridge"),
            (QA + "saint_seller/p9_spin_pierhead_315.png", "store-beach", "The store and its beach"),
            (QA + "saint_seller/p9_spin_pierhead_270.png", "pier-back", "Looking back along the pier"),
            (QA + "saint_seller/p6_p6_islet_beach_3m.png", "islet", "A palm islet's beach"),
        ]}, {"name": "The reef", "sub": "Rock and reef under clear water", "pics": [
            (QA + "saint_seller/sga_rf_pier_side_s.png", "reef-pier", "Reef beside the pier"),
            (QA + "saint_seller/sga_rf_pier_side_n.png", "reef-wading", "Reef in the shallows by the beach"),
            (QA + "saint_seller/sga_rf_reef_30m.png", "reef-above", "The reef edge from above"),
            (QA + "saint_seller_reef/dk1_dk_south_corner.png", "quay-rocks", "Boulders at the quay"),
            (QA + "saint_seller_reef/dk1_dk_quay_north_down.png", "quay-wall", "Rock against the quay wall"),
        ]}, {"name": "The store", "sub": "Stone hall, gold and loot", "pics": [
            (QA + "tp_v6/shell_01_front_40m.png", "store-front", "The store from the pier"),
            (QA + "tp_v6/shell_02_front_10m.png", "store-arcade", "The arcade and towers"),
            (QA + "tp_v6/b3_01_from_door.png", "hall", "The treasure hall"),
            (QA + "tradingpost_l2_05_hall_wide.png", "hall-wide", "Inside the hall"),
            (QA + "tp_v6/end_3_north_3m.png", "hall-north", "Strongboxes at the hall's north end"),
            (QA + "tp_v6/end_5_south_3m.png", "hall-south", "Chests and charts at the south end"),
            (QA + "tp_v6/l7a_la_5_arms_from_table.png", "arms-stand", "The arms board by the table"),
            (QA + "tp_v6/l7_st_N_2_1m5.png", "end-stand", "Weapons on the stand at the hall's end"),
            (QA + "tradingpost_l2_table_backwall.png", "table", "The selling table"),
            (QA + "tp_v6/b3_10_table_loop_behind.png", "hoard", "A hoard of gold"),
            (QA + "tp_v6/v6_17_chest_0p8m.png", "chest", "A chest heaped over the rim"),
            (QA + "tp_v6/b2_19_table_1m.png", "table-loot", "Gems, coins and a medallion"),
            (QA + "tp_v6/b3_02_rack_n_1m.png", "weapon-rack", "Weapons on the wall"),
            (QA + "tp_v6/b2_c1_bottle_0p4m.png", "bottles", "Bottles on the rack"),
            (QA + "tp_v6/l7a_la_6_end_2m.png", "lantern-wall", "A horn lantern on the stone wall"),
        ]}, {"name": "The dock", "sub": "Cannons, cargo and a skiff", "pics": [
            (QA + "tp_v6/dock2_02_head_back_to_store.png", "dock-pier", "The pier and the store"),
            (QA + "tp_v6/dock2_04_steps_skiff_3m.png", "boat-steps", "Boat steps and the skiff"),
            (QA + "tp_v6/dock2_15_skiff_3m.png", "skiff", "The moored skiff"),
            (QA + "tp_v6/dock2_06_gun_tools_2m.png", "pier-gun", "A 4-pounder on the pier head"),
            (QA + "tp_v6/dock_06_gun_terrace_s_2m.png", "terrace-gun", "A 12-pounder on the terrace"),
            (QA + "tp_v6/dock2_07_net_pots_2m.png", "nets", "Nets and lobster pots"),
            (QA + "tp_v6/l7a_la_1_post_2m.png", "pier-lantern", "A lit lantern on the pier"),
            (QA + "tp_v6/l7a_la_3_awning_2m.png", "awning-day", "The trader's awning and its lantern"),
            (QA + "tp_v6/dock2_13_lowsun_pier.png", "pier-dusk", "Lanterns along the pier at low sun"),
            (QA + "tp_v6/dock2_14_lowsun_awning.png", "awning-dusk", "The trader's awning at low sun"),
        ]}, {"name": "The huts", "sub": "Stilt huts under the palms, with stairs up to their doors", "pics": [
            (QA + "tp_v6/hutb_01_3_front.png", "hut-beach", "A hut on the beach"),
            (QA + "tp_v6/hutb_02_3_front.png", "hut-palms", "A hut under the palms"),
            (QA + "tp_v6/hutb_03_3_front.png", "hut-yard", "Huts, racks and a rock"),
            (QA + "tp_v6/hutb_02_2_stair_foot.png", "hut-stair", "Timber stair to the door"),
            (QA + "tp_v6/l7_h2_2_landing.png", "hut-lit", "A hut by lantern light, from its door"),
            (QA + "tp_v6/l7_h2_5_out.png", "hut-rack", "Pots on the rack, the lagoon outside"),
            (QA + "tp_v6/l7a_h1_3_left.png", "hut-room", "The big hut's room"),
            (QA + "tp_v6/hutb_01_1_inside_out.png", "hut-inside", "The lagoon from inside a hut"),
        ]}],
    },
    {
        "slug": "pirate-shack", "title": "Pirate Shack", "tag": "Pirate island", "note": "In-engine",
        "card": "A lonely pirate island: a patched-up shack and a lookout you can climb, under a limestone crag, with a hidden beach.",
        "lead": "A small pirate island: a tilted slab of limestone with jungle and palms on its back, a crag over the yard, a sheltered beach between two rock horns, and a poor man's shack with a lookout and a fire.",
        "cover": "front",
        "groups": [{"name": "New work on the shack", "sub": "Model renders", "pics": [
            (PSK + "shack_close_canvas_north_1m5.jpg", "patch-sailcloth", "Old sailcloth tacked over a gap"),
            (PSK + "shack_close_boards_back_2m.jpg", "patch-sacking", "Sacking under a batten on the back wall"),
        ]}, {"name": "The house", "sub": "The shack, its yard and its lookout", "pics": [
            (QA + "shack_outpost/sh4_02_front_5m.png", "front", "The shack, its lantern lit inside"),
            (QA + "shack_outpost/sh3_10_yard.png", "yard", "The yard under the crag"),
            (QA + "shack_island/k3_yard_from_sea.png", "lookout-yard", "Lookout and shack on their green slope"),
            (QA + "shack_outpost/sh2_04_south_leanto.png", "lean-to", "The torn lean-to"),
            (QA + "shack_outpost/sh2_06_roof.png", "roof", "The patched cloth roof"),
            (QA + "shack_outpost/sh2_15_tripod_1m5.png", "fire-basket", "Fire basket and barrels"),
            (QA + "shack_outpost/sh2_11_fire.png", "cooking-fire", "The cooking fire"),
            (QA + "shack_outpost/sh4_03_door_2m.png", "door", "Lantern light through the door"),
        ]}, {"name": "The lookout", "sub": "You can climb it", "pics": [
            (QA + "shack_outpost/ladder_down.png", "ladder", "On the ladder"),
            (QA + "shack_outpost/ladder_out_a.png", "ladder-top", "Over the top onto the deck"),
            (QA + "shack_outpost/sh3_21_ladder_head.png", "lookout", "The lookout's deck"),
        ]}, {"name": "Inside", "pics": [
            (QA + "shack_outpost/sh4_07_inside.png", "inside", "Table, chart and chest by lantern light"),
            (QA + "shack_outpost/sh2_08_inside_cot.png", "cot", "The cot"),
            (QA + "shack_outpost/sh2_09_inside_out.png", "door-view", "The sea through the door"),
        ]}, {"name": "The island", "sub": "Rock, jungle, beaches and reef", "pics": [
            (QA + "shack_outpost/sh2_17_wide_gut.png", "hidden-beach", "The hidden beach and the crag"),
            (QA + "shack_outpost/sh4_16_boat.png", "boat", "A tarred rowboat hauled up on the sand"),
            (QA + "shack_island/k3_aerial_se.png", "aerial", "The whole island from the air"),
            (QA + "shack_island/k3_yard_from_beach.png", "beach-path", "The path up from the beach"),
            (QA + "shack_island/k3_path_lee_mid.png", "lee-path", "The path through the green"),
            (QA + "shack_rocks/f2_sr_approach.png", "from-sea", "From the sea"),
            (QA + "shack_rocks/f2_sr_yard_up.png", "crag", "The crag behind the yard"),
            (QA + "shack_island/k2_lee_beach.png", "palm-beach", "The palm beach on the lee side"),
            (QA + "shack_island/k2_north_cove_sea.png", "north-cove", "The north cove"),
            (QA + "shack_rocks/k1_sr_reef.png", "reef", "The reef flat"),
        ]}],
    },
    {
        "slug": "starter-island", "title": "Starter Island", "tag": "Where new players arrive", "note": "In-engine and model renders",
        "card": "The island where new players arrive: limestone peaks over a sheltered bay, a white beach and pier, jungle, and an old stone tavern with a galleon's stern over its door.",
        "lead": "The island where every new player arrives: limestone peaks over the jungle, a sheltered bay with a white beach and a timber pier, and an old stone tavern with a galleon's stern built over its door: a bar, a roulette table and a dancers' hall inside.",
        "cover": "bay",
        "groups": [{"name": "The island", "sub": "In-engine", "pics": [
            (PSI + "pl_boat_in_bay.png", "bay", "Coming into the bay"),
            (PSI + "si_aerial.png", "aerial", "The island from the air"),
            (QA + "polish_1128/starter_water/sw_wide_bay.png", "bay-above", "The bay, the pier and the tavern from above"),
            (QA + "polish_1128/starter_water/sw_pier_head_to_tavern.png", "pier", "The pier and the tavern"),
            (QA + "polish_1128/hub_boards/bd_A3_back_3m.png", "hoarding", "A painted hoarding by the pier"),
            (QA + "polish_1128/arm9/arm_from_pier_deck.png", "pier-arm", "The pier's new arm, where the first boat lies"),
            (QA + "polish_1128/arm9/arm_air_40m.png", "pier-arm-air", "The pier and its arm from the air"),
            (QA + "polish_1128/arm9/arm_from_beach.png", "pier-arm-beach", "The pier from the beach"),
            (PSI + "pier_from_water.png", "pier-water", "The pier from the water, the peaks behind"),
            (PSI + "si_beach.png", "beach", "The head of the beach under the peaks"),
            (PSI + "wide_landing.png", "landing", "Up from the landing"),
            (PSI + "pl_horn_from_pier.png", "peaks-pier", "The peaks over the jungle, from the pier"),
            (PSI + "pl_pier_side_water.png", "shallows", "Clear shallows beside the pier"),
            (PSI + "pl_boat_off_pier.png", "off-pier", "Off the pier head"),
            (PSI + "pl_pier_head_props.png", "pier-props", "The pier head: casks, fish pots and coiled lines"),
            (PSI + "pl_post_line_1m.png", "mooring-post", "A worn mooring post and its line"),
            (PSI + "pl_bench_2m.png", "gutting-bench", "The gutting bench at the foot of the path"),
            (PSI + "si_head1_boat.png", "head-rock", "A limestone head, its foot under clear water"),
            (PSI + "si_cove_boat.png", "cove-boat", "A cove from a boat"),
            (PSI + "si_weather.png", "weather-side", "The island from the weather side"),
        ]}, {"name": "The tavern", "sub": "In-engine", "pics": [
            (PSI + "front_12m.png", "stern", "A galleon's stern over the door"),
            (PSI + "pl_under_stern.png", "stern-gilt", "Under the stern: the gilt, the sign and the laurel ports"),
            (PSI + "stern_windows_3m.png", "stern-lights", "The stern lights and the sign"),
            (PSI + "stern_taffrail_2m.png", "carving", "The carved sun on the taffrail, a triton either side"),
            (PSI + "triton_head_stbd_1m.png", "triton", "A bearded triton reaching for the sun"),
            (PSI + "wide_quarter_20m.png", "tavern", "The stone hall, its tiled roof and the stern"),
            (PSI + "pl_path_foot.png", "approach", "The path up to the door"),
        ]}, {"name": "The dancers' hall", "sub": "A new wing on the tavern, in-engine", "pics": [
            (QA + "tavern/wing1_wide_quarter_20m.png", "wing", "The Gilded Sun with its new wing"),
            (QA + "tavern/wing1_wing_front_15m.png", "wing-front", "The wing beside the galleon's stern"),
            (QA + "tavern/wing1_wing_inside_from_arch.png", "dancers-hall", "The dancers' hall: the stage, the pole and the red curtain"),
            (QA + "tavern/wing1_wing_footlights_1m.png", "stage", "The stage and its candle footlights"),
            (QA + "tavern/wing1_wing_pole_foot_1m.png", "stage-sun", "A brass sun inlaid round the pole's foot"),
            (QA + "tavern/wing1_wing_counter_2m.png", "wing-counter", "The drinks counter"),
        ]}, {"name": "The roulette table", "sub": "In-engine", "pics": [
            (QA + "tavern/wing3_roul_wide.png", "roulette", "The roulette table before the apse"),
            (QA + "tavern/wing1_roul_wheel_1m.png", "roulette-wheel", "The gilt wheel"),
            (QA + "tavern/wing1_roul_cloth_1m.png", "roulette-cloth", "The painted cloth"),
        ]}, {"name": "Inside the tavern", "sub": "In-engine", "pics": [
            (PSI + "in_spawn_view.png", "hall", "The bar and the tun arch"),
            (PSI + "pl_bar_stool.png", "bar", "The carved bar"),
            (TVQ + "e10_in_backbar_2m.png", "slate", "The tuns, a ship's wheel and the chalk slate"),
            (TVQ + "e10_in_tuns_2m.png", "tuns", "The tuns behind the bar"),
            (TVQ + "e10k_in_ledge_gold_2m.png", "ledge-gold", "Gold on the ledge above the bar"),
            (TVQ + "t6_in_chandelier_2m.png", "chandelier", "The chandelier over the bar"),
            (TVQ + "t6_in_rose_down_1m5.png", "rose", "The brass compass rose in the floor"),
            (PSI + "in_back_to_door.png", "door", "The door and the bay, from the hall"),
            (PSI + "pl_tables.png", "tables", "The gaming tables"),
            (PSI + "in_card_1m5.png", "cards", "Cards, coin and a cup on worn crimson baize"),
            (PSI + "in_gallery_down.png", "gallery", "Down into the hall from the gallery"),
            (TVQ + "t6_in_vault_gold_1m5.png", "vault", "Gold behind bars in the vaulted back room"),
            (PSI + "pl_cabin_table.png", "cabin-wide", "The stern cabin"),
        ]}, {"name": "Tavern details", "sub": "Model renders", "pics": [
            (S2711 + "tavern_lantern_close.png", "lantern", "Leaded panes and the candle"),
            (S2711 + "tavern_lanterns_dusk.png", "lanterns-dusk", "The great lanterns at dusk"),
            (TVR + "barsection/kegs_1m.jpg", "kegs", "Kegs of arrack, rum and brandy under the counter"),
            (S2711 + "tavern_bottles.png", "bottles", "Bottles on the shelves behind the bar"),
            (TV + "inside_cards_biribi_2m.jpg", "cards", "Card tables"),
            (TV + "wood_stair_3m.jpg", "stair", "The stair to the cabin"),
            (TV + "p2_shell_jamb_1m.jpg", "jamb", "Worn stone at the door"),
        ]}],
    },
    {
        "slug": "islets", "title": "The Islets", "tag": "Palm islets and reefs", "note": "In-engine",
        "card": "Ten palm islets and sand cays on turquoise reefs round the clan house and the pirate shack, with deep water between them.",
        "lead": "Low, flat islets thick with palms and ringed by white sand, on turquoise reef shallows, with a deep blue channel to sail between them. Seven lie round the clan house and three by the pirate shack.",
        "cover": "clan-above",
        "groups": [{"name": "New palms and a new islet shape", "sub": "Model renders", "pics": [
            (PIS + "islet_mockup_boat_30m_profile.jpg", "islet-profile", "An islet as the trade wind shapes it: low to windward, tall in the lee"),
            (PIS + "palms_lineup_30m.jpg", "palm-kinds", "Young, leaning, old, storm-broken and dead palms"),
        ]}, {"name": "Round the clan house", "pics": [
            (QA + "islets/site_clan_1.png", "clan-above", "The channel between the reefs, the clan house behind"),
            (QA + "islets/site_clan_2.png", "motu-above", "A palm islet on its reef"),
            (QA + "islets/i2_clan_north_mouth_boat.png", "north-sound", "The north sound and the peak"),
            (QA + "islets/i2_clan_gate_mouth_boat.png", "channel-mouth", "Sailing into the channel"),
            (QA + "islets/i2_clan_beach_S_along.png", "south-beach", "A beach under the palms"),
            (QA + "islets/i2_clan_shore_S.png", "south-shore", "Palm shade on the sand"),
            (QA + "islets/i2_clan_reef_edge.png", "reef-edge", "Over the reef flat"),
            (QA + "islets/i2_clan_cay_E_boat.png", "sand-cay", "A bare sand cay"),
            (QA + "islets/i2_clan_shore_N.png", "north-shore", "The next islet across the water"),
        ]}, {"name": "By the pirate shack", "pics": [
            (QA + "islets/site_shack_1.png", "shack-above", "The lee channel and the shack's island"),
            (QA + "islets/site_shack_2.png", "shack-motu", "Islet and sand cay from the air"),
            (QA + "islets/i1_shack_reef_edge.png", "shack-reef", "Reef and palms"),
            (QA + "islets/i1_shack_lee_mouth_boat.png", "lee-mouth", "Into the lee channel"),
            (QA + "islets/i1_shack_from_lee_beach.png", "from-beach", "Two islets from the lee beach"),
            (QA + "islets/i1_shack_beach_SW_along.png", "palm-shade", "Leaning palms on the sand"),
            (QA + "islets/i1_shack_beach_NW.png", "through-palms", "The shack's island through the palms"),
        ]}, {"name": "The reefs", "sub": "Rock heads and shelves on the flats and down the walls", "pics": [
            (QA + "islets/site_clan_reef.png", "reef-wall", "Boulders down the reef wall"),
            (QA + "islets/site_shack_reef.png", "reef-rim", "Rock on the rim of the flat"),
            (QA + "islet_reef/r4_clan_ir_wall_boat.png", "reef-from-boat", "The reef from a boat"),
            (QA + "islet_reef/r5_clan_ir_wall_30m.png", "reef-from-above", "The reef's edge from above"),
            (QA + "islet_reef/r4_clan_ir_c_flat_1.png", "reef-head", "A reef head under the surface"),
            (QA + "islet_reef/r4_shack_ir_c_beach_1.png", "beach-rocks", "Rocks at the water's edge"),
        ]}],
    },
    {
        "slug": "sea", "title": "The Sea", "tag": "Waves and water", "note": "In-engine",
        "card": "A regular sea: long waves from one end, deep blue outside, turquoise over the reefs and calm water only inside the clan house harbour.",
        "lead": "A regular sea: long waves coming from one end, deep blue outside and turquoise over the reefs, a lagoon that moves, and calm water only inside the clan house harbour.",
        "cover": "bed-air",
        "groups": [{"name": "The sea bed", "sub": "In-engine: colour by depth, rippled sand, reef flats and rock under clear water", "pics": [
            (PSE + "sb_st_air.png", "bed-air", "An island from the air: turquoise shallows, the deep lane into the bay"),
            (PSE + "sb_st_boat.png", "bed-bay", "Coming into the bay over the blue of its deep basin"),
            (PSE + "sb_st_head1.png", "bed-rock", "A rock's foot under clear water"),
            (PSE + "sb_st_under.png", "bed-under", "Under water in the bay: rippled sand and the light of the waves"),
            (PSE + "sb_ss_reef_30m.png", "bed-reef", "A reef flat: sand, dark beds and encrusted stones"),
            (PSE + "sb_sh_air.png", "bed-islets", "Islets from the air: reef flats and deep channels"),
            (PSE + "sb_sh_motu.png", "bed-beach", "Clear water running up a beach"),
            (PSE + "sb_st_weather.png", "bed-weather", "Deep blue on the weather side"),
            (PSE + "sb_open.png", "bed-open", "The open sea"),
        ]}, {"name": "At the islands", "pics": [
            (PSE + "sb_ss_lagoon.png", "lagoon", "The lagoon from Saint Seller's pier"),
        ]}],
    },
    {
        "slug": "flagship", "title": "The Flagship", "tag": "62 m, iron-plated first-rate", "note": "In-engine",
        "card": "The biggest ship in the game: a three-decked first-rate plated in riveted iron, with a ram, spiked sides, chain and dark sails. Now in the game, inside and out.",
        "lead": "A first-rate of about 1800, a tenth bigger each way than the great three-deckers of her day: 62 m on the gundeck, 17 m in the beam, four tiers of gun ports and three masts under dark canvas. Her bow, sides and stern are plated in riveted iron over the oak, with a saw-toothed ram at the waterline, spikes and chain along her sides, plated port lids, armoured tops and a shuttered stern. Below, three lantern-lit gundecks, the galley, the great cabins, the orlop and the hold.",
        "cover": "hero",
        "groups": [{"name": "At sea", "sub": "In-engine", "pics": [
            (FSU + "hero.png", "hero", "From off the starboard bow"),
            (FSU + "side.png", "beam", "Her whole side"),
            (FSU + "sail.png", "under-sail", "Under sail"),
            (FSU + "bowlow.png", "bow", "Under her bow, from the water"),
            (FSU + "stern.png", "stern", "The plated, shuttered stern"),
            (FSU + "sail_backlit.png", "backlit", "Against the sun, the light coming through her canvas"),
        ]}, {"name": "The iron", "sub": "In-engine", "pics": [
            (FSU + "ram.png", "ram", "The saw-toothed ram at her stem"),
            (FSU + "side2m.png", "plating", "Riveted plate and a gun port, two metres off her side"),
        ]}, {"name": "On deck", "sub": "In-engine", "pics": [
            (FSU + "poop.png", "wheel", "The double wheel under the poop"),
            (FSU + "deck.png", "deck", "Forward from the quarterdeck"),
        ]}, {"name": "Below decks", "sub": "In-engine, lit by her own lanterns", "pics": [
            (FSU + "in_galley.png", "galley", "The galley: iron stove, coppers and a brick hearth"),
            (FSU + "in_lantern.png", "lanterns", "Forged lanterns on the lower gundeck"),
            (FSU + "in_middle.png", "middle-gundeck", "The middle gundeck, by the capstan"),
            (FSU + "in_lower.png", "lower-gundeck", "The lower gundeck"),
            (FSU + "in_day.png", "day-cabin", "The admiral's day cabin"),
            (FSU + "in_captain.png", "captains-cabin", "The captain's cabin under the poop"),
            (FSU + "in_wardroom.png", "wardroom", "The wardroom and the officers' cabins"),
            (FSU + "in_orlop.png", "orlop", "The orlop by lantern light"),
            (FSU + "in_hold.png", "hold", "Down in the hold"),
        ]}],
    },
    {
        "slug": "victory", "title": "The Victory", "tag": "57 m, 104 guns", "note": "Model renders and in-engine",
        "card": "A 100-gun first-rate of about 1805: black and yellow sides, three gundecks of guns, flax sails. In the game.",
        "lead": "A three-decked ship of the line as they were about 1805: 57 m on the gundeck, 16 m in the beam, 104 guns from 32-pounders on the lower gundeck to carronades on the forecastle. Black sides with three bands of yellow ochre, port lids red inside, copper below the waterline, three tiers of glazed stern lights and a gilt shield at her head.",
        "cover": "hero",
        "groups": [{"name": "Hull and rig", "sub": "Model renders", "pics": [
            (PVP + "p2_bowq.jpg", "hero", "From off the bow, all sail set"),
            (PV3 + "p3_stern_quarter.jpg", "stern", "From off her stern quarter: the new carved stern"),
            (PVP + "p2_head3m.jpg", "head", "The head: the gammoning through its slot and round the bowsprit"),
            (PVP + "p2_mizzen2m.jpg", "mizzen", "The mizzen channel: deadeyes, lanyards and chain plates"),
            (PVP + "p2_sheave2m.jpg", "sheave", "A sheet led in through the side over its roller"),
            (PVP + "p2_netting15.jpg", "nettings", "Hammocks lashed in the nettings along the rail"),
        ]}, {"name": "Stern, head and quarterdeck", "sub": "Model renders: carved, gilded and glazed", "pics": [
            (PV3 + "p3_stern_low.jpg", "stern-low", "Her stern from below: three tiers of lights, the galleries and three lanterns"),
            (PV3 + "p3_stern_2m.jpg", "stern-lights", "Glazed lights between carved pilasters"),
            (PV3 + "p3_head_wide.jpg", "head-wide", "The head from off the bow"),
            (PV3 + "p3_head_2m.jpg", "head-carving", "The head's carving, its gilt worn to the red"),
            (PV3 + "p3_qd_deck_2m.jpg", "quarterdeck", "The quarterdeck: a gun, a ladder and worn planking"),
            (PV3 + "p3_qd_braces_1m.jpg", "belay", "A brace belayed and coiled on its pin"),
        ]}, {"name": "Her guns", "sub": "Model renders", "pics": [
            (PVG + "guns_row.png", "gun-row", "The lower gundeck: a row of 32-pounders"),
            (PVG + "guns_inport.png", "gun", "A 32-pounder run out at its port"),
        ]}, {"name": "In the game", "sub": "In-engine", "pics": [
            (VSU + "head.png", "game-head", "The head and its gilt shield"),
            (VSU + "mizzen2m.png", "game-mizzen", "The mizzen channel and its deadeyes"),
            (VSU + "gun_out2m.png", "game-gun-out", "A 32-pounder at its port, the lid triced up"),
            (VSU + "port2m.png", "game-ports", "The lower gundeck's guns run out"),
            (VSU + "sail_backlit.png", "game-backlit", "Against the sun"),
            (VSU + "p3_head_2m_look3.png", "game-head-carving", "The head's carving, its gilt worn to the red"),
            (VSU + "p3_stern_2m_look3.png", "game-stern", "The stern lights between their carved pilasters"),
            (VSU + "p3_qd_wide_look3.png", "game-quarterdeck", "The quarterdeck and the wheel"),
            (VSU + "anchor_s_boat15.png", "game-anchors", "Her anchors catted and fished at the bow"),
            (VSU + "in_lower.png", "game-lower-gundeck", "The lower gundeck by lantern light"),
            (VSU + "in_middle.png", "game-middle-gundeck", "The middle gundeck and its capstan"),
            (VSU + "gear_middle_garland.png", "game-garland", "Shot in its garlands round a grating"),
            (VSU + "gear_lower_mess.png", "game-mess", "Mess tables slung between the guns"),
        ]}],
    },
    {
        "slug": "brigantine", "title": "The Brigantine", "tag": "25 m, twelve guns", "note": "Blender renders",
        "card": "A two-masted brigantine with a ship's wheel, nine sails, twelve cannons and a gilded sea-serpent at her bow. Now with damage.",
        "lead": "A 25 m brigantine of about 1720-1740: two masts with square sails on both, a big gaff mainsail and three sails at the bow, twelve 12-pounders, a ship's wheel on the raised quarterdeck, a great cabin with five stern windows, a powder room, a cargo hold and crew quarters with a galley. She can be shot up, dismasted and broken apart.",
        "cover": "sails-abeam", "aspect": "aspect-[4/3]",
        "groups": [{"name": "Her new sails", "sub": "Model renders: bleached flax, sewn cloth by cloth", "pics": [
            (PBS + "abeam40.jpg", "sails-abeam", "All nine sails set"),
            (PBS + "against_light.jpg", "sails-sun", "The sun through the flax"),
            (PBS + "wheel.jpg", "sails-wheel", "Up the mainsail from the wheel"),
            (PBS + "course_foot.jpg", "sails-foot", "A course's foot and clew"),
            (PBS + "reefed.jpg", "sails-reef", "One reef in the mainsail"),
            (PBS + "furled.jpg", "sails-furled", "Every sail furled on its yard"),
        ]}, {"name": "Under sail", "pics": [
            (BR + "stern_close.jpg", "stern", "Five stern windows under two carved sea-serpents"),
            (BR + "bow.jpg", "bow", "The sea-serpent figurehead"),
            (BR + "waterline.jpg", "waterline", "Gun ports in the yellow band"),
        ]}, {"name": "The wheel", "sub": "She steers by a ship's wheel; the tiller is below deck, worked by ropes from the wheel", "pics": [
            (BR + "wheel.jpg", "wheel", "The ship's wheel and the compass box"),
            (BR + "helm.jpg", "helm", "What the helmsman sees"),
        ]}, {"name": "On deck", "pics": [
            (BR + "waist.jpg", "waist", "The gun deck, looking forward"),
            (BR + "guns.jpg", "guns", "Six 12-pounders a side"),
            (BR + "anchor.jpg", "anchor", "An anchor, catted on the bow"),
            (BR + "foredeck.jpg", "foredeck", "The windlass and the galley chimney"),
            (BR + "mastfoot_fore.jpg", "mastfoot-fore", "The foot of the fore mast"),
            (BR + "mastfoot_main.jpg", "mastfoot-main", "Pin rail and pumps at the main mast"),
            (BR + "deck_plan.jpg", "deck-plan", "From straight above"),
        ]}, {"name": "Below", "pics": [
            (BR + "cabin_fwd.jpg", "cabin-fwd", "The great cabin"),
            (BR + "cabin.jpg", "cabin", "Toward the stern windows"),
            (BR + "hold.jpg", "hold", "The cargo hold"),
            (BR + "crew.jpg", "crew", "Hammocks in the crew quarters"),
            (BR + "magazine.jpg", "magazine", "The powder room"),
        ]}, {"name": "Damaged", "sub": "Shot holes, stove-in planks, torn sails and a broken wheel", "pics": [
            (BR + "damaged.jpg", "damaged", "Hit all over"),
            (BR + "damaged_side.jpg", "damaged-side", "Shot holes in her side"),
            (BR + "damaged_deck.jpg", "damaged-deck", "Her deck under fire"),
            (BR + "damaged_stern.jpg", "damaged-stern", "Her stern windows shot in"),
            (BR + "damaged_hold.jpg", "damaged-hold", "Daylight through the hold"),
            (BR + "damaged_wheel.jpg", "damaged-wheel", "The wheel, hit"),
            (BR + "broken_wheel.jpg", "broken-wheel", "The wheel, shot away"),
        ]}, {"name": "Dismasted and broken up", "pics": [
            (BR + "dismasted.jpg", "dismasted", "Both masts over the side"),
            (BR + "dismasted_deck.jpg", "dismasted-deck", "Her deck without masts"),
            (BR + "stump.jpg", "stump", "The main mast's stump"),
            (BR + "broken_spars.jpg", "broken-spars", "Yards and topmasts gone"),
            (BR + "broken_open.jpg", "broken-open", "Her side broken open"),
            (BR + "broken_pieces.jpg", "broken-pieces", "The hull breaking up"),
            (BR + "broken_pieces_stbd.jpg", "broken-pieces-2", "The same from the other side"),
        ]}],
    },
    {
        "slug": "sloop", "title": "The Sloop", "tag": "20 m, eight guns", "note": "In-engine and model renders",
        "card": "A Jamaica sloop with eight cannons, a great cabin, a hold and a tall raked rig. Now with damage.",
        "lead": "A 19.8 m Jamaica sloop of about 1710: low and raked, one tall mast, eight 4-pounders, a great cabin under the quarterdeck, a cargo hold and a crew space forward. She can be shot up, dismasted and broken apart.",
        "cover": "sails-abeam", "aspect": "aspect-[4/3]",
        "groups": [{"name": "Her new sails", "sub": "In-engine: tanned canvas, sewn cloth by cloth", "pics": [
            (PSS + "sloop/abeam_30m.png", "sails-abeam", "All sail on a beam reach"),
            (PSS + "sloop/against_sun_30m.png", "sails-sun", "The sun through the canvas"),
            (PSS + "sloop/quarter_20m.png", "sails-quarter", "From her lee quarter"),
            (PSS + "sloop/helm.png", "sails-helm", "Up the mainsail from the helm"),
            (PSS + "sloop/foot_1m5.png", "sails-foot", "The mainsail's foot: weave, seams and a patch"),
            (PSS + "sloop/reef_30m.png", "sails-reef", "One reef in"),
            (PSS + "sloop/torn_30m.png", "sails-torn", "Her mainsail torn by shot"),
            (PSS + "sloop/handed_30m.png", "sails-handed", "All sail handed"),
            (PSS + "sloop/sf2_handed_boom_2m5.png", "sails-furled", "The mainsail furled on its boom"),
            (PSS + "sloop/sf2_reef_roll_1m.png", "sails-reef-roll", "The reefed foot rolled on the boom and tied"),
        ]}, {"name": "Under sail", "pics": [
            (SL + "waterline.jpg", "waterline", "Guns and chainplates"),
            (SL + "stern_close.jpg", "stern", "Stern windows and lanterns"),
        ]}, {"name": "On deck", "pics": [
            (SL + "guns.jpg", "guns", "The gun deck"),
            (SL + "helm.jpg", "helm", "From the helm"),
            (SL + "waist.jpg", "waist", "Looking forward along the waist"),
            (SL + "mastfoot.jpg", "mastfoot", "Pin rail at the mast's foot"),
            (SL + "anchor.jpg", "anchor", "The anchor, catted on the bow"),
            (SL + "foredeck.jpg", "foredeck", "The windlass"),
            (SL + "deck_plan.jpg", "deck-plan", "From straight above"),
        ]}, {"name": "Below", "pics": [
            (SL + "cabin.jpg", "cabin", "The great cabin"),
            (SL + "cabin_fwd.jpg", "cabin-fwd", "Bunks and the ladder"),
            (SL + "hold.jpg", "hold", "The cargo hold"),
            (SL + "crew.jpg", "crew", "Hammocks in the crew space"),
        ]}, {"name": "Damaged", "sub": "Shot holes, stove-in planks and torn sails", "pics": [
            (SL + "damaged.jpg", "damaged", "Hit all over"),
            (SL + "damaged_side.jpg", "damaged-side", "Shot holes in her side"),
            (SL + "damaged_stern.jpg", "damaged-stern", "A hit between the stern windows"),
            (SL + "damaged_deck.jpg", "damaged-deck", "The deck after a fight"),
            (SL + "damaged_hold.jpg", "damaged-hold", "Shot holes, from inside the hold"),
            (SL + "broken_open.jpg", "broken-open", "A hull section blown open"),
        ]}, {"name": "Dismasted and broken up", "sub": "Her parts break into 116 pieces; the plain-background views are pulled apart to show them", "pics": [
            (SL + "dismasted.jpg", "dismasted", "Dismasted, the rig alongside"),
            (SL + "dismasted_deck.jpg", "dismasted-deck", "On deck with the mast gone"),
            (SL + "stump.jpg", "stump", "What is left of the mast"),
            (SL + "broken_spars.jpg", "broken-spars", "Broken spars, pulled apart"),
            (SL + "broken_pieces.jpg", "broken-pieces", "Every broken piece, port side"),
            (SL + "broken_pieces_stbd.jpg", "broken-pieces-stbd", "Every broken piece, starboard side"),
        ]}],
    },
    {
        "slug": "shallop", "title": "The Shallop", "tag": "12 m sailing boat", "note": "In-engine and model renders",
        "card": "A 12 m armed sailing boat with four cannons, a cabin and a hold. Now with damage.",
        "lead": "A 12 m armed sloop of about 1700: gaff mainsail and jib, four 4-pounders, a cabin under the quarterdeck and a cargo hold. She can be shot up, dismasted and broken apart.",
        "cover": "helm", "aspect": "aspect-[4/3]",
        "groups": [{"name": "Her new sails", "sub": "In-engine: bleached flax, sewn cloth by cloth", "pics": [
            (PSS + "shallop/abeam_30m.png", "sails-abeam", "All sail on a beam reach"),
            (PSS + "shallop/against_sun_30m.png", "sails-sun", "The sun through the flax"),
            (PSS + "shallop/quarter_20m.png", "sails-quarter", "From her lee quarter"),
            (PSS + "shallop/helm.png", "sails-helm", "Up the mainsail from the helm"),
            (PSS + "shallop/foot_1m5.png", "sails-foot", "The mainsail's foot: weave, seams and a patch"),
            (PSS + "shallop/sf2_handed_boom_2m5.png", "sails-furled", "The mainsail furled on its boom"),
        ]}, {"name": "Under sail", "pics": [
            (SH + "stern_close.jpg", "stern", "Stern windows and rudder"),
            (SH + "waterline.jpg", "waterline", "Guns and chainplates"),
        ]}, {"name": "On deck and below", "pics": [
            (SH + "helm.jpg", "helm", "From the helm"),
            (SH + "waist.jpg", "waist", "The gun deck"),
            (SH + "mastfoot.jpg", "mastfoot", "Mast foot and windlass"),
            (SH + "deck_plan.jpg", "deck-plan", "From straight above"),
            (SH + "cabin.jpg", "cabin", "The cabin by lantern light"),
            (SH + "cabin_bunk.jpg", "bunk", "A bunk and the ladder"),
            (SH + "hold.jpg", "hold", "The cargo hold"),
            (SH + "hold_hatch.jpg", "hatch", "Down the open hatch"),
        ]}, {"name": "Damaged", "sub": "Shot holes, sprung planks and torn gear", "pics": [
            (SH + "damaged.jpg", "damaged", "Hit all over"),
            (SH + "damaged_side.jpg", "damaged-side", "Shot holes at the waterline"),
            (SH + "damaged_stern.jpg", "damaged-stern", "A hit through the stern"),
            (SH + "damaged_deck.jpg", "damaged-deck", "The deck after a fight"),
            (SH + "damaged_hold.jpg", "damaged-hold", "A shot hole, from inside the hold"),
            (SH + "broken_open.jpg", "broken-open", "A hull section blown open"),
        ]}, {"name": "Dismasted and broken up", "sub": "She breaks into 87 pieces; the plain-background views are pulled apart to show them", "pics": [
            (SH + "dismasted.jpg", "dismasted", "Dismasted, the rig alongside"),
            (SH + "dismasted_deck.jpg", "dismasted-deck", "On deck with the mast gone"),
            (SH + "stump.jpg", "stump", "What is left of the mast"),
            (SH + "broken_spars.jpg", "broken-spars", "Broken spars, pulled apart"),
            (SH + "broken_pieces.jpg", "broken-pieces", "Every broken piece, port side"),
            (SH + "broken_pieces_stbd.jpg", "broken-pieces-stbd", "Every broken piece, starboard side"),
        ]}],
    },
    {
        "slug": "arsenal", "title": "The Arsenal", "tag": "Weapons, shields, cannons", "note": "Blender renders",
        "card": "Nineteen pieces: legendary weapons and shields, sidearms and ship's cannons.",
        "lead": "Nineteen pieces: nine legendary weapons, the Damascus sword, three legendary shields, two sidearms and four ship's cannons.",
        "cover": "rex-buckler",
        "groups": [
            weapon("firearms/musket_sea_dragon", "sea-dragon-gun", "Sea Dragon long gun", "New. Legendary. A flintlock long gun in black walnut, dark steel and silver, with a sea dragon's head at the muzzle, 1.56 m.",
                   ("hero_muzzle.png", "The dragon's head"), ("close_lock.png", "The lock: a small dragon bites the flint"),
                   ("close_dragon_front.png", "Looking into the mouth"), ("close_dragon_side.png", "The head from the side"),
                   ("close_patchbox.png", "The silver patch box")),
            weapon("daggers/kris_naga", "kris-naga", "Naga's Flame kris", "New. Legendary. A flame-bladed kris in heat-coloured steel with a gold serpent, 63 cm.",
                   ("close_naga_head.png", "The gold naga"), ("close_blade.png", "The waved blade")),
            weapon("clubs/macuahuitl_jaguar", "macuahuitl", "Jaguar's Tooth macuahuitl", "New. Legendary. Rainbow obsidian, turquoise mosaic and a gold jaguar, 1.05 m.",
                   ("close_pommel.png", "The jaguar pommel"), ("close_mosaic.png", "Mosaic and obsidian")),
            weapon("maces/peacock", "peacock-mace", "Peacock mace", "New. Legendary. Eight gilt and enamel peacock feathers, 78 cm.",
                   ("close_head.png", "The peacock head"), ("close_grip.png", "Emerald ray-skin grip")),
            weapon("greatblades/rex", "rex-blade", "Rex great blade", "Legendary. Black Damascus and gold, 1.38 m.",
                   ("close_guard.png", "The crown guard and REX in gold"), ("close_grip.png", "Black leather under gold wire")),
            weapon("hammers/anchor", "anchor-hammer", "Anchor war hammer", "Legendary. A bronze anchor with a kraken's arm round it, 1.37 m.",
                   ("close_hammer.png", "The studded face"), ("close_tentacle.png", "The kraken's arm")),
            weapon("polearms/trident_leviathan", "leviathan-trident", "Leviathan trident", "Legendary. Wave Damascus, silver and deep blue, 1.97 m.",
                   ("close_serpent.png", "The sea serpent"), ("close_tines.png", "The tines")),
            weapon("axes/dreadnought", "dreadnought-axe", "Dreadnought great axe", "Legendary. Black iron, blood red and bone, 1.45 m.",
                   ("close_emblem.png", "The skull emblem"), ("close_edge.png", "The edge")),
            weapon("polearms/scythe_reaper", "reaper-scythe", "Reaper war scythe", "Legendary. Bone, ghost-dark steel and silver, 2.03 m.",
                   ("close_skull.png", "The skull"), ("close_blade.png", "The blade")),
            weapon("swords/damascus", "damascus-sword", "Damascus sword", "Legendary. Black, dark grey and blue Damascus, 97 cm.",
                   ("close_guard.png", "Guard, grip and sapphire pommel"), ("close_edge.png", "The layers in relief along the edge")),
            weapon("shields/rex_buckler", "rex-buckler", "Rex buckler", "Legendary. Black Damascus and gold fist shield, 38 cm.",
                   ("close_rex.png", "REX under the crown"), ("close_boss.png", "The boss")),
            weapon("shields/kraken_targe", "kraken-targe", "Kraken targe", "Legendary. Tooled leather, oak and sea bronze, 52 cm.",
                   ("close_boss.png", "The kraken boss"), ("close_rim.png", "The bronze rim")),
            weapon("shields/helmsman", "helmsman-shield", "Helmsman shield", "Legendary. A ship's wheel turned into a shield, 78 cm.",
                   ("close_hub.png", "The brass hub"), ("close_spoke.png", "Turned spokes")),
            weapon("firearms/flintlock_pistol", "flintlock", "Flintlock pistol", "Walnut, iron and brass, 38 cm.",
                   ("close_lock.png", "The lock"), ("wide_lock.png", "Lock side")),
            weapon("axes/boarding", "boarding-axe", "Boarding axe", "Forged iron on an ash haft, 62 cm.",
                   ("close_edge.png", "The ground bevel, nicked"), ("close_grip.png", "The cord grip")),
            weapon("cannons/royal_42pdr", "cannon-42", "42-pounder cannon", "New. The heaviest gun in the arsenal: cast iron on a red truck carriage, 3.05 m barrel.",
                   ("family.png", "The four guns side by side, by a 1.80 m staff"), ("close_muzzle.png", "The muzzle"), ("close_truck.png", "Truck and cheek")),
            weapon("cannons/heavy_24pdr", "cannon-24", "24-pounder cannon", "New. A heavy gun on a red truck carriage, 2.9 m barrel.",
                   ("close_breech.png", "The breech and its ring"), ("close_tread.png", "A worn truck")),
            weapon("cannons/great_12pdr", "cannon-12", "12-pounder cannon", "Cast iron on a red truck carriage, 2.2 m barrel.",
                   ("close_muzzle.png", "The muzzle"), ("close_truck.png", "Truck and cheek")),
            weapon("cannons/light_4pdr", "cannon-4", "4-pounder cannon", "The light gun on a timber carriage, 1.68 m barrel.",
                   ("close_muzzle.png", "The muzzle"), ("close_breech.png", "The breech")),
        ],
    },
]

e = html.escape
FOOTER = '<footer class="mx-auto w-full max-w-5xl px-4 sm:px-6 pb-10 text-xs text-sea-500">WarshipX &middot; BlackWire Game Studio</footer>'
sizes = {}


def url(p, pic):
    return f"/jd-img/{p['slug']}/{pic}.jpg"


def shot(p, pic, cap, cls=None, alt=None):
    cls = cls or p.get("aspect", "aspect-[16/10]")
    w, h = sizes[(p["slug"], pic)]
    u = url(p, pic)
    return (
        f'<a href="{u}" class="shot group relative block overflow-hidden rounded-xl border border-white/10 bg-ink-900 {cls}">'
        f'<img src="{u}" alt="{e(alt or p["title"] + ": " + cap)}" loading="lazy" width="{w}" height="{h}" class="absolute inset-0 h-full w-full object-cover">'
        '<span class="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/85 to-transparent px-3 pb-2 pt-8 text-xs font-medium text-white sm:text-sm">'
        f"{e(cap)}</span></a>"
    )


def index_page():
    cards = []
    for p in PROJECTS:
        w, h = sizes[(p["slug"], p["cover"])]
        n = sum(len(g["pics"]) for g in p["groups"])
        cards.append(f'''          <li>
            <a href="/jd/{p["slug"]}" class="person-card group flex h-full flex-col overflow-hidden rounded-3xl">
              <div class="relative aspect-[16/9] overflow-hidden bg-ink-900">
                <img src="{url(p, p["cover"])}" alt="" width="{w}" height="{h}" class="h-full w-full object-cover transition duration-500 group-hover:scale-105">
                <div class="absolute inset-0 bg-gradient-to-t from-ink-950/70 to-transparent"></div>
                <span class="absolute left-4 top-4 inline-flex items-center gap-2 rounded-full border border-white/10 bg-ink-950/60 px-3 py-1 text-xs font-medium text-sea-100 backdrop-blur"><span class="h-1.5 w-1.5 rounded-full bg-gold-400"></span>{e(p["tag"])}</span>
              </div>
              <div class="flex flex-1 flex-col p-6 sm:p-7">
                <h2 class="font-display text-2xl sm:text-3xl font-bold text-sea-100">{e(p["title"])}</h2>
                <p class="mt-2 text-sea-300">{e(p["card"])}</p>
                <span class="mt-5 inline-flex items-center gap-2 text-sm font-semibold text-gold-300">{n} pictures <span aria-hidden="true" class="transition-transform group-hover:translate-x-1">&rarr;</span></span>
              </div>
            </a>
          </li>''')
    return f'''  <template id="view-jd" data-title="JD's Work">
    <div class="glow pointer-events-none fixed inset-0 -z-10"></div>
    <div class="flex min-h-screen flex-col">
      <header class="mx-auto w-full max-w-5xl px-4 sm:px-6 pt-6 sm:pt-10">
        <a href="/" class="pill-link">&larr; All work</a>
        <h1 class="mt-6 font-display text-4xl sm:text-6xl font-extrabold tracking-tight text-sea-100">JD's work</h1>
        <p class="mt-3 max-w-xl text-base sm:text-lg text-sea-300">Projects JD is building for WarshipX.</p>
      </header>
      <main class="mx-auto w-full max-w-5xl flex-1 px-4 sm:px-6 py-10 sm:py-14">
        <ul class="grid gap-5 sm:gap-6 md:grid-cols-2" role="list">
{chr(10).join(cards)}
        </ul>
      </main>
      {FOOTER}
    </div>
  </template>'''


def project_page(p):
    sections = []
    for g in p["groups"]:
        sub = g.get("text") or g.get("sub")
        sub = f'<p class="mt-1 text-sm text-sea-400">{e(sub)}</p>' if sub else ""
        if "text" in g:  # one piece: the main picture and its close-ups beside it
            first, *rest = g["pics"]
            grid = (
                '<div class="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-3">'
                + shot(p, first[1], first[2], "col-span-2 aspect-[16/10] sm:row-span-2 sm:aspect-auto", first[2])
                + "".join(shot(p, s, c, alt=g["name"] + ": " + c) for _, s, c in rest)
                + "</div>"
            )
        else:
            grid = (
                '<div class="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2">'
                + "\n".join(shot(p, s, c) for _, s, c in g["pics"])
                + "</div>"
            )
        sections.append(f'''      <section class="mt-10 first:mt-0">
        <h2 class="font-display text-2xl font-bold text-white sm:text-3xl">{e(g["name"])}</h2>
        {sub}
        {grid}
      </section>''')
    return f'''  <template id="view-jd-{p["slug"]}" data-title="{e(p["title"])} - JD's Work">
    <header class="relative isolate overflow-hidden">
      <img src="{url(p, p["cover"])}" alt="" class="absolute inset-0 -z-20 h-full w-full object-cover opacity-40">
      <div class="absolute inset-0 -z-10 bg-gradient-to-b from-ink-950/50 via-ink-950/70 to-ink-950"></div>
      <div class="mx-auto max-w-5xl px-4 sm:px-6 pt-6 pb-10 sm:pt-10 sm:pb-14">
        <a href="/jd" class="pill-link">&larr; JD's work</a>
        <h1 class="mt-6 font-display text-5xl font-extrabold tracking-tight text-white sm:text-7xl">{e(p["title"])}</h1>
        <p class="mt-3 max-w-2xl text-base text-sea-200 sm:text-lg">{e(p["lead"])}</p>
        <p class="mt-3 text-sm text-sea-300">{e(p["note"])}. Tap a picture to open it full size.</p>
      </div>
    </header>
    <main class="mx-auto w-full max-w-5xl px-4 sm:px-6 pb-14">
{chr(10).join(sections)}
    </main>
    {FOOTER}
  </template>'''


def main():
    game = Path(sys.argv[1])
    # a second folder holds pictures that are not on the game repo's main yet (an open pull request), same paths
    extra = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    out = SITE / "jd-img"
    if out.exists():
        shutil.rmtree(out)
    n = 0
    for p in PROJECTS:
        (out / p["slug"]).mkdir(parents=True)
        for g in p["groups"]:
            for src, name, _ in g["pics"]:
                f = extra / src if extra and (extra / src).exists() else game / src
                im = Image.open(f).convert("RGB")
                if im.width > 1600:
                    im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
                im.save(out / p["slug"] / f"{name}.jpg", quality=84, optimize=True, progressive=True)
                sizes[(p["slug"], name)] = im.size
                n += 1
    f = SITE / "index.html"
    shell = f.read_text(encoding="utf-8")
    start, end = "<!-- JD:START -->", "<!-- JD:END -->"
    if shell.count(start) != 1 or shell.count(end) != 1:
        sys.exit("index.html needs exactly one JD:START and one JD:END marker")
    head, rest = shell.split(start)
    tail = rest.split(end)[1]
    body = "\n\n".join([index_page()] + [project_page(p) for p in PROJECTS])
    page = head + start + "\n" + body + "\n  " + end + tail
    # browsers keep the scripts for an hour: a new version number makes them fetch the one that belongs to this page
    for a in ("app.js", "theme.js", "site.css"):
        text = (SITE / "assets" / a).read_text(encoding="utf-8")
        v = hashlib.sha256(text.encode("utf-8")).hexdigest()[:8]
        page, k = re.subn(rf'"/assets/{re.escape(a)}(?:\?v=[0-9a-f]+)?"', f'"/assets/{a}?v={v}"', page)
        if k != 1:
            sys.exit(f"index.html should load /assets/{a} once, found {k}")
    f.write_text(page, encoding="utf-8", newline="\n")
    print(f"{n} pictures, {len(PROJECTS)} projects")


if __name__ == "__main__":
    main()
