from pathlib import Path

import cv2
import numpy as np
import pytest

from stratagem_caller import reader
from stratagem_caller.reader import read_menu

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "menu"

WARP_PACK = "DLRDLR"
PATRIOT_EXOSUIT = "LDRULDD"
AUTOCANNON_SENTRY = "DURULU"
RESUPPLY = "DDUR"

# Each fixture is the top-left 800x1500 of a 3840x2160 capture.
CASES = {
    # Slots 1-3 and 7 show "Ready" or a cooldown timer instead of arrows.
    "some_on_cooldown": {4: "RDURD", 5: WARP_PACK, 6: PATRIOT_EXOSUIT},
    # A mission Stratagem (Upload Data) appeared at Slot 3 and pushed the rest down.
    "mission_stratagem_inserted": {
        3: "LRUUU",
        6: WARP_PACK,
        7: PATRIOT_EXOSUIT,
        8: AUTOCANNON_SENTRY,
    },
    "resupply_available": {
        2: RESUPPLY,
        5: WARP_PACK,
        6: PATRIOT_EXOSUIT,
        7: AUTOCANNON_SENTRY,
    },
    "seven_arrow_code_at_slot_3": {2: RESUPPLY, 3: "RDUULDD", 5: WARP_PACK},
    "menu_closed_bright_sky": {},
    # 100 ms after the Call Key: rows are still sliding in from the left.
    "menu_sliding_in": {},
    # Some games draw every callable arrow see-through: cream over dark ground, never pure white.
    "cream_arrows_over_dark_ground": {4: WARP_PACK, 5: "DDULR", 6: "DURRL"},
    "cream_arrows_four_slots": {1: "UDRLU", 2: RESUPPLY, 3: "DULDURDU", 4: "RDURD"},
    # Brightness varies along a row: some arrows pass as pure white, the rest only as cream.
    "mixed_white_and_cream_arrows_warp_pack": {2: RESUPPLY, 3: "RDURD", 4: "URR", 6: "DLRDLR"},
    "mixed_white_and_cream_arrows_orbital_laser": {3: "RDURD", 6: "DDULR"},
    # Some planets draw every callable arrow grey, below both the white and cream looks. Read
    # only because no row in the menu is white or cream.
    "grey_arrows_incinerator_frv": {3: "LDRLDUU", 5: "DRDLUR", 6: PATRIOT_EXOSUIT, 7: WARP_PACK, 8: "RDURD"},
    "grey_arrows_gas_mortar_sentry": {
        2: RESUPPLY,
        3: "LDRLDUU",
        4: PATRIOT_EXOSUIT,
        5: WARP_PACK,
        6: "DLULD",
        7: "DURDL",
    },
    "grey_arrows_napalm_orbital_laser": {4: "RUUD", 8: "RDURD"},
}


@pytest.mark.parametrize("name", CASES)
def test_reads_codes_by_slot(name):
    region = cv2.imread(str(FIXTURES / f"{name}.png"))
    assert read_menu(region).codes == CASES[name]


def test_white_arrows_followed_by_cream_ones_give_no_shortened_code():
    # Quasar Cannon (Slot 6) is DDULR: its first two arrows show pure white over brighter
    # ground, the last three cream over dark ground. Reading only the white ones gave DD.
    reading = _read("cream_arrows_after_white_ones")
    assert reading.codes.get(6) in (None, "DDULR")
    assert reading.codes.get(6) == "DDULR" or 6 in reading.unreadable


def test_partly_entered_code_reads_in_full():
    # The player has typed one direction: the first arrows of Slot 4 show cream, the rest white,
    # and the Stratagems that no longer match are dimmed. Cream and white arrows also mix along
    # an untouched row, so the reader cannot tell the two apart and reads the whole Code. A
    # Trigger Key then types it on top of the hand-typed start; the game rejects that input.
    region = cv2.imread(str(FIXTURES / "one_direction_entered.png"))
    assert read_menu(region).codes == {4: "RDURD"}


