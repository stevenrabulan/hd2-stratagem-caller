"""Read the Code a Terminal shows on its own screen.

The Code is a row of arrows drawn on the Terminal, at an angle and skew that depend on where the
player stands. Light grey arrows are directions not yet entered, yellow ones are entered. A pink
circle or the character's hand can lie across them.

How an arrow's direction is told under skew: every arrow is the same glyph (a triangle head on a
stem) seen through the same affine map, so for each arrow the reader finds the map that carries a
canonical right-pointing arrow onto it (matching the shape's moments, then searching the one angle
left over). That map says where the arrow's tip points, and which way the arrow's own "down" lies.
Compared with the line the arrows sit on, those two vectors say whether the arrow points along the
row (left or right) or across it (up or down), and which way.

The reader never returns a shortened Code. Anything it cannot account for (a gap in the row, a
bright stub where a next arrow should be, an arrow that does not fit the glyph, entered and not
entered arrows mixed in the wrong order) makes the Code unreadable.

The weapon's reticle sits at the centre of the area, over an arrow at most Terminals. Reticles differ
by weapon, so none is recognised: a small zone at the centre is treated as unknown (see ZONE_RADIUS).

A Terminal the player stands well back from shows arrows below the usual minimum size (see
FAR_ARROW_AREA): those are looked for only when no row of usual-sized arrows is found.

One case it cannot see: an end arrow hidden so completely that nothing of it shows.
"""

from dataclasses import dataclass
from enum import Enum

import cv2
import numpy as np

from .reader import REFERENCE_HEIGHT

# Geometry measured on a 3840x2160 capture (reader.REFERENCE_HEIGHT); everything scales with screen
# height. The player has the Terminal under the reticle, so its Code lies near the screen centre:
# on the fixtures the arrows' centres are within 300 px of it. The area is centred on the screen.
AREA_WIDTH = 1840
AREA_HEIGHT = 1040
# An arrow is about 60 to 95 px across and 1800 to 3300 px^2 on a 4K screen square on. Seen from the
# side, perspective makes the nearest arrows up to five times the area of the farthest (about 1100 to
# 5600 px^2 on a Terminal viewed from well off to one side), so the band is wide: how alike the
# arrows are is judged between neighbours (NEIGHBOUR_AREA), not against one size for the whole row.
ARROW_AREA = (1000, 6500)
ARROW_SIDE = (35, 130)
# A Terminal the player stands well back from shows arrows about 400 px^2 and 25 px across at 4K.
# Those limits are loose enough to let in the scraps of any busy picture, so they are used only when
# the ones above find no row at all.
FAR_ARROW_AREA = (250, ARROW_AREA[1])
FAR_ARROW_SIDE = (16, ARROW_SIDE[1])
# Small marks (squares, dots) overlap the glyph as well as 0.79 once whitened; small arrows measure
# 0.87 to 0.91. Seen from afar every arrow must match this well (MATCH_MIN, further down, is for the rest).
FAR_MATCH_MIN = 0.83
# Fewest arrows in a Code (a row shorter than this is something else on screen).
MIN_ARROWS = 3

# Arrow colours (BGR pixels): light grey up to pure white (not entered; grey measured 175 to 190,
# but the game can draw them near white, about 245), yellow or pale yellow while it fades (entered).
GREY_MIN = 140  # the dimmest channel of a grey arrow; there is no upper limit
GREY_SPREAD = 30  # the channels of grey differ by less than this
YELLOW_RED = 140
YELLOW_GREEN = 125
YELLOW_SPREAD = 40  # red and green differ by less than this
ENTERED_BLUE_BELOW = 40  # blue is at least this far under red and green in yellow (pale yellow: 60)
# The reader looks past the pink circle and markers. A white reticle counts as arrow-coloured, but
# its ring is too thin to survive as part of an arrow (see THIN_FEATURE).

# Lines and rings thinner than this many pixels are not part of an arrow.
THIN_FEATURE = 9

