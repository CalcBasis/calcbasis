"""mechanical/M-6303 — links and centre distance of a chain drive."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Source, register

from ._drive import GEOMETRY, centre_distance, check_apart, exactly_one, length, positive, whole, wraps

CALC_ID = "mechanical/M-6303"

CHAIN = Source(
    title="Chain length counted in pitches",
    license_status="own_derivation",
    note="The chain is laid like a belt around circles with the circumference z·p. With the usual series for small angles "
    "this becomes X = 2·C/p + (z_1 + z_2)/2 + [(z_2 − z_1)/(2·π)]²·p/C, the formula found in chain catalogues.",
)


def _formula(v, ctx):
    pitch = v["pitch"]
    first = whole(CALC_ID, v["teeth_1"], "the number of teeth of wheel 1", 5)
    second = whole(CALC_ID, v["teeth_2"], "the number of teeth of wheel 2", 5)
    small, large = (pitch * z / math.pi for z in sorted((first, second)))
    if exactly_one(CALC_ID, v, "centre_distance", "links") == "links":
        links = whole(CALC_ID, v["links"], "the number of links", 5)
        wanted = float(links)
    else:
        check_apart(CALC_ID, small, large, v["centre_distance"])
        wanted = length(small, large, v["centre_distance"]) / pitch
        links = 2 * math.ceil(wanted / 2.0 - 1e-9)
    if links % 2:
        ctx.warn("odd_links", f"{links} links need a cranked link, which is weaker. Take an even number of links.")
    centre = centre_distance(CALC_ID, small, large, links * pitch)
    wrap = wraps(small, large, centre)[0]
    return {
        "links_result": float(links),
        "chain_length": links * pitch,
        "centre_distance_result": centre,
        "wrap_small": math.degrees(wrap),
        "teeth_in_mesh": float(math.floor(min(first, second) * wrap / (2.0 * math.pi) + 1e-9)),
        "speed_ratio": second / first,
        "centre_distance_in_pitches": centre / pitch,
        "links_exact": wanted,
    }


register(
    Calculation(
        id=CALC_ID,
        name="Chain links and centre distance",
        version="1.0.0",
        summary=(
            "Number of links of a chain around two wheels for a wanted centre distance, rounded up to an even number, and the "
            "exact centre distance for a number of links, with arc of contact and teeth in mesh."
        ),
        keywords=(
            "chain length",
            "number of links",
            "chain drive",
            "centre distance",
            "roller chain",
            "sprocket",
            "chain pitches",
            "链节数",
            "链条长度",
            "链传动",
            "中心距",
            "滚子链",
            "链轮",
        ),
        inputs=(
            positive("pitch", "Pitch of the chain.", "mm", "p"),
            positive("teeth_1", "Teeth of the driving wheel.", None, "z_1"),
            positive("teeth_2", "Teeth of the driven wheel.", None, "z_2"),
            positive("centre_distance", "Centre distance wanted. Give this or the links.", "mm", "C", required=False),
            positive("links", "Number of links of the chain.", None, "X", required=False),
        ),
        outputs=(
            Output("links_result", "Number of links.", "1", "X"),
            Output("chain_length", "Length of the chain.", "mm", "L"),
            Output("centre_distance_result", "Centre distance with a taut chain of this length.", "mm", "C"),
            Output("wrap_small", "Arc of contact on the small wheel.", "deg", "β"),
            Output("teeth_in_mesh", "Whole teeth in mesh on the small wheel.", "1", "z_e"),
            Output("speed_ratio", "Speed ratio.", "1", "i"),
            Output("centre_distance_in_pitches", "Centre distance in pitches.", "1", "C/p"),
            Output("links_exact", "Links before rounding.", "1", "X_0", intermediate=True),
        ),
        formulas=(
            "d_1 = p·z_1/π, d_2 = p·z_2/π",
            "sin γ = |d_2 − d_1|/(2·C), β = 180° − 2·γ",
            "X_0 = [2·C·cos γ + π·(d_1 + d_2)/2 + γ·|d_2 − d_1|]/p",
            "X = X_0 rounded up to an even number",
            "L = X·p",
        ),
        assumptions=(
            "Both spans are straight and taut.",
            "The wheel takes up one pitch of chain per tooth; that the chain runs as a polygon is left out.",
        ),
        limitations=(
            "Reduce the centre distance a little so that the slack span can sag; mechanical/M-6311 gives the sag.",
            "The wheels must not touch at their tips; see mechanical/M-6302 for the tip diameter.",
            "Two wheels only, without tensioner.",
        ),
        sources=(CHAIN, GEOMETRY),
        related=("mechanical/M-6302", "mechanical/M-6307", "mechanical/M-6311", "mechanical/M-6202"),
        formula=_formula,
    )
)