def test_rows_dimmed_after_a_typed_direction_stay_refused_beside_bright_ones():
    # Dimmed rows are as grey as tonight's callable ones, so brightness alone cannot refuse them.
    # The grey look runs only when no row is white or cream, which is not the case here.
    codes = read_menu(cv2.imread(str(FIXTURES / "one_direction_entered.png"))).codes
    assert list(codes) == [4]


def test_icon_is_returned_for_each_slot_whose_icon_is_in_place():
    region = cv2.imread(str(FIXTURES / "some_on_cooldown.png"))
    reading = read_menu(region)
    # Seven Stratagems are listed; Slots 1-3 and 7 are on cooldown and still show an Icon.
    assert set(reading.icons) == set(range(1, 8))
    assert all(icon.shape == (86, 86, 3) for icon in reading.icons.values())


@pytest.mark.parametrize(
    "name, slots",
    [
        ("open_menu_nothing_callable", range(1, 8)),
        ("reinforce_row_alone", [1]),
        ("mission_stratagem_inserted", range(1, 9)),
        ("ping_over_last_arrow", range(1, 7)),
        ("menu_closed_bright_sky", []),
        # Incinerator FRV (Slot 3) draws a dotted border: half of each edge is sharp, in dashes.
        ("grey_arrows_incinerator_frv", range(1, 9)),
        ("grey_arrows_gas_mortar_sentry", range(1, 8)),
    ],
)
def test_reading_reports_every_slot_with_an_icon_in_place_callable_or_not(name, slots):
    assert set(_read(name).icons) == set(slots)


def _read(name):
    return read_menu(cv2.imread(str(FIXTURES / f"{name}.png")))


def test_glow_behind_last_arrow_gives_no_shortened_code():
    reading = _read("glow_behind_last_arrow")
    resupply_slot = next(s for s in range(1, 11) if s in reading.unreadable)
    assert resupply_slot not in reading.codes
    assert reading.unreadable == {resupply_slot}


def test_same_menu_without_glow_yields_the_full_code():
    reading = _read("glow_gone_same_menu")
    assert RESUPPLY in reading.codes.values()
    assert reading.unreadable == set()


@pytest.mark.parametrize(
    "name, codes",
    [
        # Sky right of the menu: one bright blob whose extent spans Slots 1-5,
        # though none of its pixels touch an arrow line.
        ("bright_sky_beside_menu", {2: RESUPPLY, 6: AUTOCANNON_SENTRY}),
        # A light above and right of Slot 4's short Code, past its last arrow.
        ("bright_light_above_short_code", {4: "RDURD", 6: AUTOCANNON_SENTRY}),
    ],
)
def test_bright_scenery_off_the_arrows_leaves_codes_readable(name, codes):
    reading = _read(name)
    assert reading.codes == codes
    assert reading.unreadable == set()


def test_fog_over_the_last_arrows_gives_no_shortened_code():
    # White fog behind Resupply swallows its last two arrows; only DD is visible.
    reading = _read("fog_over_last_arrows")
    assert 2 not in reading.codes
    assert 2 in reading.unreadable
    assert reading.codes == {
        3: "RDUULDD",
        4: "RUUD",
        6: WARP_PACK,
        7: PATRIOT_EXOSUIT,
        8: "URLR",
    }


def test_marker_over_the_first_arrow_makes_the_slot_unreadable():
    # A map marker ("B2") hides Patriot Exosuit's first arrow: wait for a clean
    # view rather than treat the Slot as not callable.
    reading = _read("marker_over_first_arrow")
    assert 7 not in reading.codes
    assert reading.unreadable == {7}


