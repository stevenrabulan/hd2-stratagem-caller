"""Turn a screenshot of the Stratagem Menu into a Reading.

The reader looks only for the arrow glyphs the game draws under each callable
Stratagem. It never reads names, so it needs no list of known Stratagems.
"""

from dataclasses import dataclass, field

import cv2
import numpy as np

# Geometry measured on a 3840x2160 capture; everything scales with screen height.
REFERENCE_HEIGHT = 2160
# The menu sits in the top-left corner; this is the only part of the screen needed.
REGION_WIDTH = 800
REGION_HEIGHT = 1500

# Rows of the menu, top to top. Slot 1 never moves, but since 2026-12-08 the game sometimes
# draws the rows closer together (measured 96.5 to 100.5 at 4K, varying between menus), so each
# Reading fits the spacing from where its arrows sit. This is the spacing when nothing below
# Slot 1 shows an arrow to fit it from.
SLOT_PITCH = 104.4
# Spacings the fit tries. Narrow enough that half or double a real spacing is never tried.
SLOT_PITCH_RANGE = (90.0, 112.0)
SLOT_PITCH_STEP = 0.25
# How far from a Slot's line (in Slots) an arrow may sit and still belong to it.
SLOT_LINE_TOLERANCE = 0.08
FIRST_ARROW_TOP = 215.0
FIRST_ARROW_LEFT = 237.0
ARROW_PITCH = 43.3
ARROW_SIZE = 30.0
ICON_LEFT = 105.0
ICON_TOP = 162.0
ICON_SIZE = 86.0
MAX_SLOTS = 10
# Bright clutter needs this many pixels on an arrow line to make the Slot
# unreadable; an arrow is about 450. Fewer is a blob grazing the line's edge.
CLUTTER_PIXELS = 10

# An Icon is a square whose four edges are sharp against the menu behind it.
# Each edge counts when most of its length differs this much (summed over the
# colour channels) from the pixels just outside it.
ICON_EDGE_CONTRAST = 40
ICON_EDGE_SHARE = 0.6
# A dotted border (Incinerator FRV) is sharp only on its dashes: about half of every edge, in
# several separate runs. An Icon whose four edges all look like that is in place too.
DOTTED_EDGE_SHARE = (0.45, 0.55)
DOTTED_EDGE_MIN_DASHES = 5
# The menu counts as open when this many neighbouring Slots show an Icon in place.
ICONS_FOR_OPEN_MENU = 4

# Callable arrows are pure white; dimmed, entered (yellow) and background pixels fall below this.
WHITE_THRESHOLD = 225
# The game can draw callable arrows see-through, so over dark ground they show cream
# (measured: red and green 255, blue 214 and up) and never pure white. A second look counts
# a pixel as arrow-bright when red and green clear the first threshold and blue the second.
# Both sit well below that cream and well above dimmed arrows (cores about 170 red and
# green, 140 blue) and entered (yellow) ones (blue near 0).
CREAM_RED_GREEN_THRESHOLD = 205
CREAM_BLUE_THRESHOLD = 150
# Some planets draw every callable arrow grey (measured: about R176 G173 B142, 64% opaque over
# near-black ground), below both looks above. Brightness cannot tell them from arrows the game
# dims after the player types a direction by hand (48 to 70% opaque). The rows still matching
# what was typed stay bright, with pure white arrows in every such menu saved, so a third look
# is used only when no arrow is pure white and no row looks partly typed. A pixel is arrow-grey
# when red and green clear the first threshold and blue is at least the share of the lower of
# them; entered (yellow) arrows have blue near 0.
GREY_RED_GREEN_THRESHOLD = 120
GREY_BLUE_SHARE = 0.7


