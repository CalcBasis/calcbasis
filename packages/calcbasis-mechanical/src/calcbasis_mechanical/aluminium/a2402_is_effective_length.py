"""mechanical/A-2402 — effective length of struts and truss members (IS 8147:1976)."""

from __future__ import annotations

from calcbasis import Calculation, Output, register

from ._en1999 import EPS, choice, need, positive
from ._is8147 import IS_NOTE, is8147

CALC_ID = "mechanical/A-2402"
ENDS = {"both_fixed": 0.67, "one_fixed": 0.85, "pinned": 1.0, "sway_fixed": 1.0, "sway_partial": 1.5, "cantilever": 2.0}
TRUSS = {  # axis x, axis y, weak axis of an angle with one bolt, with two
    "web_n": (1.0, 1.0, 0.8, 0.7),
    "web_x": (0.5, 0.5, 0.45, 0.4),
    "web_diamond": (0.5, 1.0, 0.5, 0.45),
    "web_half": (0.5, 1.0, 0.5, 0.45),
    "web_k": (0.45, 0.5, 0.4, 0.35),
}


def _formula(v, ctx):
    length = v["length"]
    if v["member"] == "strut":
        factor = ENDS[need(v, "ends", "A single strut")]
        if v["battened"] == "yes":
            factor *= 1.1
        out = {"length_x": factor * length, "length_y": factor * length}
    else:
        if v["member"] == "chord":
            k = need(v, "panel_share", "A chord with inner panels")
            x, y, one, two = 1.0, k, (1.0 + 2.0 * k) / 3.0, (1.0 + 2.0 * k) / 3.0
        else:
            x, y, one, two = TRUSS[v["member"]]
        out = {"length_x": x * length, "length_y": y * length}
        out["length_z"] = (one if v["fasteners"] == "one" else two) * length
    slenderness = [
        out[f"length_{a}"] / v[f"radius_{a}"] for a in "xyz" if f"length_{a}" in out and v[f"radius_{a}"] is not None
    ]
    if slenderness:
        out["slenderness"] = max(slenderness)
        if out["slenderness"] > 180.0 * (1.0 + EPS):
            ctx.warn("too_slender", "The slenderness is above 180, the limit for struts.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Effective length of aluminium struts and truss members (IS 8147)",
        version="1.0.0",
        summary=(
            "Effective length of aluminium struts from their end conditions and of truss chords and web "
            "members for each axis, with the largest slenderness, by IS 8147."
        ),
        keywords=(
            "IS 8147 effective length strut table 6",
            "aluminium truss member effective length single angle",
            "effective length factor aluminium column 0.85 L",
            "铝合金 印标 计算长度 桁架",
            "铝合金 IS 8147 压杆 计算长度系数",
        ),
        inputs=(
            choice(
                "member",
                (
                    "strut for a single member. Truss members: chord (main panels divided on one side), web_n "
                    "(posts and diagonals of simple bracing), web_x (crossed diagonals), web_diamond (post of "
                    "diamond bracing), web_half (short diagonal that meets a post in the middle), web_k (post of "
                    "K-bracing)."
                ),
                "strut",
                "chord",
                "web_n",
                "web_x",
                "web_diamond",
                "web_half",
                "web_k",
            ),
            positive(
                "length",
                "Length between the supports; for a truss member the length L in table 7 of the code.",
                "mm",
                "L",
            ),
            choice(
                "ends",
                (
                    "Ends of a single strut: both_fixed, one_fixed (other pinned), pinned, sway_fixed (both held in "
                    "direction, one can move sideways), sway_partial (moving end partly held in direction), "
                    "cantilever."
                ),
                "both_fixed",
                "one_fixed",
                "pinned",
                "sway_fixed",
                "sway_partial",
                "cantilever",
                required=False,
            ),
            choice(
                "battened",
                "yes for a strut of two parts joined by battens.",
                "no",
                "yes",
                default="no",
                default_reason="Most struts have one part.",
            ),
            positive(
                "panel_share",
                "Length of the longest inner panel of the chord over L; from 0.5 to 1.",
                "1",
                "k",
                hard_min=0.5,
                hard_min_exclusive=False,
                hard_max=1.0,
                required=False,
            ),
            choice(
                "fasteners",
                "Bolts at each end of a single angle: one, or two_or_more.",
                "one",
                "two_or_more",
                default="one",
                default_reason="It gives the longer length.",
            ),
            positive(
                "radius_x",
                "Radius of gyration about axis x (buckling in the plane of the truss).",
                "mm",
                "r_x",
                required=False,
            ),
            positive(
                "radius_y",
                "Radius of gyration about axis y (parallel to the plane of the truss).",
                "mm",
                "r_y",
                required=False,
            ),
            positive("radius_z", "Smallest radius of gyration of a single angle.", "mm", "r_z", required=False),
        ),
        outputs=(
            Output("length_x", "Effective length for axis x.", "mm", "l_x"),
            Output("length_y", "Effective length for axis y.", "mm", "l_y"),
            Output("length_z", "Effective length for the weak axis of a single angle in a truss.", "mm", "l_z"),
            Output("slenderness", "Largest slenderness.", "1", "λ"),
        ),
        formulas=(
            "strut: l = K·L, K = 0.67 both fixed, 0.85 one fixed, 1.0 pinned",
            "strut that sways: K = 1.0 fixed, 1.5 partly held, 2.0 cantilever; battened: 1.1·K",
            "chord: l_x = L, l_y = k·L, l_z = (1 + 2·k)·L/3",
            "web N: L, L, 0.8·L or 0.7·L; web X: 0.5·L, 0.5·L, 0.45·L or 0.4·L",
            "web diamond, half: 0.5·L, L, 0.5·L or 0.45·L; web K: 0.45·L, 0.5·L, 0.4·L or 0.35·L",
            "λ = max(l/r)",
        ),
        assumptions=(
            ("In trusses x, y, z are the axes of table 7; the second value of l_z holds for two bolts or more."),
        ),
        limitations=(
            IS_NOTE,
            "The table assumes the usual tension and compression pattern of these trusses.",
            "The printed table leaves out the L in (1 + 2·k)/3; it is added here.",
        ),
        sources=(is8147("8.2.1, tables 6 and 7", "Effective length of struts."),),
        related=(
            "mechanical/A-2401",
            "mechanical/A-1010",
            "mechanical/A-2404",
        ),
        formula=_formula,
    )
)