def test_ping_over_the_last_arrow_makes_the_slot_unreadable():
    # A red map ping sits on Resupply's last arrow; its distance label sits
    # between Slots 2 and 3 and leaves Slot 3 readable. (The yellow digits left
    # of the Icons are an Overlay prototype, outside what the reader checks.)
    reading = _read("ping_over_last_arrow")
    assert 2 not in reading.codes
    assert reading.unreadable == {2}
    assert reading.codes == {3: "RRDLRD", 4: WARP_PACK, 5: "LDRURLU", 6: "DURDL"}


def test_marker_over_the_arrows_of_a_see_through_row_makes_the_slot_unreadable():
    # A white eye marker covers Resupply's last arrow (Slot 2). Its other arrows pass only as
    # cream, so the white look sees nothing on the row; the cream look sees the marker and
    # the Slot must wait for a clear view, not count as "cannot be called".
    reading = _read("marker_over_slot_arrows_resupply")
    assert 2 not in reading.codes
    assert reading.unreadable == {2}
    assert reading.codes == {3: "RDUULDD", 5: "LDRURLU", 6: WARP_PACK, 7: "DLDUL"}


def test_lone_arrow_while_sliding_in_gives_no_code():
    reading = _read("lone_arrow_while_sliding_in")
    assert reading.codes == {}
    assert reading.unreadable


@pytest.mark.parametrize(
    "name", ["some_on_cooldown", "menu_closed_bright_sky", "menu_sliding_in", "one_direction_entered"]
)
def test_status_text_or_closed_menu_is_not_unreadable(name):
    assert _read(name).unreadable == set()


OPEN_MENUS = [
    "some_on_cooldown",
    "mission_stratagem_inserted",
    "resupply_available",
    "seven_arrow_code_at_slot_3",
    "one_direction_entered",
    "glow_behind_last_arrow",
    "glow_gone_same_menu",
    "open_menu_nothing_callable",
]


@pytest.mark.parametrize("name", OPEN_MENUS)
def test_settled_open_menu_reports_open(name):
    assert _read(name).menu_open


def test_open_menu_with_nothing_callable_is_open_with_no_codes():
    reading = _read("open_menu_nothing_callable")
    assert reading.menu_open
    assert reading.codes == {}
    assert reading.unreadable == set()


def test_closed_menu_over_bright_sky_reports_closed():
    assert not _read("menu_closed_bright_sky").menu_open


def test_menu_still_sliding_in_does_not_report_open_yet():
    # The rows are not in place, so the menu is not open yet; a user waiting for
    # an open menu keeps waiting.
    assert not _read("menu_sliding_in").menu_open
    assert not _read("lone_arrow_while_sliding_in").menu_open


@pytest.mark.parametrize(
    "name",
    [
        # Resupply coming off cooldown, beside the collapsed header.
        "closed_menu_one_row_showing",
        "reinforce_row_alone",
        # Hellbomb flashes further down beside the Reinforce row.
        "closed_menu_reinforce_and_flashed_row",
        # Orbital Laser comes off cooldown beside the Reinforce row.
        "closed_menu_reinforce_and_row_off_cooldown",
        # A 380mm Barrage "Inbound" beside the Reinforce row.
        "closed_menu_reinforce_and_inbound_row",
        # Three "Inbound" rows stacked under the Reinforce row, on tight spacing. Read at
        # tight spacing it lines up 4 Icons, so the usual spacing must stay the fallback
        # when there are no arrows below Slot 1 to fit.
        "closed_menu_tight_rows_reinforce_and_inbound_rows",
    ],
)
def test_rows_showing_without_the_menu_open_are_not_an_open_menu(name):
    # The game briefly shows single rows beside the collapsed header while the menu is
    # closed, and with a teammate down it keeps the Reinforce row, with its Code, showing.
    # A dead player cannot call anything, so a menu showing while dead is not a case to read.
    assert not _read(name).menu_open