@dataclass(frozen=True)
class Reading:
    """The Codes and Icons seen in the Stratagem Menu at one moment, by Slot.

    Each Slot is in one of three states:

    - callable: it appears in `codes` with its full Code;
    - unreadable: it appears in `unreadable`. Something bright is on its arrow
      line that is not a recognisable arrow at a valid position, so the Code
      cannot be trusted. A shortened Code is never returned for such a Slot;
    - anything else: not callable. The game shows a status such as a cooldown
      timer in place of the arrows, and the Slot is in neither collection.

    `icons` holds the Icon of every Slot whose Icon is in place, callable or
    not: a Slot on cooldown still shows its Icon. It says which Slots the menu
    lists, which the Overlay needs, and is empty when no Icon is in place.

    `menu_open` says whether the Stratagem Menu is open, whatever the Slots
    are: a menu in which every Stratagem is on cooldown is open with no Codes.
    A menu still sliding in, or the single row the game flashes up beside the
    collapsed header while the menu is closed, is not open.
    """

    codes: dict[int, str] = field(default_factory=dict)
    unreadable: set[int] = field(default_factory=set)
    icons: dict[int, np.ndarray] = field(default_factory=dict)
    menu_open: bool = False
    # The spacing of the menu's rows this Reading fitted, top to top, in pixels at 4K.
    slot_pitch: float = SLOT_PITCH


def region_size(screen_height: int) -> tuple[int, int]:
    """Width and height of the top-left screen region read_menu needs."""
    scale = screen_height / REFERENCE_HEIGHT
    return round(REGION_WIDTH * scale), round(REGION_HEIGHT * scale)


def read_menu(region: np.ndarray, screen_height: int = REFERENCE_HEIGHT) -> Reading:
    """Read the top-left screen region (BGR, at least region_size big)."""
    scale = screen_height / REFERENCE_HEIGHT
    pixels = region[:, :, :3]
    white = _blobs(pixels.min(axis=2) >= WHITE_THRESHOLD, scale)
    # See-through arrows show cream wherever the ground behind them is dark, so look again
    # with cream counted as arrow-bright.
    cream = _blobs(
        (pixels[:, :, 1:3].min(axis=2) >= CREAM_RED_GREEN_THRESHOLD) & (pixels[:, :, 0] >= CREAM_BLUE_THRESHOLD), scale
    )
    pitch = _slot_pitch(white.arrow_tops(scale) + cream.arrow_tops(scale))
    codes, unreadable, found, _ = _read_codes(white, scale, pitch)
    cream_codes, cream_unreadable, cream_found, cream_shifted = _read_codes(cream, scale, pitch)
    for slot in set(found) | set(cream_codes):
        cream_code = cream_codes.get(slot)
        if cream_code is not None and all(cream_code[i : i + 1] == d for i, d in found.get(slot, {}).items()):
            # Brightness varies along a row, so only some of its arrows may pass as white. A whole,
            # clean cream Code that agrees with every white arrow is the Code. (A Code partly typed
            # by hand looks the same, cream then white, and is read in full too.)
            codes[slot] = cream_code
            unreadable.discard(slot)
        elif slot in codes and any(index >= len(codes[slot]) for index in cream_found.get(slot, {})):
            # Cream arrows past the end of a white Code that do not make a Code with it: the
            # white ones may be only its start.
            del codes[slot]
            unreadable.add(slot)
    # Something covers arrows of a see-through row, so the white look saw none of it: wait for a
    # clear view. Only clutter on valid arrow positions counts. A row whose arrows are off the
    # grid is a menu still sliding in, which shows no unreadable Slots.
    for slot in cream_unreadable - cream_shifted:
        if slot not in codes:
            unreadable.add(slot)

    if not found:
        # No arrow is pure white, so the game may be drawing callable arrows grey, or cream and
        # grey side by side as the ground behind them varies. Look a third time.
        red_green = pixels[:, :, 1:3].min(axis=2)
        grey = _blobs((red_green >= GREY_RED_GREEN_THRESHOLD) & (pixels[:, :, 0] >= GREY_BLUE_SHARE * red_green), scale)
        grey_pitch = _slot_pitch(cream.arrow_tops(scale) + grey.arrow_tops(scale))
        grey_codes, covered, grey_found, _ = _read_codes(grey, scale, grey_pitch)
        cream_codes, cream_unreadable, cream_found, cream_shifted = _read_codes(cream, scale, grey_pitch)
        if not _typed_by_hand(cream_found, grey_found, covered):
            pitch, codes = grey_pitch, cream_codes
            unreadable = cream_unreadable - cream_shifted
            _add_grey_codes(codes, unreadable, grey_codes, grey_found)

    in_place = [slot for slot in range(1, MAX_SLOTS + 1) if _icon_in_place(region, slot, scale, pitch)]
    size = round(ICON_SIZE * scale)
    left = round(ICON_LEFT * scale)
    icons = {}
    for slot in in_place:
        top = round((ICON_TOP + (slot - 1) * pitch) * scale)
        icons[slot] = region[top : top + size, left : left + size].copy()
    return Reading(
        codes=codes,
        unreadable=unreadable,
        icons=icons,
        menu_open=_menu_open(in_place),
        slot_pitch=pitch,
    )


