"""mechanical/G-7710 — thickness of a deflection track at the head of a stud wall, after TI 809-07."""

from __future__ import annotations

from math import radians, sqrt, tan

from calcbasis import Calculation, Output, Param, register

from ._strap_panel import strap_manual

CALC_ID = "mechanical/G-7710"
_POS = {"hard_min": 0.0, "hard_min_exclusive": True}


def _formula(v, ctx):
    gap = v["gap"]
    if v["track_system"] == "double":
        width = v["stud_spacing"]
    else:
        width = min(v["stud_spacing"], v["stud_flange"] + 2.0 * (gap + v["overlap"]) / tan(radians(30.0)))
    needed = sqrt(7.5338 * v["reaction"] * 1e3 * gap / (v["track_yield"] * width))
    out = {"needed_thickness": needed, "effective_width": width}
    if v["track_thickness"] is not None:
        t = v["track_thickness"]
        out["use"] = (needed / t) ** 2
        out["allowable_reaction"] = t**2 * v["track_yield"] * width / (7.5338 * gap) / 1e3
        if out["use"] > 1.0 + 1e-9:
            ctx.warn(
                "track_too_thin",
                "The track flange is too thin for the reaction. Use a thicker track, a smaller gap or a double track.",
            )
    if v["stud_thickness"] is not None:
        if needed < v["stud_thickness"]:
            out["needed_thickness"] = v["stud_thickness"]
            ctx.warn("stud_governs", "The track must be at least as thick as the stud, and this governs here.")
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Deflection track (slip track) of a steel stud wall: flange thickness for the wind reaction, TI 809-07",
        version="1.0.0",
        summary="Thickness of the top track that lets the floor above move while it still holds the studs against wind, for single and double tracks, with the effective width of the track flange.",
        keywords=(
            "slip track thickness steel stud",
            "deflection track gap wind reaction",
            "double track slip joint stud wall",
            "deep leg track flange bending",
            "滑动顶龙骨 厚度 轻钢隔墙",
            "天地龙骨 变形缝 翼缘 抗弯",
            "双层顶龙骨 风荷载 反力",
        ),
        inputs=(
            Param("reaction", "Service wind reaction at the head of one stud.", unit="kN", symbol="P", **_POS),
            Param(
                "gap",
                "Gap that the track must bridge, the movement of the floor with some reserve.",
                unit="mm",
                symbol="e",
                **_POS,
            ),
            Param(
                "track_system",
                "single: the stud ends in the track itself. double: an inner track holds the studs.",
                kind="choice",
                choices=("single", "double"),
            ),
            Param("stud_spacing", "Spacing of the studs.", unit="mm", symbol="s", **_POS),
            Param(
                "stud_flange",
                "Width of the stud flange.",
                unit="mm",
                symbol="W_s",
                default=41.3,
                default_reason="Common stud, 1 5/8 in.",
                **_POS,
            ),
            Param(
                "overlap",
                "Depth over which stud and track overlap below the gap.",
                unit="mm",
                symbol="D",
                default=31.75,
                default_reason="Manual, 1.25 in.",
                **_POS,
            ),
            Param("track_yield", "Yield strength of the track.", unit="MPa", symbol="F_y", **_POS),
            Param(
                "track_thickness",
                "Base metal thickness of a chosen track. Entered: it is checked.",
                unit="mm",
                symbol="t",
                required=False,
                **_POS,
            ),
            Param(
                "stud_thickness",
                "Base metal thickness of the studs. Entered: the track is made no thinner.",
                unit="mm",
                symbol="t_s",
                required=False,
                **_POS,
            ),
        ),
        outputs=(
            Output("needed_thickness", "Smallest base metal thickness of the track.", "mm", "t_r"),
            Output("effective_width", "Width of the track flange that carries one stud.", "mm", "b_e"),
            Output("use", "Reaction over the allowable one. At most 1.", "1", "η"),
            Output("allowable_reaction", "Allowable reaction of the chosen track.", "kN", "P_a"),
        ),
        formulas=(
            "single: b_e = min(s; W_s + 2·(e + D)/tan 30°)",
            "double: b_e = s",
            "t_r = √(7.5338·P·e/(F_y·b_e)) ≥ t_s",
            "P_a = t²·F_y·b_e/(7.5338·e); η = P/P_a",
        ),
        assumptions=(
            "The flange of the track bends like a cantilever over the gap.",
            "The studs do not stand at the end of the track.",
        ),
        limitations=(
            "For a single track, the width is limited here to the stud spacing. The manual does not say so.",
            "The factor 7.5338 works with service loads. Do not enter a factored reaction.",
            "The fasteners of the track to the structure need their own check. See G-7127 for driven pins.",
            "AISI S240 has other rules for this track.",
            "The document dates from 1998 and is marked as cancelled. Compare the result with the current code and the data of the maker.",
        ),
        sources=(strap_manual("Chapter 4, paragraph 4, equations 4-2 and 4-3, Figure 4-1, page 4-5"),),
        related=(
            "mechanical/G-7709",
            "mechanical/G-7125",
            "mechanical/G-7127",
        ),
        formula=_formula,
    )
)
