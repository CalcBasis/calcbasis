"""mechanical/L-1213 — live loads on railings and balustrades, GB 55001-2021 4.2.14 and EN 1991-1-1 Table 6.12."""

from __future__ import annotations

from calcbasis import Calculation, Output, Param, register

from ._gb_live_sources import en1991_1_1, gb55001

CALC_ID = "mechanical/L-1213"
RAIL = {  # horizontal kN/m, vertical kN/m (None: not specified)
    "residential_office": (1.0, None),
    "public_assembly": (1.0, 1.2),
    "school": (1.5, 1.2),
}
EN_RAIL = {  # EN 1991-1-1 Table 6.12: recommended value and range, kN/m
    "en_a_b_c1": (0.5, 0.2, 1.0),
    "en_c2_c3_c4_d": (1.0, 0.8, 1.0),
    "en_c5": (3.0, 3.0, 5.0),
    "en_e": (2.0, 0.8, 2.0),
}


def _formula(v, ctx):
    if v["building_use"] in EN_RAIL:
        h, low, high = EN_RAIL[v["building_use"]]
        vert = None
        out = {"horizontal_load": h, "range_minimum": low, "range_maximum": high}
        ctx.warn("national_annex", "Recommended value of EN 1991-1-1; the National Annex may set another in the range.")
        if v["railing_height"] is not None and v["railing_height"] > 1.2:
            ctx.warn(
                "above_1_20_m", "EN 1991-1-1 applies the load at the height of the rail, but not higher than 1.20 m."
            )
    else:
        h, vert = RAIL[v["building_use"]]
        out = {
            "horizontal_load": h,
            "combination_factor": 0.7,
            "frequent_factor": 0.5,
            "quasi_permanent_factor": 0.0,
        }
    if vert is not None:
        out["vertical_load"] = vert
        ctx.warn("separately", "Horizontal and vertical railing loads are applied separately, not together.")
    if v["post_spacing"] is not None:
        out["post_horizontal_force"] = h * v["post_spacing"]
        if v["railing_height"] is not None:
            arm = v["railing_height"]
            if v["building_use"] in EN_RAIL:
                arm = min(arm, 1.2)
            out["post_base_moment"] = h * v["post_spacing"] * arm
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Railing and balustrade live loads (GB 55001, EN 1991-1-1)",
        version="1.1.0",
        summary=(
            "Horizontal load at the top of railings on stairs, stands, balconies and accessible roofs (1.0 kN/m, "
            "1.5 kN/m at primary and secondary schools) and the 1.2 kN/m vertical load for public and school "
            "buildings, applied separately (GB 55001-2021 4.2.14), or the line load of EN 1991-1-1 Table 6.12 by category of use, with "
            "the force and moment on a post."
        ),
        keywords=(
            "GB 55001",
            "EN 1991-1-1",
            "parapet load",
            "railing load",
            "balustrade",
            "guardrail",
            "栏杆荷载",
            "栏杆水平荷载",
            "护栏",
            "阳台栏杆",
            "活荷载",
        ),  # fmt: skip
        inputs=(
            Param(
                "building_use",
                "residential_office (homes, dormitories, offices, hotels, hospitals, "
                "nurseries), public_assembly (canteens, theatres, cinemas, stations, halls, exhibitions, "
                "stadiums) or school (primary and secondary schools) for GB 55001; en_ choices are the "
                "categories of use of EN 1991-1-1.",
                kind="choice",
                choices=(*RAIL, *EN_RAIL),
            ),  # fmt: skip
            Param("post_spacing", "Spacing of railing posts.", unit="m", symbol="s", required=False, hard_min=0.0),
            Param(
                "railing_height",
                "Height of the rail top above the post base.",
                unit="m",
                symbol="h",
                required=False,
                hard_min=0.0,
            ),  # fmt: skip
        ),
        outputs=(
            Output("horizontal_load", "Horizontal load at the rail top.", "kN/m", "q_h"),
            Output("vertical_load", "Vertical load on the rail (separate case).", "kN/m", "q_v"),
            Output("post_horizontal_force", "Horizontal force on one post.", "kN", "q_h s"),
            Output("post_base_moment", "Moment at the post base.", "kN·m", "q_h s h"),
            Output("combination_factor", "Combination value factor.", "1", "ψ_c"),
            Output("frequent_factor", "Frequent value factor.", "1", "ψ_f"),
            Output("quasi_permanent_factor", "Quasi-permanent value factor.", "1", "ψ_q"),
            Output("range_minimum", "EN 1991-1-1: lower end of the range for the National Annex.", "kN/m", "q_min"),
            Output("range_maximum", "EN 1991-1-1: upper end of the range for the National Annex.", "kN/m", "q_max"),
        ),
        formulas=(
            "q_h = 1.0 kN/m (1.5 at schools); q_v = 1.2 kN/m (public, schools), separately (GB 55001)",
            "EN 1991-1-1: q_h = 0.5 (A, B, C1), 1.0 (C2 to C4, D), 3.0 (C5), 2.0 kN/m (E)",
            "F_post = q_h s, M_post = q_h s h (EN 1991-1-1: h ≤ 1.2 m)",
        ),  # fmt: skip
        assumptions=("The post takes the rail load over one post spacing.",),
        limitations=(
            "ASCE 7 4.5 railing loads are not covered here.",
            "EN 1991-1-1: vehicle barriers of categories F and G follow Annex B; the value for category E is a minimum.",
        ),
        sources=(
            gb55001(
                "4.2.14, 4.2.15",
                "Homes, dormitories, offices, hotels, hospitals, nurseries: 1.0 kN/m horizontal at the top; "
                "canteens, theatres, cinemas, stations, halls, exhibitions, stadiums: 1.0 kN/m horizontal and "
                "1.2 kN/m vertical, separately; primary and secondary schools: 1.5 kN/m horizontal and 1.2 "
                "kN/m vertical, separately; ψc 0.7, ψf 0.5, ψq 0.",
            ),  # fmt: skip
            en1991_1_1(
                "6.4 and Table 6.12",
                "Recommended line loads 0.5, 1.0, 3.0 and 2.0 kN/m with ranges 0.2 to 1.0, 0.8 to 1.0, 3.0 to 5.0 and 0.8 to 2.0 kN/m, at the height of the rail but not above 1.20 m.",
            ),
        ),
        related=("mechanical/L-1212",),
        formula=_formula,
    )
)