def _typed_by_hand(bright: dict[int, dict[int, str]], grey: dict[int, dict[int, str]], covered: set[int]) -> bool:
    """Whether the player has typed part of a Code: some row's first arrows are dimmed and its
    bright ones run to the end of the row. The game then dims the rows that no longer match, and
    those must not be read. A glow behind a grey row looks alike, but it brightens arrows amid
    the row, or hides some from the grey look (the row is in `covered`)."""
    return any(
        slot not in covered and arrows and min(arrows) > 0 and max(arrows) >= max(grey.get(slot, {}), default=0)
        for slot, arrows in bright.items()
    )


def _add_grey_codes(
    codes: dict[int, str], unreadable: set[int], grey_codes: dict[int, str], grey_found: dict[int, dict[int, str]]
) -> None:
    """Add the rows only the grey look reads to `codes`. A Code read so far that grey arrows
    carry on is only the start of the real one: take the whole, or trust neither look."""
    for slot, arrows in grey_found.items():
        code = codes.get(slot, "")
        if slot in unreadable or (code and max(arrows, default=0) < len(code)):
            continue
        whole = grey_codes.get(slot)
        if whole is not None and whole.startswith(code):
            codes[slot] = whole
        elif code:
            del codes[slot]
            unreadable.add(slot)


@dataclass(frozen=True)
class _Blobs:
    """The connected blobs of a mask of arrow-bright pixels, and the direction of each blob
    shaped like an arrow glyph (wherever it is)."""

    labels: np.ndarray
    stats: np.ndarray
    directions: dict[int, str]

    def arrow_tops(self, scale: float) -> list[float]:
        """The top of every arrow-shaped blob that sits on the arrow grid across (at a valid
        position in a Code), in pixels at 4K. A line still sliding in is off that grid."""
        tops = []
        for label in self.directions:
            x, y = int(self.stats[label, cv2.CC_STAT_LEFT]), int(self.stats[label, cv2.CC_STAT_TOP])
            arrow_pos = (x / scale - FIRST_ARROW_LEFT) / ARROW_PITCH
            if round(arrow_pos) >= 0 and abs(arrow_pos - round(arrow_pos)) <= 0.15:
                tops.append(y / scale)
        return tops


def _blobs(mask: np.ndarray, scale: float) -> _Blobs:
    _, labels, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    size = ARROW_SIZE * scale
    directions = {}
    for label in range(1, len(stats)):
        x, y, w, h, _area = (int(v) for v in stats[label])
        if not (0.8 * size <= w <= 1.25 * size and 0.8 * size <= h <= 1.25 * size):
            continue  # far too big or small for an arrow; _direction would refuse it too
        direction = _direction(labels[y : y + h, x : x + w] == label, scale)
        if direction is not None:
            directions[label] = direction
    return _Blobs(labels, stats, directions)


