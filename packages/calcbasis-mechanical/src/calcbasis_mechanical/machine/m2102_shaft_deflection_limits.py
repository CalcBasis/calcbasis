"""mechanical/M-2102 — allowable misalignment, centre distance change and twist of a shaft at gears and bearings."""

from __future__ import annotations

from calcbasis import CalcError, Calculation, Output, Param, Source, register

from ._drive import positive
from ._strength import need, optional

CALC_ID = "mechanical/M-2102"
SHAFTS = Source(
    title="Loewenthal, S. H.: Design of Power-Transmitting Shafts (NASA Reference Publication 1123)",
    publisher="NASA, 1984",
    license_status="public_domain",
    section="Rigidity, pages 19 and 20, tables VIII and IX",
    url="https://ntrs.nasa.gov/api/citations/19840018973/downloads/19840018973.pdf",
    note="Read on 2026-12-23. Its tables come from older books and from the general experience of bearing makers.",
)
GEARS = {"commercial": 5.0, "precision": 3.0, "high_precision": 1.5, "ultra_precision": 1.0}
# mrad: lower and upper end of the range
BEARINGS = {
    "cylindrical_roller": (1.0, 1.0),
    "tapered_roller": (1.0, 1.0),
    "deep_groove_ball": (3.5, 4.7),
    "spherical": (8.7, 8.7),
}
TWIST_LENGTH = 3050.0


def _formula(v, ctx):
    diameter, length = v["shaft_diameter"], v["shaft_length"]
    use = {}
    twist = length / max(20.0 * diameter, TWIST_LENGTH)
    gear = GEARS[v["gear_quality"]]
    out = {"allowable_twist": twist, "allowable_gear_slope": gear}
    if v["bearing_type"] == "plain":
        need(CALC_ID, v, "a plain bearing", "bearing_clearance", "bearing_width")
        bearing = 1e3 * v["bearing_clearance"] / v["bearing_width"]
    else:
        if v["bearing_clearance"] is not None or v["bearing_width"] is not None:
            raise CalcError(
                "conflicting_inputs",
                f"{CALC_ID}: bearing_clearance and bearing_width belong to a plain bearing.",
                hint="Leave them out, or set bearing_type to plain.",
            )
        bearing, high = BEARINGS[v["bearing_type"]]
        if high > bearing:
            out["highest_bearing_slope"] = high
    out["allowable_bearing_slope"] = bearing
    if v["centre_distance"] is not None:
        by_distance = 0.02 * v["centre_distance"]
        out["centre_by_distance"] = by_distance
        out["allowable_centre_change"] = by_distance
        if v["module"] is not None:
            out["centre_by_depth"] = v["module"] / 2.0
            out["allowable_centre_change"] = min(by_distance, v["module"] / 2.0)
    elif v["module"] is not None or v["centre_change"] is not None:
        need(CALC_ID, v, "the limit of the centre distance", "centre_distance")
    for name, given, limit in (
        ("twist_utilisation", v["twist"], twist),
        ("gear_utilisation", v["gear_slope"], gear),
        ("bearing_utilisation", v["bearing_slope"], bearing),
        ("centre_utilisation", v["centre_change"], out.get("allowable_centre_change")),
    ):
        if given is not None:
            use[name] = given / limit
    out.update(use)
    if use:
        out["highest_utilisation"] = max(use.values())
        over = [name.split("_")[0] for name, value in use.items() if value > 1.0]
        if over:
            ctx.warn("limit_exceeded", f"Over the usual limit: {', '.join(over)}. Use a thicker or shorter shaft.")
    if v["bearing_type"] == "deep_groove_ball" and 1.0 < use.get("bearing_utilisation", 0.0) <= 4.7 / 3.5:
        ctx.warn("bearing_in_range", "The slope is inside the range of 3.5 to 4.7 mrad. Ask the maker of the bearing.")
    return out


def _angle(name: str, text: str, unit: str, symbol: str) -> Param:
    return Param(name, text, unit=unit, symbol=symbol, required=False, hard_min=0.0)