# The weapon's reticle sits at the centre of the area (the player aims at the Terminal), and what it
# looks like depends on the weapon: rings, dots, crosshairs, chevrons, in any colour. So the reader
# does not try to recognise it. Inside this radius of the centre it treats the picture as unknown:
# gaps in an arrow are joined up, the arrow's shape is fitted without looking there, and no
# bright thing there counts as a hidden arrow.
ZONE_RADIUS = 28
# A gap in an arrow narrower than this is joined across the zone. The narrow try is safe, the wide
# one (a dot as big as 32 px) can also join a neighbouring arrow when the reticle is near an arrow's
# edge, so it is only tried when the narrow one reads nothing.
ZONE_BRIDGES = (25, 45)

# The arrows lie on one line, at about even gaps.
ROW_OFF_LINE = 0.45  # of an arrow's width: how far its centre may lie off the line
# Arrows grow or shrink steadily along the row (perspective). Next to each other they differ by at
# most this factor (measured: 1.05 to 1.3 on the fixtures, steep angles included), however much the
# two ends of the row differ.
NEIGHBOUR_AREA = (0.6, 1.67)  # of the area of the arrow next to it
# Along the row the arrows' log areas lie on a line (measured: every arrow within 1.03 of it, 1.09
# where a reticle crosses one; one with a piece hidden by an arm 1.17). A row is read only if every
# arrow is within this factor of the line.
PROGRESSION_OFF = 1.13
# Small arrows only: further apart than this many of the row's smallest gaps, they are not one row.
RUN_BREAK = 5
NEIGHBOUR_REACH = 2.5  # of an arrow's side: how far away its neighbour's centre may lie
# The gaps between arrows grow or shrink steadily too, so each is judged against the one next to it
# (measured 1.0 to 1.15 on the fixtures; a hidden arrow in between makes it 2).
GAP_NEIGHBOUR = (0.7, 1.4)
MAX_TILT_DEGREES = 60  # the row's slope from horizontal
# A bright stub this near (in steps) to where the next arrow would be, at either end, is an arrow
# that something is in the way of.
STUB_NEAR = 0.6  # (0.8 would reach a light glowing beside the last arrow on the extraction fixture)
BETWEEN_NEAR = 0.8  # the same between arrows, across the row, in median steps
STUB_MIN_AREA = 0.05  # of the median arrow area, at the ends
# A hidden arrow's visible part still lies along the row; a fingertip beside it does not. How far
# off the line (in arrow widths) a stub may lie and still count as part of an arrow.
STUB_ACROSS = 0.75
BETWEEN_MIN_AREA = 0.15  # the same between arrows, where the reticle leaves scraps

# How well an arrow must match the glyph (overlap over union, ignoring pink and white pixels).
# Measured on the fixtures: 0.87 to 0.91 for a clear arrow, 0.78 for one the reticle partly covers.
MATCH_MIN = 0.7
# How much more along the row than across it the tip or the arrow's own "down" must lie.
DIRECTION_MARGIN = 0.15

# A bigger screen is looked at shrunk to this height: arrows are still about 35 px across, and a
# Reading costs a quarter as much at 4K.
WORKING_HEIGHT = 1080

CANONICAL = 40  # side of the canonical arrow's square, in pixels
_ANGLE_STEP = 8
_REFINE_STEP = 2


class CodeStatus(Enum):
    NONE = "no Code on screen"
    UNREADABLE = "a Code that cannot be read"
    READ = "a Code read in full"


@dataclass(frozen=True)
class CodeReading:
    """What one look at a Terminal's screen showed. `code` (U, D, L, R) and `entered` (how many of
    its directions are already entered) are set only when `status` is READ, and then the Code is
    whole. `why` says in words what was seen or what stood in the way."""

    status: CodeStatus
    code: str = ""
    entered: int = 0
    why: str = ""

    @property
    def remaining(self) -> str:
        """The directions still to be typed."""
        return self.code[self.entered :]