def _slot_pitch(arrow_tops: list[float]) -> float:
    """The spacing of the menu's rows that puts the most arrows on a Slot's line, fitted to
    them. Slot 1's line is fixed, so only arrows below it say anything about the spacing. The
    usual spacing whenever it puts as many arrows on a line as any other: Icons are checked
    pixel-close, and a fit to arrow tops a pixel off would move the lower Icons off theirs."""
    below = np.array([top - FIRST_ARROW_TOP for top in arrow_tops if top - FIRST_ARROW_TOP > SLOT_PITCH_RANGE[0] / 2])

    def on_line(pitch: float) -> np.ndarray:
        rows = np.round(below / pitch)
        return (rows >= 1) & (rows < MAX_SLOTS) & (np.abs(below / pitch - rows) <= SLOT_LINE_TOLERANCE)

    if below.size == 0:
        return SLOT_PITCH
    usual = int(on_line(SLOT_PITCH).sum())
    best: tuple[int, float, float] | None = None  # (arrows on a line, -their distance off it, spacing)
    for pitch in np.arange(SLOT_PITCH_RANGE[0], SLOT_PITCH_RANGE[1] + SLOT_PITCH_STEP / 2, SLOT_PITCH_STEP):
        fits = on_line(pitch)
        rows = np.round(below / pitch)
        score = (int(fits.sum()), -float(np.abs(below - rows * pitch)[fits].sum()), float(pitch))
        if best is None or score[:2] > best[:2]:
            best = score
    assert best is not None
    if best[0] <= usual:
        return SLOT_PITCH
    # Refine: least squares over the arrows on a line, through Slot 1's line.
    fits = on_line(best[2])
    rows, below = np.round(below / best[2])[fits], below[fits]
    return float((rows * below).sum() / (rows * rows).sum())


def _read_codes(
    blobs: _Blobs, scale: float, pitch: float
) -> tuple[dict[int, str], set[int], dict[int, dict[int, str]], set[int]]:
    """The Codes and unreadable Slots in the blobs of a mask of arrow-bright pixels, on rows
    `pitch` apart (pixels at 4K), and every Slot on
    whose line an arrow was recognised at all (read, unreadable or partly entered), with
    the arrows found at valid positions on it: {arrow position: direction}. The last is
    the unreadable Slots whose arrows sit off the grid (a line still sliding in)."""
    labels, stats = blobs.labels, blobs.stats

    # slot -> {arrow position in the Code: direction}
    found: dict[int, dict[int, str]] = {}
    rejected: set[int] = set()
    is_arrow = np.zeros(len(stats), dtype=bool)
    for label in range(1, len(stats)):
        x, y, w, h, _area = (int(v) for v in stats[label])
        slot_pos = (y / scale - FIRST_ARROW_TOP) / pitch
        slot = round(slot_pos) + 1
        if not 1 <= slot <= MAX_SLOTS or abs(slot_pos - round(slot_pos)) > SLOT_LINE_TOLERANCE:
            continue  # not on a slot line; clutter wherever it crosses one
        direction = blobs.directions.get(label)
        if direction is None:
            continue  # clutter: a glow, a status text, bright scenery
        is_arrow[label] = True
        arrow_pos = (x / scale - FIRST_ARROW_LEFT) / ARROW_PITCH
        index = round(arrow_pos)
        if index < 0 or abs(arrow_pos - index) > 0.15:
            # An arrow left of the first position or off the grid means the
            # whole line is shifted (still sliding in), so the Slot can't be trusted.
            rejected.add(slot)
            continue
        found.setdefault(slot, {})[index] = direction

    # Bright pixels that are not arrows, ignoring specks. Judged pixel by pixel:
    # one blob of bright scenery can reach far across the menu without touching
    # an arrow line, or swallow the last arrows of a Code.
    is_clutter = ~is_arrow & (stats[:, cv2.CC_STAT_AREA] >= 20 * scale * scale)
    is_clutter[0] = False  # the dark background
    clutter = is_clutter[labels]

    codes = {}
    unreadable = set(rejected)
    for slot, arrows in sorted(found.items()):
        if slot in rejected:
            continue
        if _cluttered(clutter, slot, max(arrows) + 1, scale, pitch):
            # Some arrows recognised, but bright clutter on the line may hide
            # the rest of the Code: wait for a clean view.
            unreadable.add(slot)
            continue
        if sorted(arrows) != list(range(len(arrows))):
            continue  # a gap: the player has entered part of the Code by hand
        codes[slot] = "".join(arrows[i] for i in range(len(arrows)))

    return codes, unreadable, found | {slot: {} for slot in rejected if slot not in found}, rejected


def _menu_open(in_place: list[int]) -> bool:
    """An open menu is a column of Icons in their places. Rows that are still
    sliding in have no Icon in place yet, and a closed menu shows at most a few
    separate rows, as they come off cooldown. With a teammate down, a closed menu
    also keeps the Reinforce row (Slot 1) showing, with its Code."""
    run = longest = 0
    for slot in range(1, MAX_SLOTS + 1):
        run = run + 1 if slot in in_place else 0
        longest = max(longest, run)
    return longest >= ICONS_FOR_OPEN_MENU


