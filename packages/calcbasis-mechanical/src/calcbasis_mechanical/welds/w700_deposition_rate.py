"""mechanical/W-700 — deposition rate and bead size from wire feed speed and travel speed."""

from __future__ import annotations

import math

from calcbasis import Calculation, Output, Param, register

from ._group import OWN_GEOMETRY

CALC_ID = "mechanical/W-700"


def _formula(v, ctx):
    d = v["wire_diameter"]  # mm
    wfs = v["wire_feed_speed"] * 1000.0 / 60.0  # m/min → mm/s
    eta = v["deposition_efficiency"]
    rho = v["density"]  # kg/m³
    wire_area = math.pi * d**2 / 4.0  # mm²
    melt_volume = wire_area * wfs  # mm³/s
    melt_rate = melt_volume * 1.0e-9 * rho * 3600.0  # kg/h
    out = {
        "wire_area": wire_area,
        "melting_rate": melt_rate,
        "deposition_rate": eta * melt_rate,
    }
    speed = v["travel_speed"]
    if speed is not None:
        out["bead_area"] = eta * melt_volume / speed
        out["deposit_per_metre"] = eta * melt_volume / speed * 1.0e-6 * rho  # kg/m
    target = v["target_area"]
    if target is not None:
        out["travel_speed_for_target"] = eta * melt_volume / target
    if speed is None and target is None:
        ctx.warn(
            "rate_only",
            "Neither travel_speed nor target_area was given, so only the melting and deposition rates are returned.",
        )
    return out


register(
    Calculation(
        id=CALC_ID,
        name="Deposition rate and bead size from wire feed and travel speed",
        version="1.0.0",
        summary=(
            "Mass balance of a continuous-wire process (GMAW/MIG-MAG, FCAW, SAW): the melting rate of the wire "
            "from its diameter and feed speed, the deposition rate with the deposition efficiency, the "
            "cross-section of weld metal laid per pass at a given travel speed, and the travel speed needed for "
            "a target bead area (for example the fillet or groove area from mechanical/W-101)."
        ),
        keywords=(
            "deposition rate",
            "wire feed speed",
            "travel speed",
            "bead cross section",
            "melting rate",
            "熔敷速度",
            "送丝速度",
            "焊接速度",
            "焊道截面",
            "熔敷效率",
        ),
        inputs=(
            Param(
                "wire_diameter",
                "Diameter of the filler wire d_w.",
                unit="mm",
                symbol="d_w",
                hard_min=0.3,
                hard_max=10.0,
            ),
            Param(
                "wire_feed_speed",
                "Wire feed speed v_f.",
                unit="m/min",
                symbol="v_f",
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=50.0,
            ),
            Param(
                "deposition_efficiency",
                "Fraction of the melted wire that ends up in the weld (the rest is spatter, fume and slag). "
                "No default: it depends strongly on the process, wire type and settings; take it from the wire "
                "maker or a test.",
                unit="1",
                symbol="η_d",
                hard_min=0.3,
                hard_max=1.0,
            ),
            Param(
                "travel_speed",
                "Travel speed of the torch along the joint. Optional.",
                unit="mm/s",
                symbol="v_s",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=500.0,
            ),
            Param(
                "target_area",
                "Weld metal cross-section to lay in one pass, to get the travel speed needed. Optional.",
                unit="mm**2",
                symbol="A_target",
                required=False,
                hard_min=0.0,
                hard_min_exclusive=True,
                hard_max=1.0e4,
            ),
            Param(
                "density",
                "Density of the wire.",
                unit="kg/m**3",
                symbol="ρ",
                required=False,
                default=7850.0,
                default_reason="Carbon and low-alloy steel wire; use about 7900 to 8000 kg/m³ for stainless and "
                "2700 kg/m³ for aluminium.",
                hard_min=1000.0,
                hard_max=20000.0,
            ),
        ),
        outputs=(
            Output("wire_area", "Cross-section of the wire, π d_w² / 4.", "mm**2", "A_w", intermediate=True),
            Output("melting_rate", "Mass of wire melted per hour of arc time.", "kg/h", "ṁ_m"),
            Output("deposition_rate", "Mass deposited in the weld per hour of arc time.", "kg/h", "ṁ_d"),
            Output("bead_area", "Weld metal cross-section laid per pass at the travel speed.", "mm**2", "A_b"),
            Output("deposit_per_metre", "Weld metal mass per metre of pass.", "kg/m"),
            Output("travel_speed_for_target", "Travel speed that lays the target area.", "mm/s", "v_s,req"),
        ),
        formulas=(
            "ṁ_m = ρ · (π d_w² / 4) · v_f ;  ṁ_d = η_d · ṁ_m",
            "A_b = η_d · (π d_w² / 4) · v_f / v_s",
            "v_s,req = η_d · (π d_w² / 4) · v_f / A_target",
        ),
        assumptions=(
            "Solid wire of full cross-section; for flux-cored or metal-cored wire, the deposition efficiency must "
            "also account for the fill ratio and slag.",
            "Steady conditions: the deposit is spread evenly along the pass.",
        ),
        limitations=(
            "Arc time only; for working time and cost use mechanical/W-22 with the operating factor.",
            "The bead area includes the metal that ends up below the plate surface by penetration only as far as "
            "it came from the wire; melted base metal is not counted.",
        ),
        sources=(OWN_GEOMETRY,),
        related=("mechanical/W-101", "mechanical/W-15", "mechanical/W-22", "mechanical/W-14"),
        formula=_formula,
    )
)