def code_area(monitor: dict) -> dict:
    """The screen region (in mss's terms) that read_terminal_code needs."""
    scale = monitor["height"] / REFERENCE_HEIGHT
    width, height = round(AREA_WIDTH * scale), round(AREA_HEIGHT * scale)
    return {
        "left": monitor["left"] + (monitor["width"] - width) // 2,
        "top": monitor["top"] + (monitor["height"] - height) // 2,
        "width": width,
        "height": height,
    }


def _canonical_arrow() -> np.ndarray:
    """A right-pointing arrow: a stem on the left, a triangle head on the right."""
    size = CANONICAL
    shape = np.zeros((size, size), np.uint8)
    half = size // 2
    cv2.fillPoly(shape, [np.array([(0, size // 4), (half, size // 4), (half, 3 * size // 4), (0, 3 * size // 4)])], 1)
    cv2.fillPoly(shape, [np.array([(half, 0), (size - 1, half), (half, size - 1)])], 1)
    return shape


def _moments(points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    centre = points.mean(axis=0)
    return centre, np.cov((points - centre).T)


def _matrix_power(cov: np.ndarray, power: float) -> np.ndarray:
    values, vectors = np.linalg.eigh(cov)
    return vectors @ np.diag(values**power) @ vectors.T


_ARROW = _canonical_arrow()
_ARROW_CENTRE, _ARROW_COV = _moments(np.argwhere(_ARROW)[:, ::-1].astype(float))
_ARROW_WHITENER = _matrix_power(_ARROW_COV, -0.5)


@dataclass(frozen=True)
class _Fit:
    """How well a blob matches the arrow, and the map that carries the arrow onto it."""

    score: float
    tip: np.ndarray  # image of the arrow's right-pointing direction
    down: np.ndarray  # image of the arrow's own downward direction


def _fit_arrow(blob: np.ndarray, ignore: np.ndarray) -> _Fit:
    """`blob` is the arrow's mask (cropped) and `ignore` marks pixels in the same crop to look past.
    Returns the best map found; its score is what overlap that map gives."""
    points = np.argwhere(blob)[:, ::-1].astype(float)
    centre, cov = _moments(points)
    root = _matrix_power(cov, 0.5)
    both = np.dstack([blob, ignore]).astype(np.float32)  # warped together: the arrow and what to look past
    template = _ARROW.astype(bool)

    def overlap(degrees: float) -> tuple[float, np.ndarray]:
        turn = np.radians(degrees)
        rotation = np.array([[np.cos(turn), -np.sin(turn)], [np.sin(turn), np.cos(turn)]])
        # blob point = centre + a @ (canonical point - canonical centre). With the canonical arrow
        # and the blob both whitened (same second moments), only a rotation is left to find.
        a = root @ rotation @ _ARROW_WHITENER
        shift = centre - a @ _ARROW_CENTRE
        matrix = np.hstack([a, shift[:, None]]).astype(np.float32)
        size = (CANONICAL, CANONICAL)
        flags = cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP
        warped = cv2.warpAffine(both, matrix, size, flags=flags) > 0.5
        valid = ~warped[:, :, 1]
        seen = warped[:, :, 0]
        union = np.count_nonzero((seen | template) & valid)
        return (np.count_nonzero(seen & template & valid) / union if union else 0.0), a

    best_score, best_degrees = -1.0, 0.0
    for degrees in np.arange(0, 360, _ANGLE_STEP):
        score, _ = overlap(degrees)
        if score > best_score:
            best_score, best_degrees = score, degrees
    for degrees in np.arange(best_degrees - _ANGLE_STEP, best_degrees + _ANGLE_STEP + 0.01, _REFINE_STEP):
        score, _ = overlap(degrees)
        if score > best_score:
            best_score, best_degrees = score, degrees
    score, a = overlap(best_degrees)
    return _Fit(score, a[:, 0].copy(), a[:, 1].copy())


@dataclass(frozen=True)
class _Blob:
    width: int
    height: int
    area: int
    centre: np.ndarray  # (x, y) in the region
    origin: tuple[int, int]  # (x, y) of the corner of the crop below
    mask: np.ndarray  # cropped to the blob's box, with a margin
    ignore: np.ndarray  # pixels in that crop to look past
    entered: bool


def _masks(region: np.ndarray, scale: float) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Which pixels are arrow-coloured, the same without thin features, which are yellow, and which
    to look past."""
    blue, green, red = (region[:, :, i].astype(np.int16) for i in range(3))
    lowest = np.minimum(np.minimum(blue, green), red)
    highest = np.maximum(np.maximum(blue, green), red)
    grey = (lowest >= GREY_MIN) & (highest - lowest <= GREY_SPREAD)
    yellow = (
        (red >= YELLOW_RED)
        & (green >= YELLOW_GREEN)
        & (np.abs(red - green) <= YELLOW_SPREAD)
        & (blue <= np.minimum(red, green) - ENTERED_BLUE_BELOW)
    )
    pink = (red >= 160) & (green * 2 <= red) & (blue * 7 >= red)
    ignore = cv2.dilate(pink.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    coloured = grey | yellow
    # The reticle's pale ring and the letters and lines of the Terminal's screen are thin, an arrow is
    # not: open them away, then give back the pixels around what is left (an arrow's sharp tip).
    thin = max(3, round(THIN_FEATURE * scale)) | 1
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (thin, thin))
    opened = cv2.morphologyEx(coloured.astype(np.uint8), cv2.MORPH_OPEN, kernel)
    body = cv2.dilate(opened, kernel).astype(bool) & coloured
    return coloured, body, yellow, ignore


def _join_across_zone(body: np.ndarray, ignore: np.ndarray, scale: float, bridge: int):
    """`body` with the gaps narrower than `bridge` (at 4K) joined inside the centre zone, where the
    reticle cuts an arrow into pieces; `ignore` extended over the zone's pixels that are still not
    arrow."""
    height, width = body.shape
    radius = max(1, round(ZONE_RADIUS * scale))
    size = max(3, round(bridge * scale)) | 1
    zone = np.zeros(body.shape, np.uint8)
    cv2.circle(zone, (width // 2, height // 2), radius, 1, -1)
    zone = zone.astype(bool)
    # Closing the whole image is wasted work: only the zone and what is within reach of it matters.
    reach = radius + size
    top, bottom = max(height // 2 - reach, 0), min(height // 2 + reach + 1, height)
    left, right = max(width // 2 - reach, 0), min(width // 2 + reach + 1, width)
    joined = body.copy()
    closed = cv2.morphologyEx(
        body[top:bottom, left:right].astype(np.uint8),
        cv2.MORPH_CLOSE,
        cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (size, size)),
    ).astype(bool)
    joined[top:bottom, left:right] |= closed & zone[top:bottom, left:right]
    return joined, ignore | (zone & ~joined)


def _components(mask: np.ndarray, yellow: np.ndarray, ignore: np.ndarray) -> list[_Blob]:
    count, labels, stats, centres = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)
    blobs = []
    for label in range(1, count):
        x, y, width, height, area = (int(v) for v in stats[label])
        left, top = max(x - 6, 0), max(y - 6, 0)
        right, bottom = min(x + width + 6, mask.shape[1]), min(y + height + 6, mask.shape[0])
        mine = labels[top:bottom, left:right] == label
        blobs.append(
            _Blob(
                width=width, height=height, area=area, centre=centres[label],
                origin=(left, top), mask=mine, ignore=ignore[top:bottom, left:right],
                entered=float(yellow[top:bottom, left:right][mine].mean()) > 0.5,
            )
        )
    return blobs


def _with_a_like_neighbour(candidates: list[_Blob]) -> list[_Blob]:
    """The candidates with another one close by whose area is within NEIGHBOUR_AREA of theirs. A scrap
    or a smudge has no such partner; an arrow has its neighbour in the row, whatever the angle."""
    kept = []
    for blob in candidates:
        reach = NEIGHBOUR_REACH * max(blob.width, blob.height)
        if any(
            other is not blob
            and np.hypot(*(other.centre - blob.centre)) <= reach
            and NEIGHBOUR_AREA[0] <= other.area / blob.area <= NEIGHBOUR_AREA[1]
            for other in candidates
        ):
            kept.append(blob)
    return kept


def _breaks_the_progression(row: list[_Blob], shape: tuple[int, int], scale: float) -> int | None:
    """The number of the first arrow (counting from 1, along the row) whose size is off the steady
    growth the rest follow, or None. Perspective scales the arrows by a steady factor from one end of
    the row to the other, so their log areas lie on a line; an arrow with a piece hidden (an arm, a
    hand) falls off it. An arrow touching the centre zone is left out: whatever the reticle adds or
    hides there, its area is not to be trusted."""
    height, width = shape
    radius = max(1, round(ZONE_RADIUS * scale))
    judged = []
    for number, blob in enumerate(row, 1):
        top, left = blob.origin[1], blob.origin[0]
        rows, cols = np.nonzero(blob.mask)
        near = np.hypot(cols + left - width // 2, rows + top - height // 2).min()
        if near > radius:
            judged.append(number - 1)
    if len(judged) < MIN_ARROWS:
        return None
    index = np.array(judged)
    logs = np.log([row[i].area for i in judged])
    off = np.abs(logs - np.polyval(np.polyfit(index, logs, 1), index))
    bad = np.flatnonzero(off > np.log(PROGRESSION_OFF))
    return int(index[bad[0]]) + 1 if len(bad) else None


def _row_of_arrows(candidates: list[_Blob]) -> list[_Blob]:
    """The candidates that lie on one line, the most of them; when several lines tie, the one with
    the biggest total area. Empty if none have three on a line."""
    if len(candidates) < MIN_ARROWS:
        return []
    centres = np.array([c.centre for c in candidates])
    side = float(np.median([max(c.width, c.height) for c in candidates]))
    best: list[int] = []
    areas = np.array([c.area for c in candidates])
    for i in range(len(candidates)):
        for j in range(i + 1, len(candidates)):
            along = centres[j] - centres[i]
            length = np.hypot(*along)
            if length < side * 0.6:
                continue
            normal = np.array([-along[1], along[0]]) / length
            off_line = np.abs((centres - centres[i]) @ normal)
            members = [k for k in range(len(candidates)) if off_line[k] <= ROW_OFF_LINE * side]
            if (len(members), areas[members].sum()) > (len(best), areas[best].sum()):
                best = members
    return [candidates[k] for k in best] if len(best) >= MIN_ARROWS else []


def _one_run(row: list[_Blob]) -> list[_Blob]:
    """The arrows of `row` that sit together: a small bright thing far down the same line (a spark, a
    mark on the HUD) is not part of the Code. The row is split wherever the gap is more than RUN_BREAK
    times its smallest gap; the longest run is kept (the biggest total area on a tie). Used only for
    small arrows, where such things are as big as the arrows themselves."""
    if len(row) < MIN_ARROWS:
        return row
    centres = np.array([b.centre for b in row])
    line = np.linalg.svd(centres - centres.mean(axis=0))[2][0]
    ordered = sorted(row, key=lambda b: float(b.centre @ line))
    along = np.array([b.centre @ line for b in ordered])
    gaps = np.diff(along)
    runs, run = [], [ordered[0]]
    for gap, blob in zip(gaps, ordered[1:]):
        if gap > RUN_BREAK * gaps.min():
            runs.append(run)
            run = []
        run.append(blob)
    runs.append(run)
    return max(runs, key=lambda r: (len(r), sum(b.area for b in r)))


def read_terminal_code(region: np.ndarray, screen_height: int = REFERENCE_HEIGHT) -> CodeReading:
    """Read the Code on the Terminal in `region` (BGR, the area code_area gives)."""
    if region.ndim != 3 or region.shape[2] < 3:
        raise ValueError(f"region must be a colour image (height, width, 3 or more channels), not shape {region.shape}")
    if min(region.shape[:2]) < ARROW_SIDE[1] * screen_height / REFERENCE_HEIGHT:
        raise ValueError(
            f"region {region.shape[1]}x{region.shape[0]} is too small to hold an arrow at screen height {screen_height}"
        )
    if screen_height > WORKING_HEIGHT:
        shrink = WORKING_HEIGHT / screen_height
        region = cv2.resize(region, None, fx=shrink, fy=shrink, interpolation=cv2.INTER_AREA)
        screen_height = WORKING_HEIGHT
    scale = screen_height / REFERENCE_HEIGHT
    coloured, body, yellow, ignore = _masks(region[:, :, :3], scale)
    best, tried = None, None
    for bridge in ZONE_BRIDGES:
        joined, looked_past = _join_across_zone(body, ignore, scale, bridge)
        if tried is not None and np.array_equal(joined, tried):
            continue  # the wider join changed nothing: reading again would say the same
        tried = joined
        reading = _read_row(coloured, joined, yellow, looked_past, scale)
        if reading.status is CodeStatus.READ:
            return reading
        if best is None or (best.status is CodeStatus.NONE and reading.status is CodeStatus.UNREADABLE):
            best = reading
    return best


def _candidates(arrows: list[_Blob], areas: tuple[int, int], sides: tuple[int, int], scale: float) -> list[_Blob]:
    return [
        b
        for b in arrows
        if areas[0] * scale**2 <= b.area <= areas[1] * scale**2
        and sides[0] * scale <= b.width <= sides[1] * scale
        and sides[0] * scale <= b.height <= sides[1] * scale
    ]


def _find_row(arrows: list[_Blob], scale: float) -> tuple[list[_Blob], dict[int, _Fit]]:
    """The row of arrows among `arrows`, or empty, and the glyph fits worked out on the way (by id).
    Arrows of the usual size are tried first; only if they make no row is a Code seen from afar looked
    for, since small bright things are far more common than that."""
    row = _row_of_arrows(_with_a_like_neighbour(_candidates(arrows, ARROW_AREA, ARROW_SIDE, scale)))
    if row:
        return row, {}
    candidates = _candidates(arrows, FAR_ARROW_AREA, FAR_ARROW_SIDE, scale)
    row = _one_run(_row_of_arrows(_with_a_like_neighbour(candidates)))
    # Small bright things in a row (the digits of a timer, a line of text) are far more common than
    # a Code seen from afar: here every one must look like an arrow.
    fits = {id(b): _fit_arrow(b.mask, b.ignore) for b in row}
    if len(row) < MIN_ARROWS or any(fit.score < FAR_MATCH_MIN for fit in fits.values()):
        return [], {}
    return row, fits


def _read_row(coloured, body, yellow, ignore, scale: float) -> CodeReading:
    """Read the Code from the masks of one look, with gaps at the centre joined as `body` has them."""
    arrows = _components(body, yellow, ignore)
    row, fits = _find_row(arrows, scale)
    if not row:
        return CodeReading(CodeStatus.NONE, why="no row of arrows")

    centres = np.array([b.centre for b in row])
    line = np.linalg.svd(centres - centres.mean(axis=0))[2][0]
    if line[0] < 0:
        line = -line
    tilt = np.degrees(np.arctan2(line[1], line[0]))
    if abs(tilt) > MAX_TILT_DEGREES:
        return CodeReading(CodeStatus.UNREADABLE, why=f"the row of arrows lies {tilt:.0f} degrees from horizontal")
    row = sorted(row, key=lambda b: float(b.centre @ line))
    broken = _breaks_the_progression(row, coloured.shape, scale)
    if broken is not None:
        return CodeReading(CodeStatus.UNREADABLE, why=f"arrow {broken} is out of step in size, it may be partly hidden")
    steps = np.diff(np.array([b.centre @ line for b in row]))
    if not all(GAP_NEIGHBOUR[0] <= after / before <= GAP_NEIGHBOUR[1] for before, after in zip(steps, steps[1:])):
        return CodeReading(CodeStatus.UNREADABLE, why="the arrows are unevenly spaced, one may be hidden")

    blocked = _what_hides_an_arrow(row, line, steps, coloured, body, yellow, ignore)
    if blocked is not None:
        return CodeReading(CodeStatus.UNREADABLE, why=blocked)

    letters = []
    for number, blob in enumerate(row, 1):
        fit = fits.get(id(blob)) or _fit_arrow(blob.mask, blob.ignore)
        if fit.score < MATCH_MIN:
            return CodeReading(CodeStatus.UNREADABLE, why=f"arrow {number} does not look like an arrow ({fit.score:.2f})")
        letter = _direction(fit, line)
        if letter is None:
            return CodeReading(CodeStatus.UNREADABLE, why=f"arrow {number} points no clear way")
        letters.append(letter)

    states = [b.entered for b in row]
    entered = sum(states)
    if states != [True] * entered + [False] * (len(row) - entered):
        return CodeReading(CodeStatus.UNREADABLE, why="entered and not entered arrows are not in order")
    return CodeReading(CodeStatus.READ, "".join(letters), entered, why=f"{len(row)} arrows")


def _what_hides_an_arrow(
    row: list[_Blob], line: np.ndarray, steps: np.ndarray, coloured, body, yellow, ignore
) -> str | None:
    """Why the Code may be longer than the row, or have an arrow missing from it, or None. A bright
    stub where the next arrow would be, at either end, is an arrow something is in the way of; so is
    a bright thing between the arrows that is not one of them; so is the area ending there."""
    typical = float(np.median([b.area for b in row]))
    side = float(np.median([max(b.width, b.height) for b in row]))
    height, width = coloured.shape
    taken = np.zeros(coloured.shape, bool)
    for b in row:
        left, top = b.origin
        taken[top : top + b.mask.shape[0], left : left + b.mask.shape[1]] |= b.mask
    taken = cv2.dilate(taken.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    # What is left of the bright pixels once the row's own arrows are taken away. The ends look at
    # every bright pixel (a hand leaves a thin sliver); between the arrows thin things are not
    # looked at (the reticle's pale ring lies there).
    at_the_ends = [b for b in _components(coloured & ~taken, yellow, ignore) if b.area >= STUB_MIN_AREA * typical]
    between = [b for b in _components(body & ~taken, yellow, ignore) if b.area >= BETWEEN_MIN_AREA * typical]

    normal = np.array([-line[1], line[0]])
    middle = float(np.median(steps))
    # Where a hidden arrow would be: one step on from the end arrow, the step the row ends with.
    ends = ((row[0], -1, steps[0], "before the first arrow"), (row[-1], 1, steps[-1], "after the last arrow"))
    for end, direction, gap, where in ends:
        expected = end.centre + direction * gap * line
        if not (side / 2 <= expected[0] <= width - side / 2 and side / 2 <= expected[1] <= height - side / 2):
            return "the Code runs to the edge of the area looked at"
        if any(
            np.hypot(*(stub.centre - expected)) <= STUB_NEAR * gap
            and abs((stub.centre - expected) @ normal) <= STUB_ACROSS * side
            for stub in at_the_ends
        ):
            return f"something bright {where}, an arrow may be hidden"
    first, last = row[0].centre, row[-1].centre
    for stub in between:
        along, across = (stub.centre - first) @ line, (stub.centre - first) @ normal
        if 0 <= along <= (last - first) @ line and abs(across) <= BETWEEN_NEAR * middle:
            return "something bright between the arrows, an arrow may be hidden"
    return None


def _direction(fit: _Fit, line: np.ndarray) -> str | None:
    """U, D, L or R for an arrow whose tip and own "down" are the vectors in `fit`, on a row of
    arrows along `line` (unit, pointing right)."""
    along_tip = float(fit.tip @ line) / np.hypot(*fit.tip)
    along_down = float(fit.down @ line) / np.hypot(*fit.down)
    if abs(abs(along_tip) - abs(along_down)) < DIRECTION_MARGIN:
        return None
    if abs(along_tip) > abs(along_down):
        return "R" if along_tip > 0 else "L"
    return "U" if along_down > 0 else "D"