def _icon_in_place(region: np.ndarray, slot: int, scale: float, pitch: float) -> bool:
    """Whether all four edges of the Icon square of this Slot, on rows `pitch` apart, are sharp."""
    top = round((ICON_TOP + (slot - 1) * pitch) * scale)
    left = round(ICON_LEFT * scale)
    size = round(ICON_SIZE * scale)
    near = max(1, round(scale))  # first pixel off the edge, either side
    band = max(3, round(3 * scale))
    inset = max(2, round(6 * scale))
    bottom, right = top + size, left + size
    if top - near - band < 0 or bottom + near + band > region.shape[0] or right + near + band > region.shape[1]:
        return False
    img = region[:, :, :3].astype(np.int16)

    def sharpness(inside: np.ndarray, outside: np.ndarray) -> tuple[bool, bool]:
        """Whether this edge is sharp along most of its length, and whether it is dotted."""
        along = np.abs(inside - outside).sum(axis=-1) > ICON_EDGE_CONTRAST
        share = along.mean()
        dashes = int((along[1:] & ~along[:-1]).sum()) + int(along[0])
        dotted = DOTTED_EDGE_SHARE[0] <= share <= DOTTED_EDGE_SHARE[1] and dashes >= DOTTED_EDGE_MIN_DASHES
        return share >= ICON_EDGE_SHARE, dotted

    across = slice(left + inset, right - inset)
    down = slice(top + inset, bottom - inset)
    edges = (
        (img[top + near : top + near + band, across], img[top - near - band : top - near, across], 0),
        (img[bottom - near - band : bottom - near, across], img[bottom + near : bottom + near + band, across], 0),
        (img[down, left + near : left + near + band], img[down, left - near - band : left - near], 1),
        (img[down, right - near - band : right - near], img[down, right + near : right + near + band], 1),
    )
    looks = [sharpness(a.mean(axis=e), b.mean(axis=e)) for a, b, e in edges]
    return all(sharp for sharp, _ in looks) or all(dotted for _, dotted in looks)


def _cluttered(clutter: np.ndarray, slot: int, length: int, scale: float, pitch: float) -> bool:
    """Whether clutter lies on the Slot's arrow line, from its first arrow to the
    position after `length` arrows. Clutter further right cannot hide part of the
    Code, which has no gaps; clutter left of it is Icons and key hints."""
    top = FIRST_ARROW_TOP + (slot - 1) * pitch
    left = FIRST_ARROW_LEFT
    right = FIRST_ARROW_LEFT + length * ARROW_PITCH + ARROW_SIZE
    rows = slice(round(top * scale), round((top + ARROW_SIZE) * scale))
    on_line = clutter[rows, round(left * scale) : round(right * scale)].sum()
    return on_line >= CLUTTER_PIXELS * scale * scale


def _direction(mask: np.ndarray, scale: float) -> str | None:
    """Classify a white blob as an arrow glyph pointing U, D, L or R, or None.

    A glyph is a triangle head on a rectangular stem. The stem's flat end fills
    about half of one bounding-box edge, while the other three edges hold only
    the tip and the two corners of the head.
    """
    h, w = mask.shape
    size = ARROW_SIZE * scale
    if not (0.8 * size <= w <= 1.25 * size and 0.8 * size <= h <= 1.25 * size):
        return None
    if not 0.38 <= mask.mean() <= 0.62:
        return None
    # Fullest line within a few pixels of each edge; the outermost line alone can
    # be lost to anti-aliasing.
    band = max(2, round(3 * scale))
    edges = {
        "D": mask[:band].mean(axis=1).max(),  # stem at the top, so it points down
        "U": mask[-band:].mean(axis=1).max(),
        "R": mask[:, :band].mean(axis=0).max(),
        "L": mask[:, -band:].mean(axis=0).max(),
    }
    direction = max(edges, key=edges.get)
    others = [v for k, v in edges.items() if k != direction]
    if not 0.3 <= edges[direction] <= 0.7 or max(others) > 0.25:
        return None
    return direction
