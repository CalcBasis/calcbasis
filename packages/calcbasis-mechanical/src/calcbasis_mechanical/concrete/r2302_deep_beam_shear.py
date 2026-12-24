"""mechanical/R-2302 — Shear in deep and short beams (GB/T 50010)."""

from __future__ import annotations

import math

from calcbasis import CalcError, Calculation, Output, Param, register

from ..foundations._gb import positive
from ._beam import (
    CONCRETE,
    CONCRETE_GRADE,
    LOAD_KIND,
    SCOPE,
    STEEL,
    crushing,
    gb50010,
    need_together,
    stirrup_strength,
)

CALC_ID = "mechanical/R-2302"
LEAST = {"HPB300": (0.0020, 0.0025), "HRB400": (0.0015, 0.0020), "HRB500": (0.0015, 0.0015)}


def _formula(v, ctx):
    if v["effective_depth"] >= v["height"]:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: effective_depth must be below height.",
            hint="Take off the cover, the stirrup and half a bar.",
        )
    grade, b, h, h0 = v["concrete"], v["width"], v["height"], v["effective_depth"]
    real = v["span"] * 1000.0 / h
    if real >= 5.0:
        raise CalcError(
            "out_of_scope",
            f"{CALC_ID}: a span of {real:.4g} times the height is an ordinary beam.",
            hint="Use mechanical/R-2102.",
        )
    ratio = max(real, 2.0)
    fc, ft, ftk = CONCRETE[grade]
    fyv = stirrup_strength(v["bar_steel"])
    web = v["web_height"] if v["web_height"] is not None else h0
    if web > h0:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: web_height must not be above effective_depth.",
            hint="Leave it out for a rectangle.",
        )
    slim = (min(max(web / b, 4.0), 6.0) - 4.0) / 2.0
    limit = (10.0 - 3.0 * slim + ratio) / 60.0 * crushing(grade) * fc * b * h0
    result = {}
    if v["load_kind"] == "concentrated":
        if v["shear_span"] is None:
            raise CalcError(
                "missing_input",
                f"{CALC_ID}: load_kind concentrated needs shear_span.",
                hint="Distance from the point load to the support.",
            )
        slope = 0.25 if ratio <= 2.0 else min(max(v["shear_span"] / h0, 0.42 * ratio - 0.58), 0.92 * ratio - 1.58)
        result["shear_span_ratio"] = slope
        plain = 1.75 / (slope + 1.0) * ft * b * h0
    else:
        plain = 0.7 * (8.0 - ratio) / 3.0 * ft * b * h0

    def row(name):
        diameter, spacing = v[f"{name}_diameter"], v[f"{name}_spacing"]
        if need_together(
            CALC_ID,
            "Give both for this set of bars, or none.",
            **{f"{name}_diameter": diameter, f"{name}_spacing": spacing},
        ):
            return v["legs"] * math.pi * diameter**2 / 4.0 / spacing
        return 0.0

    upright, level = row("upright"), row("level")
    one, two = (ratio - 2.0) / 3.0 * fyv * upright * h0, (5.0 - ratio) / 6.0 * fyv * level * h0
    force = v["shear"] * 1000.0
    capacity = min(plain + one + two, limit)
    if force > limit * (1.0 + 1e-9):
        ctx.warn(
            "section_too_small",
            "The concrete crushes. More bars do not help; make the beam wider or use stronger concrete.",
        )
    elif force > capacity * (1.0 + 1e-9):
        ctx.warn("too_few_bars", "The bars of the web are not enough for this shear force.")
    if real < (2.0 if v["system"] == "simple" else 2.5):
        least = LEAST[v["bar_steel"]]
        extra = 0.0005 if v["system"] == "continuous" and v["load_kind"] == "concentrated" and real > 1.5 else 0.0
        if upright / b < (least[0] + extra) * (1.0 - 1e-9) or level / b < least[1] * (1.0 - 1e-9):
            ctx.warn(
                "least_web_bars",
                f"A deep beam needs at least {100.0 * (least[0] + extra):.2f} % upright and {100.0 * least[1]:.2f} % level bars (Table G.0.12).",
            )
        if b < 140.0:
            ctx.warn("thin_beam", "A deep beam should be at least 140 mm wide (G.0.7).")
    result.update(
        {
            "capacity": capacity / 1000.0,
            "utilization": 100.0 * force / capacity,
            "concrete_share": plain / 1000.0,
            "upright_share": one / 1000.0,
            "level_share": two / 1000.0,
            "section_limit": limit / 1000.0,
            "no_crack_shear": 0.5 * ftk * b * h0 / 1000.0,
            "span_ratio": real,
            "upright_ratio": 100.0 * upright / b,
            "level_ratio": 100.0 * level / b,
        }
    )
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Shear in deep and short beams (GB/T 50010)",
        version="1.0.0",
        summary="Shear strength of a deep or short concrete beam from the concrete, the upright and the level bars of its web, with the limit of the section and the shear force without sloping cracks, to GB/T 50010, Appendix G.",
        keywords=(
            "deep beam",
            "short beam",
            "shear strength",
            "web reinforcement",
            "horizontal bars",
            "transfer beam",
            "深梁",
            "深受弯构件",
            "受剪承载力",
            "水平分布钢筋",
            "竖向分布钢筋",
            "斜裂缝",
            "GB 50010",
        ),
        inputs=(
            positive("shear", "Design shear force.", "kN", "V"),
            positive("span", "Effective span.", "m", "l_0"),
            positive("width", "Width of the beam.", "mm", "b"),
            positive("height", "Height of the beam.", "mm", "h"),
            positive(
                "effective_depth", "Distance from the compressed edge to the centre of the tension bars.", "mm", "h_0"
            ),
            Param(
                "system",
                "Beam with one span or over several supports.",
                kind="choice",
                choices=("simple", "continuous"),
            ),
            CONCRETE_GRADE,
            *LOAD_KIND,
            Param(
                "bar_steel",
                "Grade of the web bars. At most 360 MPa count (4.2.3).",
                kind="choice",
                choices=tuple(STEEL),
                default="HRB400",
                default_reason="the usual grade",
            ),
            Param(
                "legs",
                "Number of bars across the width: 2 for one mesh on each side.",
                unit="1",
                symbol="n",
                default=2.0,
                default_reason="one mesh on each side",
                hard_min=1.0,
                hard_max=12.0,
            ),
            positive("upright_diameter", "Diameter of the upright bars.", "mm", "d_v", False),
            positive("upright_spacing", "Spacing of the upright bars along the beam.", "mm", "s_h", False),
            positive("level_diameter", "Diameter of the level bars.", "mm", "d_h", False),
            positive("level_spacing", "Spacing of the level bars over the height.", "mm", "s_v", False),
            positive(
                "web_height", "Height of the web, for T-sections (effective depth less the flange).", "mm", "h_w", False
            ),
        ),
        outputs=(
            Output("capacity", "Shear strength, not above the limit of the section.", "kN", "V_u"),
            Output("utilization", "Shear force over this strength.", "percent", "η"),
            Output("concrete_share", "Part of the concrete.", "kN", "V_c"),
            Output("upright_share", "Part of the upright bars. It is 0 up to a span of twice the height.", "kN", "V_v"),
            Output("level_share", "Part of the level bars.", "kN", "V_h"),
            Output("section_limit", "Largest shear force for this section.", "kN", "V_max"),
            Output(
                "no_crack_shear",
                "Shear force of the characteristic loads up to which no sloping crack is expected.",
                "kN",
                "V_k",
            ),
            Output("shear_span_ratio", "Shear span ratio that counts.", "1", "λ"),
            Output("span_ratio", "Span over height.", "1", "r_l"),
            Output("upright_ratio", "Upright bars over the area of the concrete.", "percent", "ρ_sv"),
            Output("level_ratio", "Level bars over the area of the concrete.", "percent", "ρ_sh"),
        ),
        formulas=(
            "V_u = min(V_c + V_v + V_h, V_max), η = V/V_u",
            "even load: V_c = 0.7·(8 − r)/3·f_t·b·h_0; point load: V_c = 1.75/(λ + 1)·f_t·b·h_0",
            "V_v = (r − 2)/3·f_yv·A_sv/s_h·h_0",
            "V_h = (5 − r)/6·f_yv·A_sh/s_v·h_0",
            "V_max = (10 + r)/60·β_c·f_c·b·h_0 for h_w/b ≤ 4, (7 + r)/60 for h_w/b ≥ 6, linear between",
            "r = max(r_l, 2), r_l = l_0/h",
            "λ = 0.25 for r ≤ 2, else a/h_0 between 0.42·r − 0.58 and 0.92·r − 1.58",
            "V_k = 0.5·f_tk·b·h_0",
            "ρ_sv = A_sv/(b·s_h), ρ_sh = A_sh/(b·s_v), A_sv = n·π·d_v²/4, A_sh = n·π·d_h²/4",
        ),
        assumptions=(
            "Level and upright bars stand on both faces and are tied together.",
            "The beam is loaded at its top and supported at its bottom.",
        ),
        limitations=(
            SCOPE,
            "Loads that hang at the bottom need hanger bars (G.0.11).",
            "The bearing pressure at the supports needs its own check (G.0.6).",
        ),
        sources=(
            gb50010(
                "Appendix G, G.0.3 to G.0.5",
                "Limit of the section, shear strength and the shear force without sloping cracks.",
            ),
            gb50010("Table G.0.12", "Least web bars of deep beams."),
        ),
        related=(
            "mechanical/R-2301",
            "mechanical/R-2102",
        ),
        formula=_formula,
    )
)