register(
    Calculation(
        id=CALC_ID,
        name="Allowable shaft deflection at gears and bearings",
        version="1.0.0",
        summary="Usual limits for the slope of a shaft at gears and bearings, for the change of the centre distance of gears and for "
        "the twist, and how far calculated values use them.",
        keywords=(
            "allowable shaft deflection",
            "permissible shaft slope",
            "shaft misalignment limit bearing",
            "shaft stiffness limits",
            "gear misalignment limit",
            "allowable angle of twist",
            "轴的许用挠度",
            "许用转角",
            "轴承处许用倾角",
            "许用扭转角",
            "轴的刚度校核",
        ),
        inputs=(
            positive("shaft_diameter", "Shaft diameter, for the twist.", "mm", "d"),
            positive("shaft_length", "Length over which the shaft twists.", "mm", "L"),
            Param(
                "gear_quality",
                "Quality of the gears on the shaft.",
                kind="choice",
                choices=tuple(GEARS),
                default="commercial",
                default_reason="ordinary industrial gears",
            ),
            Param(
                "bearing_type",
                "Bearing of the shaft.",
                kind="choice",
                choices=(*BEARINGS, "plain"),
                default="cylindrical_roller",
                default_reason="smallest limit of the rolling bearings",
            ),
            optional("bearing_clearance", "Diametral clearance of a plain bearing.", "mm", "s"),
            optional("bearing_width", "Width of a plain bearing.", "mm", "B"),
            optional("centre_distance", "Centre distance of the gears.", "mm", "a"),
            optional("module", "Module of spur or straight bevel gears.", "mm", "m"),
            _angle("gear_slope", "Calculated misalignment of the shafts at the gears.", "mrad", "θ_g"),
            _angle("bearing_slope", "Calculated slope of the shaft in the bearing.", "mrad", "θ_b"),
            _angle("centre_change", "Calculated change of the centre distance under load.", "mm", "Δa"),
            _angle("twist", "Calculated twist over the length.", "deg", "φ"),
        ),
        outputs=(
            Output("allowable_gear_slope", "Largest misalignment at the gears.", "mrad", "θ_g,p"),
            Output("allowable_bearing_slope", "Largest slope in the bearing.", "mrad", "θ_b,p"),
            Output("allowable_twist", "Largest twist over the length.", "deg", "φ_p"),
            Output("allowable_centre_change", "Largest change of the centre distance.", "mm", "Δa_p"),
            Output("highest_utilisation", "Highest of the given values over its limit.", "1", "u"),
            Output("gear_utilisation", "Misalignment at the gears over its limit.", "1", "u_g", True),
            Output("bearing_utilisation", "Slope in the bearing over its limit.", "1", "u_b", True),
            Output("centre_utilisation", "Change of the centre distance over its limit.", "1", "u_a", True),
            Output("twist_utilisation", "Twist over its limit.", "1", "u_φ", True),
            Output("highest_bearing_slope", "Upper end of the range for this bearing.", "mrad", "θ_b,h", True),
            Output("centre_by_distance", "2 % of the centre distance.", "mm", "Δa_1", True),
            Output("centre_by_depth", "A quarter of the working depth.", "mm", "Δa_2", True),
        ),
        formulas=(
            "θ_g,p = 5, 3, 1.5 or 1 mrad for commercial, precision, high precision and ultra precision gears",
            "θ_b,p = 1 mrad (cylindrical and tapered roller), 3.5 to 4.7 (deep-groove ball), 8.7 (spherical), s/B (plain bearing)",
            "Δa_p = min(0.02·a, h_w/4), with the working depth h_w = 2·m",
            "φ_p = 1°·L/max(20·d, 3.05 m)",
            "u = calculated value over limit",
        ),
        assumptions=(
            "Full-depth gear teeth, so the working depth is twice the module.",
            "The stricter of the two usual rules for the twist holds: 1° in 20 diameters or 1° in 3.05 m (10 ft).",
        ),
        limitations=(
            "These are rules of thumb for a first design. The effect of the deflection on the gears and bearings decides, and the "
            "limits of the bearing maker come first.",
            "Some makers of bevel gears of 152 to 381 mm diameter ask for no more than 0.076 mm of deflection at pinion or gear.",
            "It does not calculate the deflection. mechanical/M-2101 and mechanical/M-2103 do.",
        ),
        sources=(SHAFTS,),
        related=("mechanical/M-2101", "mechanical/M-2103", "mechanical/M-2115"),
        formula=_formula,
    )
)
