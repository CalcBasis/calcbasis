"""mechanical/C-1416 — Concrete cover and lowest strength of a footing (GB/T 50010, Eurocode 2, IS 456)."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, register

from ._codes import SCOPE_EN as SCOPE
from ._codes import en1992, is456
from ._concrete import gb50010
from ._gb import gb50007, not_negative, positive

CALC_ID = "mechanical/C-1416"

# environment: lowest grade, water-binder ratio, chloride in percent, cover of slabs and of beams in mm
_GB = {
    "one": (25.0, 0.60, 0.30, 15.0, 20.0),
    "two_a": (25.0, 0.55, 0.20, 20.0, 25.0),
    "two_b": (30.0, 0.50, 0.15, 25.0, 35.0),
    "three_a": (35.0, 0.45, 0.15, 30.0, 40.0),
    "three_b": (40.0, 0.40, 0.10, 40.0, 50.0),
}
# exposure class: column of Table 4.4N, lowest cylinder strength of Table E.1N, strength for the reduction in Table 4.3N
_EN = {
    "XC1": (1, 20.0, 30.0),
    "XC2": (2, 25.0, 35.0),
    "XC3": (2, 30.0, 35.0),
    "XC4": (3, 30.0, 40.0),
    "XD1": (4, 30.0, 40.0),
    "XS1": (4, 30.0, 40.0),
    "XD2": (5, 30.0, 40.0),
    "XS2": (5, 35.0, 45.0),
    "XD3": (6, 35.0, 45.0),
    "XS3": (6, 35.0, 45.0),
}
_COVER = (
    (10.0, 10.0, 10.0, 15.0, 20.0, 25.0, 30.0),
    (10.0, 10.0, 15.0, 20.0, 25.0, 30.0, 35.0),
    (10.0, 10.0, 20.0, 25.0, 30.0, 35.0, 40.0),
    (10.0, 15.0, 25.0, 30.0, 35.0, 40.0, 45.0),
    (15.0, 20.0, 30.0, 35.0, 40.0, 45.0, 50.0),
    (20.0, 25.0, 35.0, 40.0, 45.0, 50.0, 55.0),
)
# exposure: lowest cube strength, water-cement ratio, cement in kg/m3, cover in mm
_IS = {
    "mild": (20.0, 0.55, 300.0, 20.0),
    "moderate": (25.0, 0.50, 300.0, 30.0),
    "severe": (30.0, 0.45, 320.0, 45.0),
    "very_severe": (35.0, 0.45, 340.0, 50.0),
    "extreme": (40.0, 0.40, 360.0, 75.0),
}


def _gb(v, ctx, bar, strength):
    least, ratio, chloride, flat, long = _GB[v["exposure"]]
    many = v["service_life"] == "100"
    if many:
        if v["exposure"] == "one":
            least, chloride = 30.0, 0.06
        else:
            ctx.warn("long_life", "For 100 years outside environment one GB/T 50010, 3.5.6 asks for special measures.")
    used = least if strength is None else strength
    air = long if v["member"] in ("beam", "column") else flat
    air = (air + (5.0 if used <= 25.0 else 0.0)) * (1.4 if many else 1.0)
    cover = max(air, bar)
    if v["member"] == "footing":
        cover = max(cover, {"blinding": 40.0, "soil": 70.0, "formwork": 0.0}[v["surface"]])
    return {
        "cover": cover,
        "durability_cover": air,
        "minimum_strength": least,
        "water_ratio": ratio,
        "chloride": chloride,
    }


def _en(v, ctx, bar, strength):
    column, least, better = _EN[v["exposure"]]
    used = least if strength is None else strength
    group = 4 + (2 if v["service_life"] == "100" else 0) - (used >= better)
    group -= v["member"] in ("footing", "slab_or_wall") and v["slab_geometry"] == "yes"
    group -= v["quality_control"] == "special"
    group = min(max(group, 1), 6)
    air = _COVER[group - 1][column]
    bond = bar + (5.0 if v["aggregate_size"] > 32.0 else 0.0)
    cover = max(air, bond, 10.0) + v["deviation"]
    cover = max(cover, {"blinding": 40.0, "soil": 75.0, "formwork": 0.0}[v["surface"]])
    return {"cover": cover, "durability_cover": air, "minimum_strength": least, "structural_class": float(group)}


def _is(v, ctx, bar, strength):
    least, ratio, cement, air = _IS[v["exposure"]]
    used = least if strength is None else strength
    if (v["exposure"] == "mild" and bar <= 12.0) or (v["exposure"] in ("severe", "very_severe") and used >= 35.0):
        air -= 5.0
    cover = max(air, bar, {"footing": 50.0, "column": 40.0}.get(v["member"], 0.0))
    if v["surface"] == "soil":
        ctx.warn("cast_on_soil", "IS 456 has no larger cover for concrete cast straight on soil. Use a blinding layer.")
    return {
        "cover": cover,
        "durability_cover": air,
        "minimum_strength": least,
        "water_ratio": ratio,
        "cement_content": cement,
    }


_CODES = {"gb50010": (_GB, _gb), "en1992": (_EN, _en), "is456": (_IS, _is)}


def _formula(v, ctx):
    table, rule = _CODES[v["code"]]
    if v["exposure"] not in table:
        raise CalcError(
            "invalid_value",
            f"{CALC_ID}: {v['code']} has no exposure {v['exposure']}.",
            hint="It has " + ", ".join(table) + ".",
        )
    strength = v["concrete_strength"]
    result = rule(v, ctx, v["bar_diameter"], strength)
    if strength is not None and strength < result["minimum_strength"] * (1.0 - 1e-9):
        ctx.warn("concrete_too_weak", f"This exposure needs concrete of at least {result['minimum_strength']:.4g} MPa.")
    given = v["given_cover"]
    if given is not None:
        result["cover_reserve"] = given - result["cover"]
        if given < result["cover"] * (1.0 - 1e-9):
            ctx.warn("cover_too_small", f"The cover of {given:.4g} mm is below the needed {result['cover']:.4g} mm.")
    return result


register(
    Calculation(
        id=CALC_ID,
        name="Concrete cover and lowest strength of a footing (GB/T 50010, Eurocode 2, IS 456)",
        version="1.0.0",
        summary="Cover to the bars and the lowest concrete strength for the exposure of a footing or another member, to GB/T 50010, EN 1992-1-1 or IS 456.",
        keywords=(
            "concrete cover",
            "exposure class",
            "durability",
            "minimum concrete grade",
            "structural class",
            "Eurocode 2",
            "IS 456",
            "保护层厚度",
            "环境类别",
            "最低强度等级",
            "耐久性",
            "水胶比",
            "基础保护层",
        ),
        inputs=(
            Param(
                "code",
                "gb50010: GB/T 50010 with GB 50007. en1992: EN 1992-1-1. is456: IS 456.",
                kind="choice",
                choices=("gb50010", "en1992", "is456"),
            ),
            Param(
                "exposure",
                "Environment. one to three_b for GB/T 50010, XC1 to XS3 for EN 1992, mild to extreme for IS 456.",
                kind="choice",
                choices=(
                    "one",
                    "two_a",
                    "two_b",
                    "three_a",
                    "three_b",
                    "XC1",
                    "XC2",
                    "XC3",
                    "XC4",
                    "XD1",
                    "XD2",
                    "XD3",
                    "XS1",
                    "XS2",
                    "XS3",
                    "mild",
                    "moderate",
                    "severe",
                    "very_severe",
                    "extreme",
                ),
            ),
            Param(
                "member",
                "Kind of member.",
                kind="choice",
                choices=("footing", "slab_or_wall", "beam", "column"),
                default="footing",
                default_reason="this calculation belongs to foundations",
            ),
            Param(
                "surface",
                "What the concrete is cast against: a blinding layer, the bare soil, or formwork.",
                kind="choice",
                choices=("blinding", "soil", "formwork"),
                default="blinding",
                default_reason="a footing usually stands on a blinding layer",
            ),
            positive("bar_diameter", "Diameter of the bar next to the surface.", "mm", "φ"),
            positive(
                "concrete_strength",
                "Characteristic strength of the concrete: cubes for GB and IS, cylinders for EN. Without it the lowest strength counts.",
                "MPa",
                "f_ck",
                False,
            ),
            Param(
                "service_life",
                "Design life in years. IS 456 does not use it.",
                kind="choice",
                choices=("50", "100"),
                default="50",
                default_reason="the usual design life",
            ),
            Param(
                "slab_geometry",
                "EN 1992: does the construction leave the place of the bars unchanged, as in a slab?",
                kind="choice",
                choices=("no", "yes"),
                default="no",
                default_reason="the safe side",
            ),
            Param(
                "quality_control",
                "EN 1992: special quality control of the concrete?",
                kind="choice",
                choices=("normal", "special"),
                default="normal",
                default_reason="the safe side",
            ),
            Param(
                "aggregate_size",
                "Largest size of the aggregate, for EN 1992.",
                unit="mm",
                symbol="d_g",
                default=20.0,
                default_reason="a usual size",
                hard_min=0.0,
                hard_min_exclusive=True,
            ),
            Param(
                "deviation",
                "Allowance Δc_dev of EN 1992 for errors in placing the bars.",
                unit="mm",
                symbol="c_dev",
                default=10.0,
                default_reason="the value that EN 1992-1-1 recommends",
                hard_min=0.0,
            ),
            not_negative("given_cover", "Cover on the drawing, to check it.", "mm", "c_g", False),
        ),
        outputs=(
            Output("cover", "Cover that the drawing must show.", "mm", "c"),
            Output("durability_cover", "Cover for durability alone.", "mm", "c_dur"),
            Output("minimum_strength", "Lowest characteristic strength of the concrete.", "MPa", "f_min"),
            Output("water_ratio", "Largest water to cement (binder) ratio.", "1", "w_c"),
            Output("chloride", "Largest chloride content, of the binder.", "percent", "C_l"),
            Output("cement_content", "Least cement in the concrete.", "kg/m**3", "m_c"),
            Output("structural_class", "Structural class S1 to S6 of EN 1992.", "1", "S"),
            Output("cover_reserve", "Given cover less needed cover.", "mm", "c_r"),
        ),
        formulas=(
            "GB: c = max(c_dur, φ); footing at least 40 mm on blinding, 70 mm on soil",
            "GB: c_dur = table value, +5 mm up to C25, ·1.4 for 100 years",
            "EN: c = max(c_dur, φ, 10 mm) + c_dev; ≥ 40 mm on blinding, 75 mm on soil",
            "EN: φ + 5 mm if d_g > 32 mm; c_dur from Table 4.4N by exposure and S",
            "EN: S = 4, +2 for 100 years, −1 each: strength, slab, quality",
            "IS: c = max(c_dur, φ); footing ≥ 50 mm, column ≥ 40 mm",
            "c_r = c_g − c",
        ),
        assumptions=(
            "GB/T 50010 and IS 456 measure the cover to the outermost bar, stirrups included.",
            "Without a given strength the concrete has the lowest strength for the exposure.",
        ),
        limitations=(
            SCOPE,
            "Only for reinforced concrete without prestress. Fire can ask for more cover.",
            "GB/T 50010: environments four and five (sea water, chemicals) need GB/T 50476. In two_b and three_a, concrete with entrained air may be one grade lower.",
            "EN 1992: frost (XF) and chemical attack (XA) need EN 206 on top. The strengths are those of Annex E, which a National Annex may change.",
            "IS 456: sulphate in the soil needs Table 4 of the code on top.",
        ),
        sources=(
            gb50010("3.5.2 to 3.5.7, 8.2.1, Tables 3.5.3 and 8.2.1", "Environment, concrete and cover."),
            gb50007("8.2.1", "Cover of footings with and without a blinding layer."),
            en1992("4.4.1, Tables 4.3N and 4.4N, Table E.1N", "Cover, structural class and strength class."),
            is456("8.2.8, 26.4.2, Tables 5 and 16", "Exposure, lowest grade and nominal cover."),
        ),
        related=(
            "mechanical/C-4106",
            "mechanical/C-1411",
            "mechanical/C-1412",
            "mechanical/C-1413",
        ),
        formula=_formula,
    )
)