# Since 2026-12-08 the game sometimes draws the menu's rows closer together than the 104.4 px
# (at 4K) the older captures show, and not always by the same amount. Slot 1 stays where it
# was; every Slot below drifts further from where a fixed spacing expects it.
TIGHT_ROWS = {
    # Rows 98.3 px apart. A fixed spacing read only Slots 1 and 2.
    "tight_rows_eight_slots": (
        {1: "UDRLU", 2: RESUPPLY, 3: "RDUULDD", 4: "DDLUU", 5: "DDLUR", 6: "RDURD", 7: WARP_PACK, 8: "DURRL"},
        98.3,
    ),
    # Rows 96.5 px apart; Slots 2 and 6 are on cooldown.
    "tighter_rows_with_cooldowns": ({1: "UDRLU", 3: "UULUR", 4: "RDURD", 5: "URR", 7: "DDULR"}, 96.5),
}


@pytest.mark.parametrize("name", TIGHT_ROWS)
def test_rows_closer_together_than_usual_are_all_read(name):
    codes, _ = TIGHT_ROWS[name]
    reading = _read(name)
    assert reading.codes == codes
    assert reading.unreadable == set()


@pytest.mark.parametrize("name", TIGHT_ROWS)
def test_reading_reports_the_spacing_of_the_rows_it_read(name):
    _, pitch = TIGHT_ROWS[name]
    assert _read(name).slot_pitch == pytest.approx(pitch, abs=0.6)


def test_icons_are_found_on_rows_closer_together_than_usual():
    reading = _read("tighter_rows_with_cooldowns")
    assert reading.menu_open
    assert {1, 3, 4, 5, 6, 7} <= set(reading.icons)


@pytest.mark.parametrize("name", ["some_on_cooldown", "mission_stratagem_inserted", "seven_arrow_code_at_slot_3"])
def test_usual_rows_keep_the_usual_spacing(name):
    assert _read(name).slot_pitch == reader.SLOT_PITCH


def test_a_menu_with_no_arrows_below_slot_1_keeps_the_usual_spacing():
    assert _read("reinforce_row_alone").slot_pitch == reader.SLOT_PITCH
    assert read_menu(np.zeros((1500, 800, 3), np.uint8)).slot_pitch == reader.SLOT_PITCH


def test_a_glow_on_one_grey_row_does_not_hide_the_other_rows():
    # Every arrow is grey, and a glow behind Slot 3 lifts three of its arrows to cream. Those three
    # used to switch the grey look off for the whole menu: nothing was read and Slot 9 beeped.
    reading = _read("grey_arrows_beside_a_glow")
    assert reading.codes == {2: RESUPPLY, 4: "RDDUUDDUU", 5: "ULLRDD", 7: "RDURD", 9: AUTOCANNON_SENTRY}
    assert reading.unreadable == {3}


def test_grey_rows_are_read_beside_cream_ones():
    # The ground is brighter behind the upper rows, so they show cream and the lower ones grey.
    assert _read("grey_and_cream_rows").codes == {2: "UDRU", 3: RESUPPLY, 4: "RUUD", 7: "DUUDU", 8: "LDRURLU"}


def test_cream_arrows_followed_by_grey_ones_give_no_shortened_code():
    # Commando (Slot 5) is DLUDR: only its first two arrows show cream. Reading those gave DL.
    assert _read("grey_and_cream_arrows_in_one_row").codes.get(5) == "DLUDR"


def test_rows_dimmed_after_a_typed_direction_stay_refused_when_the_bright_ones_are_only_cream():
    # The same menu over ground dark enough that no arrow reaches pure white.
    region = cv2.imread(str(FIXTURES / "one_direction_entered.png"))
    region[:, :, 0] = np.minimum(region[:, :, 0], reader.WHITE_THRESHOLD - 1)
    top = round(reader.FIRST_ARROW_TOP + 3 * reader.SLOT_PITCH)
    left = round(reader.FIRST_ARROW_LEFT)
    typed = region[top : top + 32, left : left + 80]  # Slot 4's first two arrows, dimmed as rows are
    typed[:] = (typed * 0.7).astype(np.uint8)
    assert read_menu(region).codes == {}
